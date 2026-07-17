"""Command-line helpers for Module 1."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from langchain_intro_deepagents.graphing import open_visual, write_langgraph_png
from langchain_intro_deepagents.module_01.agents import (
    create_sql_agent,
    run_basic,
    run_hitl,
    run_hitl_respond,
    run_mcp,
    run_prompt,
    run_threads,
    run_tools,
)


def _print_result(value: Any) -> int:
    if isinstance(value, dict):
        for key, item in value.items():
            print(f"\n## {key}")
            print(item)
    else:
        print(value)
    return 0


def graph(args: argparse.Namespace) -> int:
    path = write_langgraph_png(
        create_sql_agent(),
        Path.cwd() / "artifacts" / "module_01_langgraph.png",
    )
    print(f"LangGraph visual written to: {path}")
    if not args.no_open:
        opened = open_visual(path)
        print("Opened LangGraph visual." if opened else "Could not open visual automatically.")
    return 0


def basic(args: argparse.Namespace) -> int:
    return _print_result(run_basic(args.question))


def prompt(args: argparse.Namespace) -> int:
    return _print_result(run_prompt(args.question))


def tools(args: argparse.Namespace) -> int:
    return _print_result(run_tools(args.question))


def mcp(args: argparse.Namespace) -> int:
    return _print_result(run_mcp(args.question))


def threads(_: argparse.Namespace) -> int:
    return _print_result(run_threads())


def hitl(args: argparse.Namespace) -> int:
    return _print_result(run_hitl(args.decision, args.edited_body))


def hitl_respond(args: argparse.Namespace) -> int:
    return _print_result(run_hitl_respond(args.choice))


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI parser."""

    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    graph_parser = subparsers.add_parser("graph", help="Open Module 1 LangGraph visual")
    graph_parser.add_argument("--no-open", action="store_true", help="Write SVG without opening it")
    graph_parser.set_defaults(func=graph)

    basic_parser = subparsers.add_parser("basic", help="Run the smallest Deep Agent")
    basic_parser.add_argument("--question", default="What is an LLM?")
    basic_parser.set_defaults(func=basic)

    prompt_parser = subparsers.add_parser("prompt", help="Run the system prompt example")
    prompt_parser.add_argument("--question", default="What is an LLM?")
    prompt_parser.set_defaults(func=prompt)

    tools_parser = subparsers.add_parser("tools", help="Run the SQL tool example")
    tools_parser.add_argument("--question", default="Which five genres have the most tracks?")
    tools_parser.set_defaults(func=tools)

    mcp_parser = subparsers.add_parser("mcp", help="Run the public LangChain docs MCP example")
    mcp_parser.add_argument(
        "--question",
        default="Use the LangChain docs MCP tool to explain what MCP is.",
    )
    mcp_parser.set_defaults(func=mcp)

    subparsers.add_parser("threads", help="Run the checkpointer/thread example").set_defaults(
        func=threads
    )

    hitl_parser = subparsers.add_parser("hitl", help="Run the approve/edit/reject HITL example")
    hitl_parser.add_argument("--decision", choices=["approve", "edit", "reject"], default="approve")
    hitl_parser.add_argument("--edited-body", default=None)
    hitl_parser.set_defaults(func=hitl)

    respond_parser = subparsers.add_parser("hitl-respond", help="Run the respond HITL example")
    respond_parser.add_argument("--choice", default="ask for a short extension")
    respond_parser.set_defaults(func=hitl_respond)

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""

    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
