"""Module 1 basic agent and system-prompt demos."""

from __future__ import annotations

from typing import Any

from deepagents import create_deep_agent

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_01.common import last_message_content
from langchain_intro_deepagents.module_01.prompts import BUTLER_PROMPT


def create_basic_agent() -> Any:
    """Create the smallest possible Deep Agent from the configured model."""

    return create_deep_agent(model=get_chat_model())


def run_basic(question: str = "What is an LLM?") -> str:
    """Run the first course-style Deep Agent call."""

    agent = create_basic_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return last_message_content(result)


def create_prompt_agent() -> Any:
    """Create the system-prompt variant from Module 1."""

    return create_deep_agent(
        model=get_chat_model(),
        system_prompt=BUTLER_PROMPT,
        name="butler_agent",
    )


def run_prompt(question: str = "What is an LLM?") -> str:
    """Run the system-prompt lesson."""

    agent = create_prompt_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return last_message_content(result)
