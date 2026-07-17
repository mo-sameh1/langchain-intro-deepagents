"""Module 5 Chinook Sales Assistant graph and demos."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, cast

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_quickjs import CodeInterpreterMiddleware

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_05.common import (
    MODULE_DIR,
    OUTPUTS_DIR,
    ensure_runtime_db,
    file_content,
    last_message_content,
    result_value,
)
from langchain_intro_deepagents.module_05.mail import mail_tools, reset_mailbox
from langchain_intro_deepagents.module_05.subagents import build_subagents
from langchain_intro_deepagents.module_05.tools.chart import render_pie_chart
from langchain_intro_deepagents.module_05.tools.html import markdown_to_html
from langchain_intro_deepagents.settings import get_settings

SYSTEM_PROMPT = (
    "You are a sales assistant for Jane Peacock, a Sales Support Agent at "
    "Chinook, an online music distributor. Follow your operating manual loaded "
    "from memory and use the matching playbook from /skills/ for each task. "
    "When you need a specialist, delegate with the task tool and set "
    "subagent_type to chinook-analyst, inbox-manager, quote-reviewer, or "
    "genre-researcher. Never call a specialist name as if it were a tool."
)


def create_sales_assistant_agent(
    *,
    include_search: bool | None = None,
    include_interrupts: bool = True,
) -> Any:
    """Create the full Chinook Sales Assistant."""

    ensure_runtime_db()
    backend = FilesystemBackend(root_dir=str(MODULE_DIR), virtual_mode=True)
    settings = get_settings()
    search_enabled = bool(settings.tavily_api_key) if include_search is None else include_search
    return create_deep_agent(
        model=get_chat_model(),
        tools=[markdown_to_html, render_pie_chart, *mail_tools()],
        system_prompt=SYSTEM_PROMPT,
        subagents=cast(
            Any,
            build_subagents(
                backend,
                enable_search=search_enabled,
                mail_tools=mail_tools(),
                include_interrupts=include_interrupts,
            ),
        ),
        skills=["/skills"],
        memory=["/AGENTS.md"],
        backend=backend,
        middleware=[cast(Any, CodeInterpreterMiddleware())],
        name="chinook-sales-assistant",
    )


def mirror_state_files(files: dict[str, Any], out_dir: Path = OUTPUTS_DIR) -> list[str]:
    """Safely mirror state-backed assistant files to disk."""

    out_dir.mkdir(parents=True, exist_ok=True)
    out_root = out_dir.resolve()
    lines = ["", "Writing state-backed assistant files to disk:"]
    for path in sorted(files):
        rel = path[len("/outputs/") :] if path.startswith("/outputs/") else path.lstrip("/")
        dest = (out_dir / rel).resolve()
        if dest != out_root and out_root not in dest.parents:
            lines.append(f"  SKIPPED (escapes output dir): {path}")
            continue
        body = file_content(files[path])
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(body, encoding="utf-8")
        lines.append(f"  {path} -> {dest.relative_to(out_root)} ({len(body):,} chars)")
    return lines


def run_sales_prompt(prompt: str, *, include_interrupts: bool = True) -> str:
    """Run a prompt through the sales assistant and mirror generated files."""

    agent = create_sales_assistant_agent(include_interrupts=include_interrupts)
    result = agent.invoke(
        {"messages": [{"role": "user", "content": prompt}]},
        config={"recursion_limit": 100},
    )
    value = result_value(result)
    output = [last_message_content(result)]
    files = value.get("files", {})
    if isinstance(files, dict) and files:
        output.extend(mirror_state_files(files))
    return "\n".join(output)


def run_memory_check() -> str:
    """Ask the assistant to repeat the diagnostic token from AGENTS.md."""

    return run_sales_prompt(
        "Repeat only the diagnostic token from your operating manual.",
        include_interrupts=False,
    )


def run_sql_check() -> str:
    """Ask the assistant to query the database through the analyst."""

    return run_sales_prompt(
        "Use the task tool to ask the chinook-analyst: how many tracks are in "
        "the Chinook database? Answer with the number only.",
        include_interrupts=False,
    )


def run_territory_demo() -> str:
    """Run a shorter territory-report prompt through the assistant."""

    return run_sales_prompt(
        "Create a compact territory report for Jane's book of business. "
        "Use the territory-report skill, include total revenue and top 3 genres, "
        "call render_pie_chart as m5_territory_chart.png, and save a markdown "
        "report to /outputs/m5_territory_report.md.",
        include_interrupts=False,
    )


def run_rfq_read_demo() -> str:
    """Run a safe RFQ read/summary demo without saving a draft."""

    reset_mailbox()
    return run_sales_prompt(
        "Check the inbox for Morgan Vale's quote request. Summarize the request, "
        "identify whether Morgan is already a customer, and stop before adding "
        "a customer or saving any draft.",
        include_interrupts=False,
    )


def direct_diagnostics() -> str:
    """Run deterministic, non-LLM checks across the Module 5 tool surface."""

    ensure_runtime_db(reset=True)
    reset_mailbox()

    conn = sqlite3.connect(ensure_runtime_db())
    track_count = conn.execute("SELECT COUNT(*) FROM Track").fetchone()[0]
    jane_customers = conn.execute(
        "SELECT COUNT(*) FROM Customer WHERE SupportRepId = 3"
    ).fetchone()[0]
    conn.close()

    chart_result = render_pie_chart.invoke(
        {
            "title": "Diagnostic Revenue Split",
            "labels": ["Rock", "Jazz", "Metal"],
            "values": [120.0, 80.0, 45.0],
            "filename": "m5_diagnostic_chart.png",
        }
    )
    html = markdown_to_html.invoke(
        {
            "markdown_text": "# Diagnostic\n\nThe **sales assistant** renderer works.",
            "title": "Diagnostic",
        }
    )
    store_path = Path("module_05/mail_store.json").resolve()

    return "\n".join(
        [
            "Module 5 deterministic diagnostics",
            f"- Runtime DB: {ensure_runtime_db()}",
            f"- Track count: {track_count}",
            f"- Jane customer count: {jane_customers}",
            f"- Mail store: {store_path}",
            f"- Chart tool: {chart_result}",
            f"- HTML renderer length: {len(str(html))}",
            f"- Mailbox seeded: {json.dumps(reset_mailbox()['inbox'][0], indent=2)[:240]}...",
        ]
    )
