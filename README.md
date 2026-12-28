# Read-Only SQL Analytics MCP Server

A Model Context Protocol (MCP) server built with the **MCP Python SDK v2** (`MCPServer`) that safely exposes a SQLite sales database to AI assistants (such as Claude Desktop, Cursor, or VS Code) as typed, read-only tools.

## Tools Exposed

| Tool | Description |
| :--- | :--- |
| `list_tables()` | Lists all user tables in the database (`customers`, `orders`). |
| `describe_table(table_name)` | Returns column names, types, `not_null`, and `primary_key` constraints for an allow-listed table. |
| `run_readonly_query(sql)` | Runs a single read-only `SELECT` (or `WITH ... SELECT`) query, capped at 50 rows. |

## Safety Guardrails

- **Engine-level read-only access:** Opens SQLite using URI read-only mode (`?mode=ro`) and runs `PRAGMA query_only = ON`.
- **SQL validation:** Accepts only a single `SELECT` / `WITH` statement, blocks SQL comments (`--`, `/*`, `*/`), and rejects mutating/administrative keywords (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, `REPLACE`, `ATTACH`, `DETACH`, `PRAGMA`, `VACUUM`) outside quoted strings.
- **Table allow-listing:** `describe_table` validates `table_name` against existing database tables before running `PRAGMA table_info`.
- **Result bounding:** Caps output at 50 rows and returns `truncated: true` when more rows exist.

## Quick Start

### Prerequisites
- Python 3.11+
- [`uv`](https://docs.astral.sh/uv/)
- Node.js (for launching the browser-based MCP Inspector via `npx`)

### 1. Create the sample database
~~~bash
uv run python setup_db.py
~~~

### 2. Run in MCP Inspector
~~~bash
uv run mcp dev sales_server.py
~~~

Open the printed localhost URL, click **Connect**, go to **Tools → List Tools**, and try:
- `list_tables`
- `describe_table` with `table_name = "orders"`
- `run_readonly_query` with:
~~~sql
SELECT c.name, ROUND(SUM(o.amount), 2) AS total_spent
FROM customers c
JOIN orders o ON c.id = o.customer_id
WHERE o.status = 'paid'
GROUP BY c.id, c.name
ORDER BY total_spent DESC
~~~
- **Guardrail test:** `run_readonly_query` with `DELETE FROM orders` (returns a blocked validation error).

## Project Files

- `sales_server.py` — Read-only SQL analytics MCP server
- `setup_db.py` — Creates and seeds the local sample database (`sales.db`, gitignored)
- `server.py` — Minimal starter demo (`add` tool and `greeting://{name}` resource)

## Next Steps

- Add in-memory `pytest` coverage using the MCP SDK v2 client
- Add a PostgreSQL adapter (`psycopg`) for production read-only replicas
- Add a remote Streamable HTTP variant with API key / OAuth authentication and Docker packaging
