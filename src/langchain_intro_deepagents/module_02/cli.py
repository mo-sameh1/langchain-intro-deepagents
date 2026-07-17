"""Command-line helpers for Module 2."""

from __future__ import annotations

import argparse
import sys
from typing import Any

from langchain_intro_deepagents.graphing import print_architecture
from langchain_intro_deepagents.module_02.agents import (
    module_graph,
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


def graph(_: argparse.Namespace) -> int:
    print_architecture("Module 2 Deep Agent Environments Architecture", module_graph())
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

    subparsers.add_parser("graph", help="Print Module 2 architecture").set_defaults(func=graph)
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
