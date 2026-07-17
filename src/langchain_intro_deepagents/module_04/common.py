"""Shared helpers for Module 4 demos."""

from __future__ import annotations

from pathlib import Path
from typing import Any

MODULE_DIR = Path(__file__).parent
OUTPUT_DIR = Path.cwd() / "module_04" / "output"


def last_message_content(result: Any) -> str:
    """Extract the last non-empty message content from a Deep Agents result."""

    value = result.value if hasattr(result, "value") else result
    messages = value.get("messages", []) if isinstance(value, dict) else []
    for message in reversed(messages):
        content = getattr(message, "content", message)
        if content:
            return str(content)
    return ""


def result_value(result: Any) -> dict[str, Any]:
    """Return a result object as a plain mapping where possible."""

    value = result.value if hasattr(result, "value") else result
    return value if isinstance(value, dict) else {}


def file_content(file_data: Any) -> str:
    """Read Deep Agents FileData content as text."""

    body = file_data.get("content") if isinstance(file_data, dict) else file_data
    return "\n".join(body) if isinstance(body, list) else str(body)
