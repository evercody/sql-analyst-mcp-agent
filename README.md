# Read-Only SQL Analyst MCP Server & Agent

A local demonstration of enterprise **Text-to-SQL** and **Model Context Protocol (MCP v2)** patterns—mirroring how AI agents safely explore schemas and query analytical data warehouses (such as Azure Databricks Unity Catalog) without exposing raw tables or allowing destructive writes.

## Architecture & Files

* **`setup_db.py`:** Generates a local SQLite utility telemetry database (`utility_grid.db`) with relational `substations` and `meter_telemetry` tables.
* **`sql_mcp_server.py`:** Standalone `MCPServer` over `stdio` exposing `list_tables`, `describe_table`, and `run_read_only_sql` with strict read-only URI mode, `SELECT`-only validation, destructive keyword blocking, and a 50-row cap.
* **`sql_agent.py`:** Async Gemini agent that discovers table schemas dynamically, verifies distinct flag values, writes multi-table `JOIN` queries, and synthesizes answers.
* **`sql_evals.py`:** Automated evaluation suite testing analytical SQL accuracy alongside a red-team `DROP TABLE` prompt-injection guardrail test.

## Quickstart

1. Create and activate a virtual environment:
   `python -m venv venv`
   `.\venv\Scripts\Activate`
2. Install dependencies:
   `pip install -r requirements.txt`
3. Generate the sample database:
   `python setup_db.py`
4. Set your Gemini API key and run the agent or evals:
   `$env:GEMINI_API_KEY="your_api_key_here"`
   `python sql_agent.py`
   `python sql_evals.py`
