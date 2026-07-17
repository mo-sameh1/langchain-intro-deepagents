"""Shared helpers for Module 5 demos."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

MODULE_DIR = Path(__file__).parent
RUNTIME_DIR = Path.cwd() / "module_05"
RUNTIME_DATA_DIR = RUNTIME_DIR / "data"
OUTPUTS_DIR = RUNTIME_DIR / "outputs"
MAIL_STORE_PATH = RUNTIME_DIR / "mail_store.json"
SOURCE_DB_PATH = MODULE_DIR / "data" / "chinook.db"
RUNTIME_DB_PATH = RUNTIME_DATA_DIR / "chinook.db"


def ensure_runtime_dirs() -> None:
    """Create runtime folders used by Module 5 commands."""

    RUNTIME_DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


def ensure_runtime_db(*, reset: bool = False) -> Path:
    """Copy the bundled Chinook database into writable runtime storage."""

    ensure_runtime_dirs()
    if reset or not RUNTIME_DB_PATH.exists():
        shutil.copy2(SOURCE_DB_PATH, RUNTIME_DB_PATH)
    return RUNTIME_DB_PATH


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
