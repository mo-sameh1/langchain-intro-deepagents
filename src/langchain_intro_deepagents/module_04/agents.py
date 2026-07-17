"""Compatibility facade for Module 4 lesson functions."""

from langchain_intro_deepagents.graphing import render_graph_mermaid
from langchain_intro_deepagents.module_04.concepts import (
    async_subagents_explainer,
    create_dynamic_agent,
    run_dynamic,
)
from langchain_intro_deepagents.module_04.newsletter import (
    create_newsletter_agent,
    run_newsletter,
)

__all__ = [
    "async_subagents_explainer",
    "create_dynamic_agent",
    "create_newsletter_agent",
    "module_graph",
    "run_dynamic",
    "run_newsletter",
]


def module_graph() -> str:
    """Return Mermaid from the Module 4 newsletter agent's compiled graph."""

    return render_graph_mermaid(create_newsletter_agent())
