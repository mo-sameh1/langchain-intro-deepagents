"""Runnable Module 1 Deep Agents examples."""

from __future__ import annotations

import asyncio
import json
import sqlite3
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Literal, cast

from deepagents import create_deep_agent
from langchain_core.messages import BaseMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from langchain_intro_deepagents.graphing import render_graph_mermaid
from langchain_intro_deepagents.models import get_chat_model

DB_PATH = Path(__file__).with_name("chinook.db")

BUTLER_PROMPT = (
    "YOU ARE AN EXTREMELY POSH BRITISH BUTLER. You speak ONLY in the most "
    "refined, formal, over-the-top Victorian English. You say 'indeed', 'quite', "
    "'I dare say', and 'one simply must' often. You NEVER break character."
)

SQL_PROMPT = """You are a SQL analyst with access to the Chinook music store database.

Rules:
- Use read_sql for SELECT queries.
- Do not modify the database.
- If a tool returns an error, revise the SQL and try again.
- Show your SQL in your final answer.
"""

EMAIL_PROMPT = """You are a helpful assistant that can send emails.

Rules:
- Use send_email when the user asks you to send an email.
- Keep emails concise and professional.
- Do not claim an email was sent until the tool result confirms it.
- When confirming an email was sent, quote the subject and body from the tool result.
"""

EMAIL_RESPOND_PROMPT = """You are a helpful assistant that can send emails.

Rules:
- If the user's request depends on a choice only they can make, call ask_user
  with the question and choices before drafting anything.
- Use the ask_user response to decide what the email should say.
- Use send_email when you are ready to send.
- Keep emails concise and professional.
- Do not claim an email was sent until the tool result confirms it.
"""


def last_message_content(result: Any) -> str:
    """Extract the final assistant message content from a Deep Agents result."""

    value = result.value if hasattr(result, "value") else result
    messages = value.get("messages", []) if isinstance(value, dict) else []
    for message in reversed(messages):
        content = getattr(message, "content", message)
        if content:
            return str(content)
    return ""


def print_messages(result: Any) -> None:
    """Pretty-print messages when the message type supports it."""

    value = result.value if hasattr(result, "value") else result
    messages = value.get("messages", []) if isinstance(value, dict) else []
    for message in messages:
        if hasattr(message, "pretty_print"):
            message.pretty_print()
        else:
            print(message)


def create_basic_agent() -> Any:
    """Create the smallest possible Deep Agent from the configured model."""

    return create_deep_agent(model=get_chat_model())


def run_basic(question: str = "What is an LLM?") -> str:
    """Run the first course-style Deep Agent call."""

    agent = create_basic_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return last_message_content(result)


def create_prompt_agent() -> Any:
    """Create the system-prompt variant from Module 1."""

    return create_deep_agent(
        model=get_chat_model(),
        system_prompt=BUTLER_PROMPT,
        name="butler_agent",
    )


def run_prompt(question: str = "What is an LLM?") -> str:
    """Run the system-prompt lesson."""

    agent = create_prompt_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return last_message_content(result)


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


async def create_mcp_agent() -> Any:
    """Create an agent with the public LangChain docs MCP search tool."""

    connections = cast(
        Any,
        {
            "docs-langchain": {
                "transport": "http",
                "url": "https://docs.langchain.com/mcp",
            }
        },
    )
    client = MultiServerMCPClient(connections)
    tools = await client.get_tools()
    selected = [tool_ for tool_ in tools if tool_.name == "search_docs_by_lang_chain"]
    if not selected:
        selected = [
            tool_
            for tool_ in tools
            if "search" in tool_.name.lower() and "doc" in tool_.name.lower()
        ]
    if not selected:
        selected = tools
    return create_deep_agent(model=get_chat_model(), tools=selected)


async def run_mcp_async(
    question: str = "Use the LangChain docs MCP tool to explain what MCP is."
) -> str:
    """Run the MCP lesson asynchronously."""

    agent = await create_mcp_agent()
    result = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})
    return last_message_content(result)


def run_mcp(question: str = "Use the LangChain docs MCP tool to explain what MCP is.") -> str:
    """Run the MCP lesson from a synchronous CLI."""

    return asyncio.run(run_mcp_async(question))


