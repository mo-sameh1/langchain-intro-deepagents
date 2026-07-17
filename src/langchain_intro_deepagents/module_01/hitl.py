"""Module 1 human-in-the-loop demos."""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Any, Literal, cast

from deepagents import create_deep_agent
from langchain_core.messages import BaseMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_01.common import last_message_content
from langchain_intro_deepagents.module_01.prompts import EMAIL_PROMPT, EMAIL_RESPOND_PROMPT


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email to a recipient."""

    return f"Email sent to {to} with subject {subject!r}. Body: {body}"


@tool
def ask_user(question: str, choices: list[str]) -> str:
    """Ask the user a clarifying question with a fixed set of choices."""

    return json.dumps({"question": question, "choices": choices})


def _first_interrupt(result: Any) -> dict[str, Any]:
    interrupts = getattr(result, "interrupts", None)
    if interrupts:
        value = interrupts[0].value
        if isinstance(value, dict):
            return value
    return {}


def _tool_message_contents(messages: Sequence[BaseMessage]) -> list[str]:
    contents: list[str] = []
    for message in messages:
        if getattr(message, "type", "") == "tool":
            contents.append(str(getattr(message, "content", "")))
    return contents


def create_hitl_agent(*, include_checkpointer: bool = True) -> Any:
    """Create the approval-style human-in-the-loop agent."""

    kwargs: dict[str, Any] = {}
    if include_checkpointer:
        kwargs["checkpointer"] = MemorySaver()

    return create_deep_agent(
        model=get_chat_model(),
        tools=[send_email],
        system_prompt=EMAIL_PROMPT,
        interrupt_on={"send_email": True},
        **kwargs,
    )


def create_hitl_respond_agent(*, include_checkpointer: bool = True) -> Any:
    """Create the respond-style human-in-the-loop agent."""

    kwargs: dict[str, Any] = {}
    if include_checkpointer:
        kwargs["checkpointer"] = MemorySaver()

    return create_deep_agent(
        model=get_chat_model(),
        tools=[ask_user, send_email],
        system_prompt=EMAIL_RESPOND_PROMPT,
        interrupt_on={
            "ask_user": {"allowed_decisions": ["respond"]},
            "send_email": {"allowed_decisions": ["approve", "edit", "reject"]},
        },
        **kwargs,
    )


def run_hitl(
    decision: Literal["approve", "reject", "edit"] = "approve",
    edited_body: str | None = None,
) -> str:
    """Run the approval-style human-in-the-loop lesson."""

    agent = create_hitl_agent()
    config: RunnableConfig = {"configurable": {"thread_id": "m1-hitl-demo"}}
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Send an email to jane@example.com saying I will be 10 minutes late."
                    ),
                }
            ]
        },
        config=config,
        version="v2",
    )

    decisions: list[dict[str, Any]] = []
    for request in _first_interrupt(result).get("action_requests", []):
        if decision == "approve":
            decisions.append({"type": "approve"})
        elif decision == "edit":
            edited_args = dict(request["args"])
            edited_args["body"] = edited_body or "I will be 10 minutes late. Thank you."
            decisions.append(
                {
                    "type": "edit",
                    "edited_action": {"name": request["name"], "args": edited_args},
                }
            )
        else:
            decisions.append({"type": "reject", "message": "User rejected this email draft."})

    resumed = agent.invoke(
        cast(Any, Command(resume={"decisions": decisions})),
        config=config,
        version="v2",
    )
    value = resumed.value if hasattr(resumed, "value") else resumed
    messages = value.get("messages", []) if isinstance(value, dict) else []
    tool_contents = _tool_message_contents(messages)
    if tool_contents:
        return "\n".join(tool_contents)
    return last_message_content(resumed)


def run_hitl_respond(choice: str = "ask for a short extension") -> str:
    """Run the respond-style human-in-the-loop lesson."""

    agent = create_hitl_respond_agent()
    config: RunnableConfig = {"configurable": {"thread_id": "m1-hitl-respond-demo"}}
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Email professor.weng@university.edu that I'll be late, but first "
                        "check whether I should just apologize or ask for a short extension."
                    ),
                }
            ]
        },
        config=config,
        version="v2",
    )

    while getattr(result, "interrupts", None):
        decisions: list[dict[str, Any]] = []
        for request in _first_interrupt(result).get("action_requests", []):
            if request["name"] == "ask_user":
                decisions.append({"type": "respond", "message": choice})
            elif request["name"] == "send_email":
                decisions.append({"type": "approve"})
        result = agent.invoke(
            cast(Any, Command(resume={"decisions": decisions})),
            config=config,
            version="v2",
        )

    value = result.value if hasattr(result, "value") else result
    messages = value.get("messages", []) if isinstance(value, dict) else []
    tool_contents = _tool_message_contents(messages)
    if tool_contents:
        return "\n".join(tool_contents)
    return last_message_content(result)
