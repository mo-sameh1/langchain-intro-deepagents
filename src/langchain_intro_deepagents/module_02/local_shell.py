"""Module 2 LocalShellBackend demo."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends import LocalShellBackend

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_02.common import demo_root, last_message_content


def create_local_shell_agent() -> Any:
    """Create a shell-capable backend demo that runs on the local host."""

    workspace = demo_root() / "local_shell_workspace"
    workspace.mkdir(parents=True, exist_ok=True)
    fib_file = workspace / "fib.py"
    if fib_file.exists():
        fib_file.unlink()

    backend = LocalShellBackend(
        root_dir=workspace,
        virtual_mode=True,
        timeout=60,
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
    workspace = demo_root() / "local_shell_workspace"
    return f"Workspace: {workspace}\n{last_message_content(result)}"
