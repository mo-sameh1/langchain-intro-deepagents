"""Command-line helpers for Module 4."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from langchain_intro_deepagents.graphing import open_visual, write_langgraph_png
from langchain_intro_deepagents.module_04.agents import (
    async_subagents_explainer,
    create_newsletter_agent,
    run_dynamic,
    run_newsletter,
)
from langchain_intro_deepagents.module_04.common import OUTPUT_DIR
from langchain_intro_deepagents.settings import get_settings


def _print_result(value: Any) -> int:
    print(value)
    return 0


def _print_error(exc: Exception) -> int:
    print(f"{type(exc).__name__}: {exc}")
    return 1


def graph(args: argparse.Namespace) -> int:
    path = write_langgraph_png(
        create_newsletter_agent(),
        Path.cwd() / "artifacts" / "module_04_langgraph.png",
    )
    print(f"LangGraph visual written to: {path}")
    if not args.no_open:
        opened = open_visual(path)
        print("Opened LangGraph visual." if opened else "Could not open visual automatically.")
    return 0


def newsletter(args: argparse.Namespace) -> int:
    if args.groq:
        os.environ["MODEL_PROVIDER"] = "groq"
        if args.groq_model:
            os.environ["GROQ_MODEL"] = args.groq_model
        os.environ["GROQ_MAX_TOKENS"] = str(args.groq_max_tokens)
        get_settings.cache_clear()
    try:
        return _print_result(run_newsletter(demo=args.demo))
    except Exception as exc:
        return _print_error(exc)


def open_newsletter(_: argparse.Namespace) -> int:
    path = OUTPUT_DIR / "newsletter.html"
    if not path.exists():
        print(f"Newsletter not found: {path}")
        print("Run: uv run deepagents-m4 newsletter")
        return 1
    subprocess.Popen(
        ["xdg-open", str(path)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Opened {path}")
    return 0


def async_concepts(_: argparse.Namespace) -> int:
    return _print_result(async_subagents_explainer())


def dynamic(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_dynamic())
    except Exception as exc:
        return _print_error(exc)


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI parser."""

    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    graph_parser = subparsers.add_parser("graph", help="Open Module 4 LangGraph visual")
    graph_parser.add_argument("--no-open", action="store_true", help="Write PNG without opening it")
    graph_parser.set_defaults(func=graph)

    newsletter_parser = subparsers.add_parser(
        "newsletter",
        help="Run the synchronous newsletter team",
    )
    newsletter_parser.add_argument(
        "--demo",
        action="store_true",
        help="Use one genre and shorter research for recording",
    )
    newsletter_parser.add_argument(
        "--groq",
        action="store_true",
        help="Run this command with Groq instead of the default provider",
    )
    newsletter_parser.add_argument(
        "--groq-max-tokens",
        type=int,
        default=700,
        help="Per-response Groq output cap when --groq is used",
    )
    newsletter_parser.add_argument(
        "--groq-model",
        default=None,
        help="Groq model override for this command only",
    )
    newsletter_parser.set_defaults(func=newsletter)
    open_parser = subparsers.add_parser(
        "open-newsletter",
        help="Open the generated HTML newsletter",
    )
    open_parser.set_defaults(func=open_newsletter)
    subparsers.add_parser("async", help="Explain async subagent setup and limits").set_defaults(
        func=async_concepts
    )
    subparsers.add_parser("dynamic", help="Run dynamic subagents through QuickJS").set_defaults(
        func=dynamic
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""

    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