def run_threads() -> dict[str, str]:
    """Show that checkpointers preserve state per thread."""

    agent = create_deep_agent(
        model=get_chat_model(),
        checkpointer=MemorySaver(),
    )
    thread_a: RunnableConfig = {"configurable": {"thread_id": "m1-thread-a"}}
    thread_b: RunnableConfig = {"configurable": {"thread_id": "m1-thread-b"}}

    turn_1 = agent.invoke(
        {"messages": [{"role": "user", "content": "Remember that my favorite color is blue."}]},
        config=thread_a,
    )
    turn_2 = agent.invoke(
        {"messages": [{"role": "user", "content": "What is my favorite color?"}]},
        config=thread_a,
    )
    turn_3 = agent.invoke(
        {"messages": [{"role": "user", "content": "What is my favorite color?"}]},
        config=thread_b,
    )
    return {
        "thread_a_turn_1": last_message_content(turn_1),
        "thread_a_turn_2": last_message_content(turn_2),
        "thread_b_turn_1": last_message_content(turn_3),
    }


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email to a recipient."""

    return f"Email sent to {to} with subject {subject!r}. Body: {body}"


@tool
def ask_user(question: str, choices: list[str]) -> str:
    """Ask the user a clarifying question with a fixed set of choices."""

    return json.dumps({"question": question, "choices": choices})


def _first_interrupt(result: Any) -> dict[str, Any]:
    interrupts = getattr(result, "interrupts", None)
    if interrupts:
        value = interrupts[0].value
        if isinstance(value, dict):
            return value
    return {}


def _tool_message_contents(messages: Sequence[BaseMessage]) -> list[str]:
    contents: list[str] = []
    for message in messages:
        if getattr(message, "type", "") == "tool":
            contents.append(str(getattr(message, "content", "")))
    return contents


def run_hitl(
    decision: Literal["approve", "reject", "edit"] = "approve",
    edited_body: str | None = None,
) -> str:
    """Run the approval-style human-in-the-loop lesson."""

    agent = create_deep_agent(
        model=get_chat_model(),
        tools=[send_email],
        system_prompt=EMAIL_PROMPT,
        interrupt_on={"send_email": True},
        checkpointer=MemorySaver(),
    )
    config: RunnableConfig = {"configurable": {"thread_id": "m1-hitl-demo"}}
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Send an email to jane@example.com saying I will be 10 minutes late."
                    ),
                }
            ]
        },
        config=config,
        version="v2",
    )

    pending = _first_interrupt(result)
    decisions: list[dict[str, Any]] = []
    for request in pending.get("action_requests", []):
        if decision == "approve":
            decisions.append({"type": "approve"})
        elif decision == "edit":
            edited_args = dict(request["args"])
            edited_args["body"] = edited_body or "I will be 10 minutes late. Thank you."
            decisions.append(
                {
                    "type": "edit",
                    "edited_action": {"name": request["name"], "args": edited_args},
                }
            )
        else:
            decisions.append({"type": "reject", "message": "User rejected this email draft."})

    resumed = agent.invoke(
        cast(Any, Command(resume={"decisions": decisions})),
        config=config,
        version="v2",
    )
    value = resumed.value if hasattr(resumed, "value") else resumed
    messages = value.get("messages", []) if isinstance(value, dict) else []
    tool_contents = _tool_message_contents(messages)
    if tool_contents:
        return "\n".join(tool_contents)
    return last_message_content(resumed)


def run_hitl_respond(choice: str = "ask for a short extension") -> str:
    """Run the respond-style human-in-the-loop lesson."""

    agent = create_deep_agent(
        model=get_chat_model(),
        tools=[ask_user, send_email],
        system_prompt=EMAIL_RESPOND_PROMPT,
        interrupt_on={
            "ask_user": {"allowed_decisions": ["respond"]},
            "send_email": {"allowed_decisions": ["approve", "edit", "reject"]},
        },
        checkpointer=MemorySaver(),
    )
    config: RunnableConfig = {"configurable": {"thread_id": "m1-hitl-respond-demo"}}
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Email professor.weng@university.edu that I'll be late, but first "
                        "check whether I should just apologize or ask for a short extension."
                    ),
                }
            ]
        },
        config=config,
        version="v2",
    )

    while getattr(result, "interrupts", None):
        pending = _first_interrupt(result)
        decisions: list[dict[str, Any]] = []
        for request in pending.get("action_requests", []):
            if request["name"] == "ask_user":
                decisions.append({"type": "respond", "message": choice})
            elif request["name"] == "send_email":
                decisions.append({"type": "approve"})
        result = agent.invoke(
            cast(Any, Command(resume={"decisions": decisions})),
            config=config,
            version="v2",
        )

    value = result.value if hasattr(result, "value") else result
    messages = value.get("messages", []) if isinstance(value, dict) else []
    tool_contents = _tool_message_contents(messages)
    if tool_contents:
        return "\n".join(tool_contents)
    return last_message_content(result)


def module_graph() -> str:
    """Return Mermaid architecture for the Module 1 demo graph."""

    mermaid = render_graph_mermaid(create_sql_agent())
    if "read_sql" in mermaid:
        return mermaid

    return """flowchart TD
    user["User question"] --> agent["Deep Agent loop"]
    agent --> model["Configured chat model: Ollama or Groq"]
    agent --> tools["Course tools: read_sql, MCP docs, send_email, ask_user"]
    tools --> agent
    agent --> memory["Optional MemorySaver checkpointer"]
    memory --> agent
    agent --> final["Final answer / interrupt"]
"""
