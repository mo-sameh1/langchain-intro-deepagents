"""Module 2 LangSmith sandbox demos."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends.langsmith import LangSmithSandbox
from langsmith.sandbox import SandboxClient

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_02.common import DB_PATH, demo_root, last_message_content
from langchain_intro_deepagents.settings import get_settings


def _require_langsmith() -> None:
    settings = get_settings()
    if not settings.langsmith_api_key:
        msg = "LANGSMITH_API_KEY is required for Module 2 sandbox demos."
        raise RuntimeError(msg)


def _create_sandbox(client: SandboxClient, prefix: str) -> Any:
    try:
        return client.create_sandbox(name=f"{prefix}-{uuid4().hex[:8]}")
    except Exception as exc:
        msg = (
            "Could not create a LangSmith sandbox. Confirm that LANGSMITH_API_KEY, "
            "LANGSMITH_ENDPOINT, and the workspace are authorized for sandboxes."
        )
        raise RuntimeError(msg) from exc


def run_sandbox() -> str:
    """Run the LangSmith sandbox coding lesson."""

    _require_langsmith()
    client = SandboxClient()
    ls_sandbox = _create_sandbox(client, "lca-deepagents-lab")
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


def run_sales_chart() -> str:
    """Run the LangSmith sandbox sales-chart lesson and download the chart artifact."""

    _require_langsmith()
    client = SandboxClient()
    ls_sandbox = _create_sandbox(client, "lca-deepagents-chart")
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
        out_path = demo_root() / "genre_revenue.png"
        out_path.write_bytes(png_bytes)
        return f"{last_message_content(result)}\nChart saved to {out_path}"
    finally:
        client.delete_sandbox(ls_sandbox.name)
