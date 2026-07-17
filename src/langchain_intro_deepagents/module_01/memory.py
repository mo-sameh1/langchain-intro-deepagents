"""Module 1 thread and checkpointer demo."""

from __future__ import annotations

from deepagents import create_deep_agent
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_01.common import last_message_content


def run_threads() -> dict[str, str]:
    """Show that checkpointers preserve state per thread."""

    agent = create_deep_agent(
        model=get_chat_model(),
        checkpointer=MemorySaver(),
    )
    thread_a: RunnableConfig = {"configurable": {"thread_id": "m1-thread-a"}}
    thread_b: RunnableConfig = {"configurable": {"thread_id": "m1-thread-b"}}

    turn_1 = agent.invoke(
        {"messages": [{"role": "user", "content": "Remember that my favorite color is blue."}]},
        config=thread_a,
    )
    turn_2 = agent.invoke(
        {"messages": [{"role": "user", "content": "What is my favorite color?"}]},
        config=thread_a,
    )
    turn_3 = agent.invoke(
        {"messages": [{"role": "user", "content": "What is my favorite color?"}]},
        config=thread_b,
    )
    return {
        "thread_a_turn_1": last_message_content(turn_1),
        "thread_a_turn_2": last_message_content(turn_2),
        "thread_b_turn_1": last_message_content(turn_3),
    }
