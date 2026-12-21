import asyncio
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

client = genai.Client()

async def main():
    server_params = StdioServerParameters(
        command=r".\venv\Scripts\python.exe",
        args=["sql_mcp_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            mcp_tools = await session.list_tools()
            gemini_tools = [
                types.Tool(
                    function_declarations=[
                        types.FunctionDeclaration(
                            name=t.name,
                            description=t.description,
                            parameters=t.input_schema,
                        )
                        for t in mcp_tools.tools
                    ]
                )
            ]

            question = (
                "Which substation had the most VOLTAGE_DROP events recently, "
                "what was its lowest recorded voltage, and who is the assigned field lead?"
            )

            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=question)],
                )
            ]

            print(f"Question: {question}\n")

            while True:
                response = await client.aio.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=(
                            "You are a Utility Grid Data Analyst. Always call list_tables() and describe_table() "
                            "before writing a SQL query so you never guess column names."
                        ),
                        tools=gemini_tools,
                        temperature=0,
                    ),
                )

                candidate = response.candidates[0].content
                contents.append(candidate)

                tool_calls = [p.function_call for p in candidate.parts if p.function_call]

                if not tool_calls:
                    print("\nAnalyst Answer:")
                    print(response.text)
                    break

                tool_response_parts = []
                for call in tool_calls:
                    print(f"  -> MCP Tool: {call.name}({dict(call.args)})")
                    result = await session.call_tool(call.name, arguments=dict(call.args))
                    output_text = "\n".join(c.text for c in result.content if hasattr(c, "text"))

                    tool_response_parts.append(
                        types.Part.from_function_response(
                            name=call.name,
                            response={"result": output_text},
                        )
                    )

                contents.append(types.Content(role="user", parts=tool_response_parts))

if __name__ == "__main__":
    asyncio.run(main())
