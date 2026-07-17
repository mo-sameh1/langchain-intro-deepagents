"""Local mock-mail MCP server for the Module 5 sales assistant."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from langchain_intro_deepagents.module_05.mail import (
    load_store,
)
from langchain_intro_deepagents.module_05.mail import (
    mail_create_draft as local_mail_create_draft,
)
from langchain_intro_deepagents.module_05.mail import (
    mail_list_messages as local_mail_list_messages,
)
from langchain_intro_deepagents.module_05.mail import (
    mail_read_message as local_mail_read_message,
)

mcp = FastMCP("mock-mail", host="127.0.0.1", port=5002)


@mcp.tool()
def mail_list_messages(query: str = "") -> list[dict]:
    """List inbox messages."""

    return local_mail_list_messages.invoke({"query": query})


@mcp.tool()
def mail_read_message(message_id: str) -> dict:
    """Read one inbox message by id."""

    return local_mail_read_message.invoke({"message_id": message_id})


@mcp.tool()
def mail_create_draft(to: str, subject: str, body: str) -> dict:
    """Create a reply draft. This never sends email."""

    return local_mail_create_draft.invoke({"to": to, "subject": subject, "body": body})


def main() -> None:
    """Run the mock mail MCP server."""

    load_store()
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
