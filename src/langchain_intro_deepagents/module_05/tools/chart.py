"""Chart rendering tool for the Chinook Sales Assistant."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from langchain_core.tools import tool

from langchain_intro_deepagents.module_05.common import OUTPUTS_DIR


@tool
def render_pie_chart(title: str, labels: list[str], values: list[float], filename: str) -> str:
    """Render a labeled pie chart and save it as a PNG in module_05/outputs."""

    if len(labels) != len(values):
        return "Error: labels and values must be the same length."

    safe_name = Path(filename).name
    if not safe_name:
        return "Error: filename must not be empty."

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUTS_DIR / safe_name

    fig, ax = plt.subplots()
    ax.pie(values, labels=labels, autopct="%1.0f%%")
    ax.set_title(title)
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)

    return f"Saved to {path}"
