"""Inject or reset messages in the Module 5 mock mailbox."""

from __future__ import annotations

import argparse

from langchain_intro_deepagents.module_05.mail import (
    inject_message,
    mailbox_summary,
    reset_mailbox,
)


def main() -> None:
    """CLI for resetting or injecting mock mail."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from", dest="sender", help="Sender address.")
    parser.add_argument("--subject", help="Message subject.")
    parser.add_argument("--body", help="Message body.")
    parser.add_argument("--reset", action="store_true", help="Reset inbox from seed fixtures.")
    args = parser.parse_args()

    if args.reset:
        reset_mailbox()
        print(mailbox_summary())
        return

    if args.sender or args.subject or args.body:
        message = inject_message(
            sender=args.sender or "unknown@example.com",
            subject=args.subject or "(no subject)",
            body=args.body or "",
        )
        print(f"Injected {message['id']} from {message['from']!r}.")
        return

    print(mailbox_summary())


if __name__ == "__main__":
    main()
