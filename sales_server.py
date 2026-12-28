from contextlib import closing
from pathlib import Path
import re
import sqlite3
from typing import Any
from mcp.server import MCPServer

DB_PATH = Path(__file__).resolve().parent / "sales.db"
MAX_ROWS = 50
BLOCKED_KEYWORDS = (
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "ATTACH",
    "DETACH",
    "PRAGMA",
    "VACUUM",
)

mcp = MCPServer("SalesAnalytics")


def _connect_readonly() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. Run setup_db.py first."
        )
    conn = sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _validate_readonly_sql(sql: str) -> str:
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        raise ValueError("SQL query cannot be empty.")
    if ";" in cleaned:
        raise ValueError("Only a single SELECT query is allowed.")
    if "--" in cleaned or "/*" in cleaned or "*/" in cleaned:
        raise ValueError("SQL comments are not allowed.")
    if not re.match(r"^(SELECT|WITH)\b", cleaned, flags=re.IGNORECASE):
        raise ValueError("Only SELECT (or WITH ... SELECT) queries are allowed.")

    without_strings = re.sub(r"'(?:''|[^'])*'", "''", cleaned)
    for kw in BLOCKED_KEYWORDS:
        if re.search(rf"\b{kw}\b", without_strings, flags=re.IGNORECASE):
            raise ValueError(f"Blocked keyword detected: {kw}. Read-only queries only.")
    return cleaned


@mcp.tool()
def list_tables() -> list[str]:
    """List all user tables in the sales database."""
    with closing(_connect_readonly()) as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name"
        ).fetchall()
    return [row["name"] for row in rows]


@mcp.tool()
def describe_table(table_name: str) -> list[dict[str, Any]]:
    """Return column names, types, and constraints for a given table."""
    with closing(_connect_readonly()) as conn:
        valid_tables = {
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        }
        if table_name not in valid_tables:
            raise ValueError(
                f"Unknown table '{table_name}'. Available tables: {sorted(valid_tables)}"
            )
        rows = conn.execute(f'PRAGMA table_info("{table_name}")').fetchall()
    return [
        {
            "column": row["name"],
            "type": row["type"],
            "not_null": bool(row["notnull"]),
            "primary_key": bool(row["pk"]),
        }
        for row in rows
    ]


@mcp.tool()
def run_readonly_query(sql: str) -> dict[str, Any]:
    """Execute a single read-only SELECT query (capped at 50 rows)."""
    cleaned = _validate_readonly_sql(sql)
    with closing(_connect_readonly()) as conn:
        conn.execute("PRAGMA query_only = ON")
        cursor = conn.execute(cleaned)
        rows = cursor.fetchmany(MAX_ROWS + 1)
    truncated = len(rows) > MAX_ROWS
    data = [dict(row) for row in rows[:MAX_ROWS]]
    return {
        "row_count": len(data),
        "truncated": truncated,
        "rows": data,
    }


if __name__ == "__main__":
    mcp.run()
