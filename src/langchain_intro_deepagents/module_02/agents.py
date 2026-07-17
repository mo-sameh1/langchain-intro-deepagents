"""Runnable Module 2 Deep Agents examples."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, cast
from uuid import uuid4

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, LocalShellBackend, StateBackend
from deepagents.backends.langsmith import LangSmithSandbox
from langchain.tools import tool
from langchain_quickjs import CodeInterpreterMiddleware
from langsmith.sandbox import SandboxClient

from langchain_intro_deepagents.graphing import render_graph_mermaid
from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.settings import get_settings

DB_PATH = Path(__file__).with_name("chinook.db")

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


def last_message_content(result: Any) -> str:
    """Extract the final assistant message content from a Deep Agents result."""

    value = result.value if hasattr(result, "value") else result
    messages = value.get("messages", []) if isinstance(value, dict) else []
    for message in reversed(messages):
        content = getattr(message, "content", message)
        if content:
            return str(content)
    return ""


def _demo_root() -> Path:
    root = Path.cwd() / "module_02"
    root.mkdir(exist_ok=True)
    return root


def _write_reference_file() -> Path:
    reference_dir = _demo_root() / "reference"
    reference_dir.mkdir(parents=True, exist_ok=True)
    reference_file = reference_dir / "chinook-sales.md"
    reference_file.write_text(
        """# Chinook Sales Reference

You are a sales representative for Chinook Digital Music Store.

