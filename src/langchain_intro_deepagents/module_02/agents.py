"""Compatibility facade for Module 2 lesson functions."""

from langchain_intro_deepagents.graphing import render_graph_mermaid
from langchain_intro_deepagents.module_02.common import DB_PATH, demo_root, last_message_content
from langchain_intro_deepagents.module_02.filesystem import (
    create_filesystem_agent,
    run_filesystem,
)
from langchain_intro_deepagents.module_02.interpreter import (
    create_eval_agent,
    create_interpreter_agent,
    query_chinook,
    run_eval,
    run_interpreter,
)
from langchain_intro_deepagents.module_02.local_shell import (
    create_local_shell_agent,
    run_local_shell,
)
from langchain_intro_deepagents.module_02.sandbox import run_sales_chart, run_sandbox

__all__ = [
    "DB_PATH",
    "create_eval_agent",
    "create_filesystem_agent",
    "create_interpreter_agent",
    "create_local_shell_agent",
    "demo_root",
    "last_message_content",
    "module_graph",
    "query_chinook",
    "run_eval",
    "run_filesystem",
    "run_interpreter",
    "run_local_shell",
    "run_sales_chart",
    "run_sandbox",
]


def module_graph() -> str:
    """Return Mermaid from the Module 2 interpreter agent's compiled LangGraph graph."""

    return render_graph_mermaid(create_interpreter_agent())
