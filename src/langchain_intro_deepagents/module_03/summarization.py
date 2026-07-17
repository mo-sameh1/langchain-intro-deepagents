"""Module 3 summarization and context-management demo."""

from __future__ import annotations

import asyncio
from typing import Any, cast

from deepagents import create_deep_agent
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_03.common import last_message_content

SUMMARY_THREAD: RunnableConfig = {"configurable": {"thread_id": "m3-summarization-demo"}}


def create_summarization_agent(*, include_checkpointer: bool = True) -> Any:
    """Create the summarization demo agent with a deliberately small context profile."""

    model = get_chat_model()
    profile = getattr(model, "profile", None) or {}
    cast(Any, model).profile = {**profile, "max_input_tokens": 700}

    kwargs: dict[str, Any] = {}
    if include_checkpointer:
        kwargs["checkpointer"] = MemorySaver()

    return create_deep_agent(
        model=model,
        system_prompt="You are a helpful assistant. Keep every response to one sentence.",
        **kwargs,
    )


async def _turn(agent: Any, message: str) -> str:
    result = await agent.ainvoke(
        {"messages": [HumanMessage(content=message)]},
        config=SUMMARY_THREAD,
    )
    return last_message_content(result)


async def _state_line(agent: Any) -> str:
    state = await agent.aget_state(SUMMARY_THREAD)
    messages = state.values.get("messages", [])
    event = state.values.get("_summarization_event")
    line = f"  stored : {len(messages)} message(s) (raw history, never trimmed)"
    if event:
        cutoff = event.get("cutoff_index", "?")
        line += f"\n  model saw : summary + messages[{cutoff}:]  [SUMMARIZED]"
    return line


async def run_summarization_async() -> str:
    """Run the multi-turn summarization demo."""

    agent = create_summarization_agent()
    turns = [
        "My name is Alex. I work at Acme Corp.",
        "What is 2 + 2?",
        "I have been building a distributed cache for three months.",
        "What is the capital of France?",
        "What do you remember about me?",
    ]

    output: list[str] = []
    for index, message in enumerate(turns, 1):
        output.append("\n" + "-" * 50)
        output.append(f"Turn {index}  User:  {message}")
        response = await _turn(agent, message)
        output.append(f"Turn {index}  Agent: {response}")
        output.append(await _state_line(agent))
    return "\n".join(output).strip()


def run_summarization() -> str:
    """Run the summarization demo from a synchronous CLI."""

    return asyncio.run(run_summarization_async())
