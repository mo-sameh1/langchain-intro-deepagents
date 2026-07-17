"""Command-line helpers for Module 3."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from langchain_intro_deepagents.graphing import open_visual, write_langgraph_png
from langchain_intro_deepagents.module_03.agents import (
    LEAD_PROMPT,
    PITCH_PROMPT,
    create_skills_agent,
    run_memory,
    run_skills,
    run_summarization,
)


def _print_result(value: Any) -> int:
    print(value)
    return 0


def _print_error(exc: Exception) -> int:
    print(f"{type(exc).__name__}: {exc}")
    return 1


def graph(args: argparse.Namespace) -> int:
    path = write_langgraph_png(
        create_skills_agent(),
        Path.cwd() / "artifacts" / "module_03_langgraph.png",
    )
    print(f"LangGraph visual written to: {path}")
    if not args.no_open:
        opened = open_visual(path)
        print("Opened LangGraph visual." if opened else "Could not open visual automatically.")
    return 0


def summarization(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_summarization())
    except Exception as exc:
        return _print_error(exc)


def skills(args: argparse.Namespace) -> int:
    prompt = PITCH_PROMPT if args.example == "pitch" else LEAD_PROMPT
    return _print_result(run_skills(prompt))


def memory(_: argparse.Namespace) -> int:
    return _print_result(run_memory())


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI parser."""

    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    graph_parser = subparsers.add_parser("graph", help="Open Module 3 LangGraph visual")
    graph_parser.add_argument("--no-open", action="store_true", help="Write PNG without opening it")
    graph_parser.set_defaults(func=graph)

    subparsers.add_parser("summarization", help="Run summarization demo").set_defaults(
        func=summarization
    )

    skills_parser = subparsers.add_parser("skills", help="Run skills demo")
    skills_parser.add_argument("--example", choices=["lead", "pitch"], default="lead")
    skills_parser.set_defaults(func=skills)

    subparsers.add_parser("memory", help="Run long-term memory demo").set_defaults(func=memory)

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""

    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
