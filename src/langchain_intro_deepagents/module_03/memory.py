"""Module 3 long-term memory demo."""

from __future__ import annotations

from typing import Any, cast

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data
from langgraph.store.memory import InMemoryStore

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_03.common import last_message_content

MEMORY_PATH = "/memories/AGENTS.md"
STORE_MEMORY_PATH = "/AGENTS.md"
DEMO_CONTEXT = {"workspace_id": "acme", "user_id": "u_alex"}
INITIAL_MEMORY = """# Project Guidelines

## Code Style
- All functions must have type annotations
- Use f-strings for string formatting
- Maximum line length is 88 characters
- Use `pathlib.Path` for file operations, not `os.path`

## Workflow
- Run tests with: `uv run pytest`
- The CI pipeline runs on every push to `main`
- Open a draft PR early so reviewers can follow along
"""


def namespace_from_context(context: dict[str, Any] | None) -> tuple[str, str, str]:
    """Resolve memory scope from runtime context."""

    resolved = context or {}
    return (
        "memory",
        str(resolved.get("workspace_id", DEMO_CONTEXT["workspace_id"])),
        str(resolved.get("user_id", DEMO_CONTEXT["user_id"])),
    )


def memory_namespace(runtime: Any) -> tuple[str, str, str]:
    """Resolve StoreBackend namespace from LangGraph runtime context."""

    return namespace_from_context(runtime.context)


def seed_memory(store: InMemoryStore, context: dict[str, Any] | None = None) -> None:
    """Seed the demo memory file into the configured namespace."""

    store.put(
        namespace_from_context(context or DEMO_CONTEXT),
        STORE_MEMORY_PATH,
        cast(dict[str, Any], create_file_data(INITIAL_MEMORY)),
    )


def create_memory_agent(
    store: InMemoryStore | None = None,
    *,
    seed: bool = True,
) -> Any:
    """Create an agent with long-term memory routed through StoreBackend."""

    resolved_store = store
    if seed:
        resolved_store = resolved_store or InMemoryStore()
        seed_memory(resolved_store, DEMO_CONTEXT)

    kwargs: dict[str, Any] = {}
    if resolved_store is not None:
        kwargs["store"] = resolved_store

    return create_deep_agent(
        model=get_chat_model(),
        name="Memory_Agent",
        backend=CompositeBackend(
            default=StateBackend(),
            routes={"/memories/": StoreBackend(namespace=memory_namespace)},
        ),
        memory=[MEMORY_PATH],
        system_prompt="You are a helpful coding assistant for this project.",
        **kwargs,
    )


def run_memory() -> str:
    """Run the long-term memory read/write demo."""

    store = InMemoryStore()
    agent = create_memory_agent(store)
    first = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "What tool should I use for file paths in this project?",
                }
            ]
        },
        context=DEMO_CONTEXT,
    )
    second = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Remember: the team switched to ruff for linting. Update your memory."
                    ),
                }
            ]
        },
        context=DEMO_CONTEXT,
    )
    stored_memory = store.get(namespace_from_context(DEMO_CONTEXT), STORE_MEMORY_PATH)
    memory_content = stored_memory.value["content"] if stored_memory else "<missing memory>"

    return "\n\n".join(
        [
            "--- Question 1 ---",
            last_message_content(first),
            "--- Question 2 ---",
            last_message_content(second),
            "--- Store-backed /memories/AGENTS.md after write ---",
            str(memory_content),
        ]
    )
