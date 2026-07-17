"""Small graph helpers for demo architecture commands."""

from typing import Any


def render_graph_mermaid(agent: Any) -> str:
    """Return Mermaid for a compiled graph when LangGraph exposes it."""

    graph = agent.get_graph() if hasattr(agent, "get_graph") else None
    if graph is not None and hasattr(graph, "draw_mermaid"):
        return str(graph.draw_mermaid())

    return """flowchart TD
    user["User message"] --> agent["Deep Agent"]
    agent --> tools["Tools / Backend"]
    tools --> agent
    agent --> final["Final answer"]
"""


def print_architecture(title: str, mermaid: str) -> None:
    """Print a compact architecture block that is easy to record."""

    print(f"# {title}")
    print()
    print("```mermaid")
    print(mermaid.rstrip())
    print("```")
