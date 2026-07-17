"""Compatibility facade for Module 1 lesson functions."""

from langchain_intro_deepagents.graphing import render_graph_mermaid
from langchain_intro_deepagents.module_01.basic import (
    create_basic_agent,
    create_prompt_agent,
    run_basic,
    run_prompt,
)
from langchain_intro_deepagents.module_01.common import last_message_content, print_messages
from langchain_intro_deepagents.module_01.hitl import (
    ask_user,
    create_hitl_agent,
    create_hitl_respond_agent,
    run_hitl,
    run_hitl_respond,
    send_email,
)
from langchain_intro_deepagents.module_01.mcp import create_mcp_agent, run_mcp, run_mcp_async
from langchain_intro_deepagents.module_01.memory import run_threads
from langchain_intro_deepagents.module_01.sql import create_sql_agent, read_sql, run_tools

__all__ = [
    "ask_user",
    "create_basic_agent",
    "create_hitl_agent",
    "create_hitl_respond_agent",
    "create_mcp_agent",
    "create_prompt_agent",
    "create_sql_agent",
    "last_message_content",
    "module_graph",
    "print_messages",
    "read_sql",
    "run_basic",
    "run_hitl",
    "run_hitl_respond",
    "run_mcp",
    "run_mcp_async",
    "run_prompt",
    "run_threads",
    "run_tools",
    "send_email",
]


def module_graph() -> str:
    """Return Mermaid from the Module 1 tool agent's compiled LangGraph graph."""

    return render_graph_mermaid(create_sql_agent())
