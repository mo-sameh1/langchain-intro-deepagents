"""SQL tools for the Chinook analyst subagent."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from langchain.tools import tool

from langchain_intro_deepagents.module_05.common import ensure_runtime_db

REP_EMPLOYEE_ID = 3
FORBIDDEN_SQL = (
    "insert",
    "update",
    "delete",
    "drop",
    "alter",
    "create",
    "replace",
    "truncate",
    "attach",
    "detach",
    "pragma",
    "vacuum",
)


def runtime_db_path() -> Path:
    """Return the writable runtime Chinook database path."""

    return ensure_runtime_db()


def _read_only_connection() -> sqlite3.Connection:
    db_path = runtime_db_path()
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


@tool
def query_chinook(sql: str) -> str:
    """Run a read-only SQL SELECT against the Chinook database."""

    stripped = sql.strip().rstrip(";").strip()
    lowered = stripped.lower()

    if not lowered.startswith(("select", "with")):
        return json.dumps({"error": "Only SELECT queries are allowed."})
    if ";" in stripped:
        return json.dumps({"error": "Only a single statement is allowed."})
    if any(f" {word} " in f" {lowered} " for word in FORBIDDEN_SQL):
        return json.dumps({"error": "Query contains a forbidden write keyword."})

    conn = _read_only_connection()
    try:
        rows = [dict(row) for row in conn.execute(stripped).fetchall()]
        return json.dumps(rows, default=str)
    except sqlite3.Error as exc:
        return json.dumps({"error": f"SQL error: {exc}"})
    finally:
        conn.close()


@tool
def introspect_schema() -> str:
    """Return CREATE statements for every Chinook table."""

    conn = _read_only_connection()
    try:
        rows = conn.execute(
            "SELECT name, sql FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        return "\n\n".join(row["sql"] for row in rows if row["sql"])
    finally:
        conn.close()


@tool
def add_customer(
    first_name: str,
    last_name: str,
    email: str,
    company: str = "",
    city: str = "",
    state: str = "",
    country: str = "",
    phone: str = "",
) -> str:
    """Add a new customer assigned to Jane Peacock after HITL approval."""

    if not email or "@" not in email:
        return json.dumps({"error": "A valid email is required."})

    conn = sqlite3.connect(runtime_db_path())
    try:
        existing = conn.execute(
            "SELECT CustomerId FROM Customer WHERE lower(Email) = lower(?)",
            (email,),
        ).fetchone()
        if existing:
            return json.dumps(
                {
                    "error": (
                        f"Customer with email {email} already exists "
                        f"(CustomerId {existing[0]})."
                    )
                }
            )

        cursor = conn.execute(
            """
            INSERT INTO Customer
                (FirstName, LastName, Company, City, State, Country, Phone,
                 Email, SupportRepId)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                first_name,
                last_name,
                company or None,
                city or None,
                state or None,
                country or None,
                phone or None,
                email,
                REP_EMPLOYEE_ID,
            ),
        )
        conn.commit()
        return json.dumps(
            {
                "status": "created",
                "customer_id": cursor.lastrowid,
                "name": f"{first_name} {last_name}",
                "email": email,
            }
        )
    except sqlite3.Error as exc:
        return json.dumps({"error": f"SQL error: {exc}"})
    finally:
        conn.close()
