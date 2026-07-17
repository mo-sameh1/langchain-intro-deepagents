"""Offline mock-mail tools for the Chinook Sales Assistant."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from langchain_core.tools import tool

from langchain_intro_deepagents.module_05.common import MAIL_STORE_PATH, MODULE_DIR, RUNTIME_DIR

SEEDS_DIR = MODULE_DIR / "mcp" / "seeds"


def empty_store() -> dict[str, list[dict[str, Any]]]:
    """Return an empty mailbox store."""

    return {"inbox": [], "drafts": []}


def save_store(store: dict[str, list[dict[str, Any]]]) -> None:
    """Persist the runtime mailbox store."""

    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    MAIL_STORE_PATH.write_text(json.dumps(store, indent=2), encoding="utf-8")


def load_store() -> dict[str, list[dict[str, Any]]]:
    """Read the runtime mailbox store, seeding it on first use."""

    if MAIL_STORE_PATH.exists():
        return json.loads(MAIL_STORE_PATH.read_text(encoding="utf-8"))
    return reset_mailbox()


def reset_mailbox() -> dict[str, list[dict[str, Any]]]:
    """Clear the mailbox and load bundled seed messages."""

    store = empty_store()
    for seed in sorted(SEEDS_DIR.glob("*.json")):
        store["inbox"].append(json.loads(Path(seed).read_text(encoding="utf-8")))
    save_store(store)
    return store


def next_id(messages: list[dict[str, Any]], prefix: str) -> str:
    """Return the next sequential id like msg-1 or draft-1."""

    count = 1 + sum(1 for message in messages if str(message.get("id", "")).startswith(prefix))
    return f"{prefix}-{count}"


def inject_message(
    *,
    sender: str,
    subject: str,
    body: str,
    date: str = "2026-06-14T12:00:00Z",
) -> dict[str, Any]:
    """Inject a message into the runtime inbox."""

    store = load_store()
    message = {
        "id": next_id(store["inbox"], "msg"),
        "from": sender,
        "subject": subject,
        "date": date,
        "body": body,
    }
    store["inbox"].append(message)
    save_store(store)
    return message


@tool
def mail_list_messages(query: str = "") -> list[dict[str, Any]]:
    """List inbox messages as summaries."""

    store = load_store()
    q = query.strip().lower()
    output: list[dict[str, Any]] = []
    for message in store["inbox"]:
        haystack = f"{message.get('subject', '')} {message.get('from', '')}".lower()
        if q and q not in haystack:
            continue
        body = str(message.get("body", ""))
        output.append(
            {
                "id": message.get("id"),
                "from": message.get("from"),
                "subject": message.get("subject"),
                "date": message.get("date"),
                "snippet": body[:140] + ("..." if len(body) > 140 else ""),
            }
        )
    return output


@tool
def mail_read_message(message_id: str) -> dict[str, Any]:
    """Read one inbox message by id."""

    store = load_store()
    for message in store["inbox"]:
        if message.get("id") == message_id:
            return message
    return {"error": f"No message with id {message_id!r}."}


@tool
def mail_create_draft(to: str, subject: str, body: str) -> dict[str, Any]:
    """Save a reply to the drafts folder. This never sends email."""

    store = load_store()
    draft = {
        "id": next_id(store["drafts"], "draft"),
        "to": to,
        "subject": subject,
        "body": body,
    }
    store["drafts"].append(draft)
    save_store(store)
    return {
        "status": "draft_saved",
        "draft_id": draft["id"],
        "to": to,
        "subject": subject,
    }


def mail_tools() -> list[Any]:
    """Return the local mock-mail tools."""

    return [mail_list_messages, mail_read_message, mail_create_draft]


def mailbox_summary() -> str:
    """Return a short mailbox summary for CLI demos."""

    store = load_store()
    lines = [
        f"Inbox: {len(store['inbox'])} message(s)",
        f"Drafts: {len(store['drafts'])} draft(s)",
    ]
    for message in store["inbox"]:
        lines.append(f"- {message.get('id')}: {message.get('from')} | {message.get('subject')}")
    for draft in store["drafts"]:
        lines.append(f"- {draft.get('id')}: to {draft.get('to')} | {draft.get('subject')}")
    return "\n".join(lines)
