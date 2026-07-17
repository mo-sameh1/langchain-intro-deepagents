"""Compatibility facade for Module 3 lesson functions."""

from langchain_intro_deepagents.graphing import render_graph_mermaid
from langchain_intro_deepagents.module_03.memory import create_memory_agent, run_memory
from langchain_intro_deepagents.module_03.skills_demo import (
    LEAD_PROMPT,
    PITCH_PROMPT,
    create_skills_agent,
    run_skills,
)
from langchain_intro_deepagents.module_03.summarization import (
    create_summarization_agent,
    run_summarization,
    run_summarization_async,
)

__all__ = [
    "LEAD_PROMPT",
    "PITCH_PROMPT",
    "create_memory_agent",
    "create_skills_agent",
    "create_summarization_agent",
    "module_graph",
    "run_memory",
    "run_skills",
    "run_summarization",
    "run_summarization_async",
]


def module_graph() -> str:
    """Return Mermaid from the Module 3 skills agent's compiled LangGraph graph."""

    return render_graph_mermaid(create_skills_agent())
