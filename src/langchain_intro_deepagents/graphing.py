"""Small graph helpers for demo architecture commands."""

from __future__ import annotations

import html
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class VisualNode:
    """One node in a visual architecture diagram."""

    key: str
    label: str
    x: int
    y: int
    width: int = 210
    height: int = 70


@dataclass(frozen=True)
class VisualEdge:
    """One directional edge in a visual architecture diagram."""

    source: str
    target: str
    label: str = ""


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


def _node_center(node: VisualNode) -> tuple[int, int]:
    return (node.x + node.width // 2, node.y + node.height // 2)


def _edge_points(source: VisualNode, target: VisualNode) -> tuple[int, int, int, int]:
    source_x, source_y = _node_center(source)
    target_x, target_y = _node_center(target)

    if abs(target_x - source_x) >= abs(target_y - source_y):
        if target_x >= source_x:
            return source.x + source.width, source_y, target.x, target_y
        return source.x, source_y, target.x + target.width, target_y

    if target_y >= source_y:
        return source_x, source.y + source.height, target_x, target.y
    return source_x, source.y, target_x, target.y + target.height


def _label_lines(label: str, max_chars: int = 24) -> list[str]:
    words = label.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) > max_chars and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def _render_node(node: VisualNode) -> str:
    lines = _label_lines(node.label)
    first_y = node.y + node.height // 2 - (len(lines) - 1) * 10
    text = "\n".join(
        (
            f'<text x="{node.x + node.width / 2}" y="{first_y + index * 20}" '
            f'text-anchor="middle" class="node-text">{html.escape(line)}</text>'
        )
        for index, line in enumerate(lines)
    )
    return f"""
<g>
  <rect x="{node.x}" y="{node.y}" width="{node.width}" height="{node.height}" rx="8" class="node"/>
  {text}
</g>"""


def _render_edge(edge: VisualEdge, nodes: dict[str, VisualNode]) -> str:
    source = nodes[edge.source]
    target = nodes[edge.target]
    x1, y1, x2, y2 = _edge_points(source, target)
    label = ""
    if edge.label:
        label = (
            f'<text x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 - 8}" '
            f'text-anchor="middle" class="edge-label">{html.escape(edge.label)}</text>'
        )
    return f"""
<g>
  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="edge"/>
  {label}
</g>"""


def write_architecture_svg(
    title: str,
    nodes: list[VisualNode],
    edges: list[VisualEdge],
    output_path: Path,
    *,
    width: int,
    height: int,
) -> Path:
    """Write a standalone SVG architecture diagram."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    node_map = {node.key: node for node in nodes}
    edge_markup = "\n".join(_render_edge(edge, node_map) for edge in edges)
    node_markup = "\n".join(_render_node(node) for node in nodes)
    escaped_title = html.escape(title)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"
     viewBox="0 0 {width} {height}" role="img" aria-label="{escaped_title}">
<defs>
  <marker id="arrow" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto">
    <path d="M2,2 L10,6 L2,10 Z" fill="#2563eb"/>
  </marker>
  <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#0f172a" flood-opacity="0.12"/>
  </filter>
</defs>
<style>
  .bg {{ fill: #f8fafc; }}
  .title {{ font: 700 28px Arial, sans-serif; fill: #0f172a; }}
  .subtitle {{ font: 400 15px Arial, sans-serif; fill: #475569; }}
  .node {{ fill: #ffffff; stroke: #2563eb; stroke-width: 2; filter: url(#shadow); }}
  .node-text {{ font: 600 14px Arial, sans-serif; fill: #0f172a; dominant-baseline: middle; }}
  .edge {{ stroke: #2563eb; stroke-width: 2.4; marker-end: url(#arrow); }}
  .edge-label {{
    font: 600 12px Arial, sans-serif;
    fill: #334155;
    paint-order: stroke;
    stroke: #f8fafc;
    stroke-width: 5;
  }}
</style>
<rect width="100%" height="100%" class="bg"/>
<text x="40" y="46" class="title">{escaped_title}</text>
<text x="40" y="72" class="subtitle">Visual architecture for the recording demo</text>
{edge_markup}
{node_markup}
</svg>
"""
    output_path.write_text(svg, encoding="utf-8")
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


def module_01_visual(output_dir: Path) -> Path:
    """Write the Module 1 visual graph."""

    nodes = [
        VisualNode("user", "User message", 40, 180),
        VisualNode("agent", "Deep Agent loop", 310, 180),
        VisualNode("model", "Model: Ollama or Groq", 580, 80),
        VisualNode("tools", "Tools: SQL, MCP, email, ask_user", 580, 180, width=250),
        VisualNode("memory", "MemorySaver threads", 580, 280),
        VisualNode("final", "Answer or HITL interrupt", 890, 180, width=240),
    ]
    edges = [
        VisualEdge("user", "agent"),
        VisualEdge("agent", "model"),
        VisualEdge("agent", "tools"),
        VisualEdge("agent", "memory"),
        VisualEdge("agent", "final"),
    ]
    return write_architecture_svg(
        "Module 1 Deep Agents Architecture",
        nodes,
        edges,
        output_dir / "module_01_architecture.svg",
        width=1180,
        height=430,
    )


def module_02_visual(output_dir: Path) -> Path:
    """Write the Module 2 visual graph."""

    nodes = [
        VisualNode("user", "User task", 40, 250),
        VisualNode("agent", "Deep Agent environment", 300, 250, width=240),
        VisualNode("state", "StateBackend scratch files", 610, 60, width=245),
        VisualNode("filesystem", "FilesystemBackend /reference", 610, 160, width=245),
        VisualNode("local_shell", "LocalShellBackend execute", 610, 260, width=245),
        VisualNode("sandbox", "LangSmithSandbox optional", 610, 360, width=245),
        VisualNode("eval", "QuickJS eval middleware", 610, 460, width=245),
        VisualNode("sqlite", "Chinook SQLite via PTC", 940, 460, width=230),
        VisualNode("final", "Answer or artifact", 940, 250, width=230),
    ]
    edges = [
        VisualEdge("user", "agent"),
        VisualEdge("agent", "state"),
        VisualEdge("agent", "filesystem"),
        VisualEdge("agent", "local_shell"),
        VisualEdge("agent", "sandbox"),
        VisualEdge("agent", "eval"),
        VisualEdge("eval", "sqlite"),
        VisualEdge("agent", "final"),
    ]
    return write_architecture_svg(
        "Module 2 Agent Environments Architecture",
        nodes,
        edges,
        output_dir / "module_02_architecture.svg",
        width=1220,
        height=600,
    )
