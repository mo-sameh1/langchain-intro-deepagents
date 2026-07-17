"""Shared helpers for Module 2 demos."""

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


def demo_root() -> Path:
    """Return the repo-root runtime folder used by Module 2 commands."""

    root = Path.cwd() / "module_02"
    root.mkdir(exist_ok=True)
    return root
