"""Module 4 conceptual demos for async and dynamic subagents."""

from __future__ import annotations

from textwrap import dedent
from typing import Any, cast

from deepagents import AsyncSubAgent, create_deep_agent
from langchain_quickjs import CodeInterpreterMiddleware

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_04.common import last_message_content

TRANSCRIPTS = [
    "Customer loves the product but cannot find invoice exports.",
    "Prospect needs SSO before security review can approve rollout.",
    "User reports the dashboard loads slowly on Monday mornings.",
]

SUMMARIZER_PROMPT = """You summarize one support or sales transcript.

Return exactly two concise bullet points:
- main issue
- recommended next step"""


def create_dynamic_agent() -> Any:
    """Create an interpreter-enabled agent that can dispatch subagents from code."""

    summarizer = {
        "name": "transcript-summarizer",
        "description": "Summarize one transcript and return the issue plus next step.",
        "system_prompt": SUMMARIZER_PROMPT,
        "model": get_chat_model(),
    }
    return create_deep_agent(
        model=get_chat_model(),
        subagents=cast(Any, [summarizer]),
        middleware=[cast(Any, CodeInterpreterMiddleware(timeout=30.0, max_result_chars=6000))],
        system_prompt=(
            "You demonstrate dynamic subagents. When the user asks for a workflow, "
            "use eval JavaScript and call task() from inside the code, once per item. "
            "Do not enumerate the items manually as separate top-level task tool calls."
        ),
    )


def run_dynamic() -> str:
    """Run a small dynamic-subagent workflow through QuickJS."""

    transcript_block = "\n".join(f"{index}. {text}" for index, text in enumerate(TRANSCRIPTS, 1))
    result = create_dynamic_agent().invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Run a workflow that summarizes every transcript below. "
                        "Use eval JavaScript with Promise.all and task() so code "
                        "enumerates the transcripts, then synthesize the results.\n\n"
                        f"{transcript_block}"
                    ),
                }
            ]
        },
        config={"recursion_limit": 50, "configurable": {"thread_id": "m4-dynamic-demo"}},
    )
    return last_message_content(result)


def async_subagents_explainer() -> str:
    """Return an honest async-subagent setup summary without faking a remote run."""

    spec: AsyncSubAgent = {
        "name": "researcher",
        "description": "Long-running research agent on a remote Agent Protocol server.",
        "graph_id": "research_agent",
        "url": "https://example.langgraph.app",
    }
    return dedent(
        f"""
        Async subagents are not a local background thread.

        They are configured as AsyncSubAgent specs like:

        {spec}

        Deep Agents then exposes five tools to the supervisor:
        - start_async_task
        - check_async_task
        - update_async_task
        - cancel_async_task
        - list_async_tasks

        A real run requires a deployed Agent Protocol / LangGraph server. This repo
        does not fake one, so the recording should present this command as the
        architecture/setup explanation and use the synchronous newsletter team as
        the physical Module 4 lab.
        """
    ).strip()
