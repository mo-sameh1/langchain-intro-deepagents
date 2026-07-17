"""Module 1 public LangChain docs MCP demo."""

from __future__ import annotations

import asyncio
from typing import Any, cast

from deepagents import create_deep_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_01.common import last_message_content


async def create_mcp_agent() -> Any:
    """Create an agent with the public LangChain docs MCP search tool."""

    connections = cast(
        Any,
        {
            "docs-langchain": {
                "transport": "http",
                "url": "https://docs.langchain.com/mcp",
            }
        },
    )
    client = MultiServerMCPClient(connections)
    tools = await client.get_tools()
    selected = [tool_ for tool_ in tools if tool_.name == "search_docs_by_lang_chain"]
    if not selected:
        selected = [
            tool_
            for tool_ in tools
            if "search" in tool_.name.lower() and "doc" in tool_.name.lower()
        ]
    if not selected:
        selected = tools
    return create_deep_agent(model=get_chat_model(), tools=selected)


async def run_mcp_async(
    question: str = "Use the LangChain docs MCP tool to explain what MCP is."
) -> str:
    """Run the MCP lesson asynchronously."""

    agent = await create_mcp_agent()
    result = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})
    return last_message_content(result)


def run_mcp(question: str = "Use the LangChain docs MCP tool to explain what MCP is.") -> str:
    """Run the MCP lesson from a synchronous CLI."""

    return asyncio.run(run_mcp_async(question))
