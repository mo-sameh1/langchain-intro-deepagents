# LangChain Intro Deep Agents

Local-first Python workspace for the LangChain Academy Deep Agents course.

The upstream source of truth is `langchain-ai/lca-deepagents`. This repo keeps the lessons as importable Python modules with demo-friendly command-line entrypoints, using Ollama by default and Groq as an alternate provider.

## Setup

```bash
uv sync
uv run deepagents-check-setup
```

Switch providers with `MODEL_PROVIDER=ollama` or `MODEL_PROVIDER=groq`.
For Groq demos, start from `.env.example`; the recommended demo model is
`meta-llama/llama-4-scout-17b-16e-instruct`, which keeps the larger Module 4
and Module 5 tool-calling flows inside typical on-demand limits.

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

uv run deepagents-m3 graph
uv run deepagents-m3 summarization
uv run deepagents-m3 skills
uv run deepagents-m3 skills --example pitch
uv run deepagents-m3 memory

uv run deepagents-m4 graph
uv run deepagents-m4 newsletter
uv run deepagents-m4 open-newsletter
uv run deepagents-m4 async
uv run deepagents-m4 dynamic

uv run deepagents-m5 graph
uv run deepagents-m5 hello
uv run deepagents-m5 diagnostic
uv run deepagents-m5 memory
uv run deepagents-m5 sql
uv run deepagents-m5 territory
uv run deepagents-m5 rfq-read
uv run deepagents-m5-mail-server
uv run deepagents-m5-send-to-inbox --reset
```

The `graph` commands render the actual compiled LangGraph graph as PNG files under
`artifacts/` and open them with the desktop viewer when available. Use `--no-open`
to generate the PNG without opening it.

## LangSmith Studio

This repo exposes selected course agents to LangSmith Studio through `langgraph.json`.

```bash
uv run langgraph validate
uv run langgraph dev
```

Studio graphs:

- `module_01_basic`
- `module_01_prompt`
- `module_01_sql_tools`
- `module_01_hitl`
- `module_01_hitl_respond`
- `module_02_filesystem`
- `module_02_eval`
- `module_02_interpreter`
- `module_02_local_shell`
- `module_03_summarization`
- `module_03_skills`
- `module_03_memory`
- `module_04_newsletter`
- `module_04_dynamic`
- `module_05_hello`
- `module_05_sales_assistant`

`module_02_local_shell` runs shell commands on the host through `LocalShellBackend`.
Use it only for controlled local demos.
