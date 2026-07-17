"""Tavily search tool for the newsletter researcher subagent."""

from __future__ import annotations

from typing import Any

from langchain_core.tools import tool
from tavily import TavilyClient

from langchain_intro_deepagents.settings import get_settings


@tool
def internet_search(query: str, max_results: int = 5) -> dict[str, Any]:
    """Search the web for recent music news."""

    settings = get_settings()
    if not settings.tavily_api_key:
        msg = "TAVILY_API_KEY is required for newsletter research."
        raise RuntimeError(msg)

    tavily = TavilyClient(api_key=settings.tavily_api_key)
    return tavily.search(query, max_results=max_results, topic="news")
