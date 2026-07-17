# LangChain Intro Deep Agents

Local-first Python workspace for the LangChain Academy Deep Agents course.

The upstream source of truth is `langchain-ai/lca-deepagents`. This repo keeps the lessons as importable Python modules with demo-friendly command-line entrypoints, using Ollama by default and Groq as an alternate provider.

## Setup

```bash
uv sync
uv run deepagents-check-setup
```

Switch providers with `MODEL_PROVIDER=ollama` or `MODEL_PROVIDER=groq`.

## Commands

```bash
uv run deepagents-m1 graph
uv run deepagents-m1 basic
uv run deepagents-m1 prompt
uv run deepagents-m1 tools
uv run deepagents-m1 mcp
uv run deepagents-m1 threads
uv run deepagents-m1 hitl
uv run deepagents-m1 hitl-respond

uv run deepagents-m2 graph
uv run deepagents-m2 filesystem
uv run deepagents-m2 local-shell
uv run deepagents-m2 sandbox
uv run deepagents-m2 sales-chart
uv run deepagents-m2 eval
uv run deepagents-m2 interpreter
```

The `graph` commands render the actual compiled LangGraph graph as PNG files under
`artifacts/` and open them with the desktop viewer when available. Use `--no-open`
to generate the PNG without opening it.
