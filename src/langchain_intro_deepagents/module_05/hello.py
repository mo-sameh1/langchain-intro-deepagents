"""Module 5 minimal local-deployment graph."""

from __future__ import annotations

from typing import Any

from deepagents import create_deep_agent

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_05.common import last_message_content


def create_hello_agent() -> Any:
    """Create the minimal graph used to explain local deployment."""

    return create_deep_agent(model=get_chat_model(), name="module-05-hello")


def run_hello() -> str:
    """Run a one-turn smoke test through the minimal graph."""

    result = create_hello_agent().invoke(
        {"messages": [{"role": "user", "content": "Say hi in one sentence."}]}
    )
    return last_message_content(result)
