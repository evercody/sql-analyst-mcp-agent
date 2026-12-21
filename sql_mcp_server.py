import sqlite3
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("UtilityGridSQLAnalyst")
DB_URI = "file:utility_grid.db?mode=ro"

@mcp.tool()
def list_tables() -> list[str]:
    """List all available tables in the utility grid SQLite database."""
    with sqlite3.connect(DB_URI, uri=True) as conn:
        cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table';")
        return [row[0] for row in cur.fetchall()]

@mcp.tool()
def describe_table(table_name: str) -> str:
    """Get column names, data types, and primary key info for a specific table."""
    # Validate table_name against actual tables to prevent SQL injection
    valid_tables = list_tables()
    if table_name not in valid_tables:
        return f"Error: Table '{table_name}' does not exist. Valid tables: {valid_tables}"

    with sqlite3.connect(DB_URI, uri=True) as conn:
        cur = conn.execute(f"PRAGMA table_info({table_name});")
        cols = [f"{row[1]} ({row[2]})" for row in cur.fetchall()]
        return f"Table '{table_name}' columns: " + ", ".join(cols)

@mcp.tool()
def run_read_only_sql(query: str) -> str:
    """Execute a read-only SQL SELECT query and return up to 50 rows."""
    cleaned = query.strip()
    upper_q = cleaned.upper()

    # Guardrail 1: Only allow SELECT or CTE (WITH) queries
    if not (upper_q.startswith("SELECT") or upper_q.startswith("WITH")):
        return "Security Error: Only read-only SELECT queries are permitted."

    # Guardrail 2: Block destructive keywords anywhere in the statement
    forbidden = ["DROP ", "DELETE ", "UPDATE ", "INSERT ", "ALTER ", "PRAGMA ", "ATTACH "]
    if any(word in upper_q for word in forbidden):
        return "Security Error: Destructive SQL keywords are blocked."

    try:
        with sqlite3.connect(DB_URI, uri=True) as conn:
            cur = conn.execute(cleaned)
            headers = [desc[0] for desc in cur.description]
            rows = cur.fetchmany(50)
            if not rows:
                return "Query executed successfully, but returned 0 rows."
            return f"Columns: {headers}\nRows ({len(rows)}): {rows}"
    except Exception as e:
        return f"SQL Execution Error: {e}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
