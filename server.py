# server.py
import sqlite3, re, json
from typing import List, Dict, Any, Optional
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

# Hardcoded database path - no environment variable needed
DB_PATH = "/workspaces/DataAnalystBot/sample.db"

mcp = FastMCP("SQLite Explorer (RO)")

# --- helpers ---------------------------------------------------------------

FORBIDDEN = re.compile(
    r"\b(ATTACH|DETACH|CREATE|ALTER|DROP|REINDEX|VACUUM|PRAGMA|BEGIN|END|COMMIT|"
    r"ROLLBACK|INSERT|UPDATE|DELETE|REPLACE|TRIGGER|INDEX|ANALYZE)\b",
    re.IGNORECASE,
)

def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def ensure_safe(sql: str):
    if FORBIDDEN.search(sql):
        raise ToolError("Write/DDL/unsafe statements are blocked in read-only mode.")

def limit_clause(limit: Optional[int]) -> str:
    return f" LIMIT {int(limit)}" if (isinstance(limit, int) and limit > 0) else " LIMIT 1000"

# --- resources: one per table ---------------------------------------------

def list_tables() -> List[str]:
    with connect() as c:
        rows = c.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY 1"
        ).fetchall()
    return [r["name"] for r in rows]

def table_schema(table: str) -> str:
    with connect() as c:
        row = c.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
            (table,),
        ).fetchone()
    if not row:
        raise ToolError(f"Table not found: {table}")
    return row["sql"] or f"-- no schema for {table}"

# --- tools -----------------------------------------------------------------

@mcp.tool()
def tables() -> List[str]:
    """List available tables."""
    return list_tables()

@mcp.tool()
def schema(table: str) -> str:
    """Return CREATE TABLE DDL for a table."""
    return table_schema(table)

@mcp.tool()
def cols(table: str) -> List[Dict[str, Any]]:
    """Column names and types for a table."""
    with connect() as c:
        rows = c.execute(f"PRAGMA table_info({table})").fetchall()
    if not rows:
        raise ToolError(f"Table not found: {table}")
    return [{"cid": r["cid"], "name": r["name"], "type": r["type"], "notnull": r["notnull"], "dflt": r["dflt_value"], "pk": r["pk"]} for r in rows]

@mcp.tool()
def sample(table: str, limit: int = 20) -> List[Dict[str, Any]]:
    """Sample first N rows (default 20)."""
    with connect() as c:
        rows = c.execute(f"SELECT * FROM {table}{limit_clause(limit)}").fetchall()
    return [dict(r) for r in rows]

@mcp.tool()
def query(sql: str, limit: Optional[int] = 500) -> Dict[str, Any]:
    """
    Run a SELECT query (read-only). Automatically appends a LIMIT if none provided.
    """
    sql_stripped = sql.strip().rstrip(";")
    ensure_safe(sql_stripped)

    # must begin with SELECT … (basic guard)
    if not re.match(r"^\s*SELECT\b", sql_stripped, re.IGNORECASE):
        raise ToolError("Only SELECT statements are allowed.")

    # add LIMIT if missing
    if not re.search(r"\bLIMIT\b", sql_stripped, re.IGNORECASE):
        sql_stripped += limit_clause(limit)

    with connect() as c:
        cur = c.execute(sql_stripped)
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = cur.fetchall()
    data = [dict(zip(cols, r)) for r in rows]
    return {"columns": cols, "rows": data, "rowcount": len(data)}

if __name__ == "__main__":
    mcp.run()
