"""Command-line helpers for Module 5."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Any

from langchain_intro_deepagents.graphing import open_visual, write_langgraph_png
from langchain_intro_deepagents.module_05.agents import (
    create_sales_assistant_agent,
    direct_diagnostics,
    run_hello,
    run_memory_check,
    run_rfq_read_demo,
    run_sql_check,
    run_territory_demo,
)
from langchain_intro_deepagents.module_05.common import OUTPUTS_DIR, RUNTIME_DIR, ensure_runtime_db
from langchain_intro_deepagents.module_05.mail import mailbox_summary, reset_mailbox


def _print_result(value: Any) -> int:
    print(value)
    return 0


def _print_error(exc: Exception) -> int:
    print(f"{type(exc).__name__}: {exc}")
    return 1


def graph(args: argparse.Namespace) -> int:
    path = write_langgraph_png(
        create_sales_assistant_agent(include_interrupts=False),
        Path.cwd() / "artifacts" / "module_05_langgraph.png",
    )
    print(f"LangGraph visual written to: {path}")
    if not args.no_open:
        opened = open_visual(path)
        print("Opened LangGraph visual." if opened else "Could not open visual automatically.")
    return 0


def hello(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_hello())
    except Exception as exc:
        return _print_error(exc)


def diagnostic(_: argparse.Namespace) -> int:
    try:
        return _print_result(direct_diagnostics())
    except Exception as exc:
        return _print_error(exc)


def memory(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_memory_check())
    except Exception as exc:
        return _print_error(exc)


def sql(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_sql_check())
    except Exception as exc:
        return _print_error(exc)


def territory(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_territory_demo())
    except Exception as exc:
        return _print_error(exc)


def rfq_read(_: argparse.Namespace) -> int:
    try:
        return _print_result(run_rfq_read_demo())
    except Exception as exc:
        return _print_error(exc)


def mail_reset(_: argparse.Namespace) -> int:
    reset_mailbox()
    return _print_result(mailbox_summary())


def mail_list(_: argparse.Namespace) -> int:
    return _print_result(mailbox_summary())


def reset_runtime(_: argparse.Namespace) -> int:
    ensure_runtime_db(reset=True)
    reset_mailbox()
    return _print_result(f"Reset Module 5 runtime state under {RUNTIME_DIR}")


def open_outputs(_: argparse.Namespace) -> int:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    subprocess.Popen(
        ["xdg-open", str(OUTPUTS_DIR)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Opened {OUTPUTS_DIR}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI parser."""

    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    graph_parser = subparsers.add_parser("graph", help="Open Module 5 LangGraph visual")
    graph_parser.add_argument("--no-open", action="store_true", help="Write PNG without opening it")
    graph_parser.set_defaults(func=graph)

    subparsers.add_parser("hello", help="Run minimal deployment graph").set_defaults(func=hello)
    subparsers.add_parser("diagnostic", help="Run deterministic tool diagnostics").set_defaults(
        func=diagnostic
    )
    subparsers.add_parser("memory", help="Check sales assistant AGENTS.md memory").set_defaults(
        func=memory
    )
    subparsers.add_parser("sql", help="Ask the analyst for track count").set_defaults(func=sql)
    subparsers.add_parser("territory", help="Run compact territory report demo").set_defaults(
        func=territory
    )
    subparsers.add_parser("rfq-read", help="Read and summarize the seeded RFQ").set_defaults(
        func=rfq_read
    )
    subparsers.add_parser("mail-reset", help="Reset and show mock mailbox").set_defaults(
        func=mail_reset
    )
    subparsers.add_parser("mail-list", help="Show mock mailbox").set_defaults(func=mail_list)
    subparsers.add_parser("reset-runtime", help="Reset DB and mailbox runtime state").set_defaults(
        func=reset_runtime
    )
    subparsers.add_parser("open-outputs", help="Open Module 5 output directory").set_defaults(
        func=open_outputs
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""

    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
