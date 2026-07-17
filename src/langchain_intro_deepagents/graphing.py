"""LangGraph-backed graph rendering helpers for demo commands."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any


def render_graph_mermaid(agent: Any) -> str:
    """Return Mermaid from the agent's actual compiled LangGraph graph."""

    graph = agent.get_graph()
    return str(graph.draw_mermaid())


def write_langgraph_png(agent: Any, output_path: Path) -> Path:
    """Render the agent's actual compiled LangGraph graph as a PNG."""

    graph = agent.get_graph()
    png_bytes = graph.draw_mermaid_png()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(png_bytes)
    return output_path


def open_visual(path: Path) -> bool:
    """Try to open a visual artifact with the desktop default app."""

    try:
        subprocess.Popen(
            ["xdg-open", str(path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except OSError:
        return False
    return True
