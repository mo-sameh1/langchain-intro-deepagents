"""Module 2 QuickJS interpreter and programmatic tool-calling demos."""

from __future__ import annotations

import json
import sqlite3
from typing import Any, cast
from uuid import uuid4

from deepagents import create_deep_agent
from langchain.tools import tool
from langchain_quickjs import CodeInterpreterMiddleware

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_02.common import DB_PATH, last_message_content

SALES_SYSTEM = (
    "You are a sales analyst for Chinook Digital Music Store. "
    "Use the query_chinook tool to query the database. "
    "Key tables: Artist(ArtistId, Name), Album(AlbumId, Title, ArtistId), "
    "Track(TrackId, Name, AlbumId), "
    "InvoiceLine(InvoiceLineId, InvoiceId, TrackId, UnitPrice, Quantity). "
    "Revenue is InvoiceLine.UnitPrice * InvoiceLine.Quantity."
)

DEPENDENT_TASK = (
    "Who is our top-selling artist, what is their best-selling album, "
    "what is the most-purchased track on that album, "
    "and how many distinct customers have bought that track? "
    "Each answer depends on the result of the previous query."
)


def create_eval_agent() -> Any:
    """Create the QuickJS eval middleware demo agent."""

    return create_deep_agent(
        model=get_chat_model(),
        middleware=[cast(Any, CodeInterpreterMiddleware())],
    )


def run_eval() -> str:
    """Run the simple eval tool demo."""

    agent = create_eval_agent()
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Call the eval tool with JavaScript code that computes the first "
                        "15 Fibonacci numbers. Return the eval result only."
                    ),
                }
            ]
        }
    )
    return last_message_content(result)


@tool
def query_chinook(sql: str) -> str:
    """Execute a read-only SQL query against the Chinook database as JSON."""

    lowered = sql.strip().lower()
    if not lowered.startswith("select") and not lowered.startswith("with"):
        return json.dumps({"error": "Only read-only SELECT/CTE queries are allowed."})

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.execute(sql)
        return json.dumps([dict(row) for row in cursor.fetchall()])
    except Exception as exc:
        return json.dumps({"error": str(exc)})
    finally:
        conn.close()


def create_interpreter_agent() -> Any:
    """Create the programmatic tool-calling interpreter demo agent."""

    return create_deep_agent(
        model=get_chat_model(),
        tools=[query_chinook],
        middleware=[cast(Any, CodeInterpreterMiddleware(ptc=["query_chinook"]))],
        system_prompt=(
            SALES_SYSTEM
            + " The eval tool supports Programmatic Tool Calling: JavaScript running "
            "inside eval() can call query_chinook through the exposed tools API. "
            "For dependent queries, prefer a single eval() call that chains all queries."
        ),
    )


def run_interpreter() -> str:
    """Run the dependent-query interpreter lesson."""

    agent = create_interpreter_agent()
    result = agent.invoke(
        {"messages": [{"role": "user", "content": DEPENDENT_TASK}]},
        config={"configurable": {"thread_id": f"m2-interpreter-{uuid4().hex[:8]}"}},
    )
    return last_message_content(result)
