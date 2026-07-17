"""Command-line helpers for Module 2."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from langchain_intro_deepagents.graphing import open_visual, write_langgraph_png
from langchain_intro_deepagents.module_02.agents import (
    create_local_shell_agent,
    run_eval,
    run_filesystem,
    run_interpreter,
    run_local_shell,
    run_sales_chart,
    run_sandbox,
)


def _print_result(value: Any) -> int:
    print(value)
    return 0


def _print_error(exc: Exception) -> int:
    print(f"{type(exc).__name__}: {exc}")
    return 1


def graph(args: argparse.Namespace) -> int:
    path = write_langgraph_png(
        create_local_shell_agent(),
        Path.cwd() / "artifacts" / "module_02_langgraph.png",
    )
    print(f"LangGraph visual written to: {path}")
    if not args.no_open:
        opened = open_visual(path)
        print("Opened LangGraph visual." if opened else "Could not open visual automatically.")
    return 0


def filesystem(_: argparse.Namespace) -> int:
    return _print_result(run_filesystem())


def sandbox(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_sandbox())
    except RuntimeError as exc:
        print(exc)
        return 1


def local_shell(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_local_shell())
    except Exception as exc:
        return _print_error(exc)


def sales_chart(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_sales_chart())
    except RuntimeError as exc:
        print(exc)
        return 1


def eval_demo(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_eval())
    except Exception as exc:
        return _print_error(exc)


def interpreter(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_interpreter())
    except Exception as exc:
        return _print_error(exc)


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI parser."""

    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    graph_parser = subparsers.add_parser("graph", help="Open Module 2 LangGraph visual")
    graph_parser.add_argument("--no-open", action="store_true", help="Write SVG without opening it")
    graph_parser.set_defaults(func=graph)
    subparsers.add_parser("filesystem", help="Run filesystem backend demo").set_defaults(
        func=filesystem
    )
    subparsers.add_parser("sandbox", help="Run LangSmith sandbox demo").set_defaults(func=sandbox)
    subparsers.add_parser("local-shell", help="Run LocalShellBackend demo").set_defaults(
        func=local_shell
    )
    subparsers.add_parser("sales-chart", help="Run sandbox sales chart demo").set_defaults(
        func=sales_chart
    )
    subparsers.add_parser("eval", help="Run QuickJS eval middleware demo").set_defaults(
        func=eval_demo
    )
    subparsers.add_parser("interpreter", help="Run PTC interpreter demo").set_defaults(
        func=interpreter
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""

    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
