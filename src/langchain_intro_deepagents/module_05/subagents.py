"""Specialist subagents for the Chinook Sales Assistant."""

from __future__ import annotations

from typing import Any

from deepagents import FilesystemPermission, MemoryMiddleware
from deepagents.backends.protocol import BackendProtocol

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_05.tools.search import internet_search
from langchain_intro_deepagents.module_05.tools.sql import (
    add_customer,
    introspect_schema,
    query_chinook,
)

APPROVE_EDIT_REJECT = {"allowed_decisions": ["approve", "edit", "reject"]}

ANALYST_PROMPT = """You are the chinook-analyst, the data specialist for the
Chinook Sales Assistant. You are the only agent that touches the database.

Detailed operating instructions and the database schema live in your memory.
Follow them. Answer with exact figures from query_chinook, learn the schema
with introspect_schema when needed, and use add_customer only when asked to add
a genuinely new customer."""

INBOX_PROMPT = """You are the inbox-manager, the email specialist for the
Chinook Sales Assistant. You own Jane's inbox and are the only agent that
touches it.

Use mail_list_messages to find messages, mail_read_message to read one message,
and mail_create_draft to save a reply draft. Drafts are never sent."""

REVIEWER_PROMPT = """You are the quote-reviewer. You receive a drafted quote and
check arithmetic, discounts, totals, and pricing plausibility.

Reply concisely: either "Looks correct" or a short list of corrections."""

GENRE_PROMPT = """You are a music journalist researching one genre for an online
music distributor's weekly newsletter.

Use internet_search, save raw results to /research/<genre>/sources.md, then
return only one polished markdown section headed ## <Genre>."""


def build_subagents(
    backend: BackendProtocol,
    *,
    enable_search: bool,
    mail_tools: list[Any],
    include_interrupts: bool = True,
) -> list[dict[str, Any]]:
    """Return the sales assistant's specialist subagent specs."""

    analyst: dict[str, Any] = {
        "name": "chinook-analyst",
        "description": (
            "Query the Chinook database for catalogue prices, customer records, "
            "purchase history, and territory metrics, and add new customers with approval."
        ),
        "system_prompt": ANALYST_PROMPT,
        "tools": [query_chinook, introspect_schema, add_customer],
        "model": get_chat_model(),
        "middleware": [
            MemoryMiddleware(
                backend=backend,
                sources=["/agents/chinook-analyst/AGENTS.md"],
            )
        ],
    }
    if include_interrupts:
        analyst["interrupt_on"] = {"add_customer": APPROVE_EDIT_REJECT}

    quote_reviewer = {
        "name": "quote-reviewer",
        "description": (
            "Review a drafted quote for arithmetic, discounts, totals, and sane pricing."
        ),
        "system_prompt": REVIEWER_PROMPT,
        "model": get_chat_model(),
    }

    inbox_manager: dict[str, Any] = {
        "name": "inbox-manager",
        "description": (
            "Read Jane's inbox and save reply drafts. Delegate all email work here."
        ),
        "system_prompt": INBOX_PROMPT,
        "tools": mail_tools,
        "model": get_chat_model(),
    }
    if include_interrupts:
        inbox_manager["interrupt_on"] = {"mail_create_draft": APPROVE_EDIT_REJECT}

    subagents: list[dict[str, Any]] = [analyst, quote_reviewer, inbox_manager]

    if enable_search:
        subagents.append(
            {
                "name": "genre-researcher",
                "description": (
                    "Research one music genre and write a short newsletter segment."
                ),
                "system_prompt": GENRE_PROMPT,
                "tools": [internet_search],
                "model": get_chat_model(),
                "permissions": [
                    FilesystemPermission(
                        operations=["read", "write"],
                        paths=["/research/**"],
                        mode="allow",
                    ),
                    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
                ],
            }
        )

    return subagents