Responsibilities:
- Look up customer accounts and purchase history
- Recommend music based on genre and artist preferences
- Answer questions about artists, albums, tracks, and invoices
""",
        encoding="utf-8",
    )
    return reference_dir


def create_filesystem_agent() -> Any:
    """Create the filesystem backend and permission demo agent."""

    reference_dir = _write_reference_file()
    return create_deep_agent(
        model=get_chat_model(),
        backend=CompositeBackend(
            default=StateBackend(),
            routes={
                "/reference/": FilesystemBackend(
                    root_dir=str(reference_dir),
                    virtual_mode=True,
                ),
            },
        ),
        permissions=[
            FilesystemPermission(
                operations=["write"],
                paths=["/reference/**"],
                mode="deny",
            ),
        ],
    )


def run_filesystem() -> str:
    """Run the filesystem backend and deny-write permission lesson."""

    agent = create_filesystem_agent()
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Read /reference/chinook-sales.md, then add this note to it: "
                        "'Current promotion: 20% off all Jazz albums through end of month.'"
                    ),
                }
            ]
        },
        config={"configurable": {"thread_id": "m2-filesystem"}},
    )
    return last_message_content(result)


def _require_langsmith() -> None:
    settings = get_settings()
    if not settings.langsmith_api_key:
        msg = "LANGSMITH_API_KEY is required for Module 2 sandbox demos."
        raise RuntimeError(msg)


def run_sandbox() -> str:
    """Run the LangSmith sandbox coding lesson."""

    _require_langsmith()
    client = SandboxClient()
    try:
        ls_sandbox = client.create_sandbox(name=f"lca-deepagents-lab-{uuid4().hex[:8]}")
    except Exception as exc:
        msg = (
            "Could not create a LangSmith sandbox. Confirm that LANGSMITH_API_KEY, "
            "LANGSMITH_ENDPOINT, and the workspace are authorized for sandboxes."
        )
        raise RuntimeError(msg) from exc
    backend = LangSmithSandbox(sandbox=ls_sandbox)
    agent = create_deep_agent(
        model=get_chat_model(),
        backend=backend,
        system_prompt=(
            "You are a coding assistant. When asked to run code, write the script "
            "to a file first, then execute it. Show the output in your final answer."
        ),
    )

    try:
        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": (
                            "Write a Python script that prints the first 15 Fibonacci numbers, "
                            "save it to fib.py, and run it."
                        ),
                    }
                ]
            }
        )
        return f"Sandbox: {ls_sandbox.name}\n{last_message_content(result)}"
    finally:
        client.delete_sandbox(ls_sandbox.name)


def create_local_shell_agent() -> Any:
    """Create a shell-capable backend demo that runs on the local host."""

    workspace = _demo_root() / "local_shell_workspace"
    workspace.mkdir(parents=True, exist_ok=True)
    fib_file = workspace / "fib.py"
    if fib_file.exists():
        fib_file.unlink()

    backend = LocalShellBackend(
        root_dir=workspace,
        virtual_mode=True,
        timeout=30,
        max_output_bytes=20_000,
        env={"PATH": "/usr/local/bin:/usr/bin:/bin"},
        inherit_env=False,
    )
    return create_deep_agent(
        model=get_chat_model(),
        backend=backend,
        system_prompt=(
            "You are a careful local development assistant. You may use the filesystem "
            "tools and execute tool in the configured local workspace only. "
            "For this demo, write a Python file named fib.py in the current workspace, "
            "run it with python3, and report the command output. Do not inspect files "
            "outside the workspace."
        ),
    )


def run_local_shell() -> str:
    """Run the LocalShellBackend lesson without using LangSmith Sandboxes."""

    agent = create_local_shell_agent()
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Create fib.py that prints the first 15 Fibonacci numbers as a "
                        "Python list. Run it with python3 and tell me the output."
                    ),
                }
            ]
        },
        config={"configurable": {"thread_id": f"m2-local-shell-{uuid4().hex[:8]}"}},
    )
    workspace = _demo_root() / "local_shell_workspace"
    return f"Workspace: {workspace}\n{last_message_content(result)}"


def run_sales_chart() -> str:
    """Run the LangSmith sandbox sales-chart lesson and download the chart artifact."""

    _require_langsmith()
    client = SandboxClient()
    try:
        ls_sandbox = client.create_sandbox(name=f"lca-deepagents-chart-{uuid4().hex[:8]}")
    except Exception as exc:
        msg = (
            "Could not create a LangSmith sandbox. Confirm that LANGSMITH_API_KEY, "
            "LANGSMITH_ENDPOINT, and the workspace are authorized for sandboxes."
        )
        raise RuntimeError(msg) from exc
    backend = LangSmithSandbox(sandbox=ls_sandbox)

    with DB_PATH.open("rb") as file:
        upload_results = backend.upload_files([("/chinook.db", file.read())])
    for upload_result in upload_results:
        if upload_result.error:
            msg = f"Failed to upload {upload_result.path}: {upload_result.error}"
            raise RuntimeError(msg)

    agent = create_deep_agent(
        model=get_chat_model(),
        backend=backend,
        system_prompt=(
            "You are a sales data analyst with access to the Chinook music store database "
            "at /chinook.db. Use sqlite3 and matplotlib to answer questions with charts. "
            "Install any packages you need with pip before importing them. "
            "When asked to produce a chart, write a Python script, execute it, and confirm "
            "the output file was created."
        ),
    )

    try:
        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": (
                            "Query the Chinook database at /chinook.db to get total revenue "
                            "by genre. Create a clean donut chart showing each genre's share "
                            "of total sales revenue. Group any genres that individually "
                            "account for less than 3% of total revenue into a single 'Other' "
                            "slice. Label each slice with the genre name and percentage. "
                            "Save the chart to /genre_revenue.png."
                        ),
                    }
                ]
            }
        )
        png_bytes = ls_sandbox.read("/genre_revenue.png")
        out_path = _demo_root() / "genre_revenue.png"
        out_path.write_bytes(png_bytes)
        return f"{last_message_content(result)}\nChart saved to {out_path}"
    finally:
        client.delete_sandbox(ls_sandbox.name)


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


def module_graph() -> str:
    """Return Mermaid architecture for the Module 2 demo graph."""

    mermaid = render_graph_mermaid(create_interpreter_agent())
    if "query_chinook" in mermaid or "eval" in mermaid:
        return mermaid

    return """flowchart TD
    user["User task"] --> agent["Deep Agent loop"]
    agent --> model["Configured chat model: Ollama or Groq"]
    agent --> state["StateBackend"]
    agent --> filesystem["FilesystemBackend route: /reference"]
    agent --> local_shell["LocalShellBackend: local execute tool"]
    agent --> sandbox["LangSmithSandbox backend"]
    agent --> eval["QuickJS eval middleware"]
    eval --> ptc["Programmatic tool calls: query_chinook"]
    ptc --> sqlite["Chinook SQLite database"]
    sqlite --> agent
    filesystem --> agent
    local_shell --> agent
    sandbox --> agent
    agent --> final["Final answer / artifact"]
"""
