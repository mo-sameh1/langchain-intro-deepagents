"""Module 1 SQL tool demo."""

from __future__ import annotations

import sqlite3
from typing import Any

from deepagents import create_deep_agent
from langchain_core.tools import tool

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_01.common import DB_PATH, last_message_content
from langchain_intro_deepagents.module_01.prompts import SQL_PROMPT


@tool
def read_sql(query: str) -> str:
    """Run a read-only SQL query against the Chinook music store database."""

    lowered = query.strip().lower()
    if not lowered.startswith("select") and not lowered.startswith("with"):
        return "Error: only read-only SELECT/CTE queries are allowed."

    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.execute(query)
        rows = cursor.fetchall()
        return str(rows)
    except Exception as exc:
        return f"Error: {exc}"
    finally:
        conn.close()


def create_sql_agent() -> Any:
    """Create the Module 1 tool-using SQL agent."""

    return create_deep_agent(
        model=get_chat_model(),
        name="SQL_Agent",
        tools=[read_sql],
        system_prompt=SQL_PROMPT,
    )


def run_tools(question: str = "Which five genres have the most tracks?") -> str:
    """Run the SQL tools lesson."""

    agent = create_sql_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return last_message_content(result)
