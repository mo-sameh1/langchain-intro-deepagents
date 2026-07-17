"""Shared helpers for Module 1 demos."""

from __future__ import annotations

from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).with_name("chinook.db")


def last_message_content(result: Any) -> str:
    """Extract the last non-empty message content from a Deep Agents result."""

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
