"""Compatibility facade for Module 5 lesson functions."""

from langchain_intro_deepagents.graphing import render_graph_mermaid
from langchain_intro_deepagents.module_05.hello import create_hello_agent, run_hello
from langchain_intro_deepagents.module_05.sales_assistant import (
    create_sales_assistant_agent,
    direct_diagnostics,
    run_memory_check,
    run_rfq_read_demo,
    run_sales_prompt,
    run_sql_check,
    run_territory_demo,
)

__all__ = [
    "create_hello_agent",
    "create_sales_assistant_agent",
    "direct_diagnostics",
    "module_graph",
    "run_hello",
    "run_memory_check",
    "run_rfq_read_demo",
    "run_sales_prompt",
    "run_sql_check",
    "run_territory_demo",
]


def module_graph() -> str:
    """Return Mermaid from the Module 5 sales assistant's compiled graph."""

    return render_graph_mermaid(create_sales_assistant_agent(include_interrupts=False))
