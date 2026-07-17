"""Module 2 filesystem backend and permission demo."""

from __future__ import annotations

from typing import Any

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_02.common import demo_root, last_message_content


def _write_reference_file() -> str:
    reference_dir = demo_root() / "reference"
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
    return str(reference_dir)


def create_filesystem_agent() -> Any:
    """Create the filesystem backend and permission demo agent."""

    reference_dir = _write_reference_file()
    return create_deep_agent(
        model=get_chat_model(),
        backend=CompositeBackend(
            default=StateBackend(),
            routes={
                "/reference/": FilesystemBackend(
                    root_dir=reference_dir,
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
