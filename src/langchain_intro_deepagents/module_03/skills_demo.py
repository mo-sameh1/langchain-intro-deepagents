"""Module 3 skills demo."""

from __future__ import annotations

from typing import Any

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

from langchain_intro_deepagents.models import get_chat_model
from langchain_intro_deepagents.module_03.common import MODULE_DIR, last_message_content

LEAD_PROMPT = (
    "Qualify this lead: Acme Corp, 200-person logistics company. I spoke with "
    "Sarah Chen, VP of Sales: she's the decision maker. They have $45k budgeted "
    "for CRM this year. Main pain: deals are slipping through the cracks due to "
    "poor pipeline visibility. They want a solution live by end of Q3."
)

PITCH_PROMPT = (
    "Draft a concise outreach pitch for Sarah Chen at Acme Corp. They are a "
    "200-person logistics company with poor pipeline visibility and $45k budgeted "
    "for CRM this year."
)


def create_skills_agent() -> Any:
    """Create a sales assistant that discovers skills from the filesystem backend."""

    backend = FilesystemBackend(root_dir=str(MODULE_DIR), virtual_mode=True)
    return create_deep_agent(
        model=get_chat_model(),
        name="Sales_Assistant",
        backend=backend,
        skills=["/skills"],
        system_prompt="You are a sales assistant.",
    )


def run_skills(prompt: str = LEAD_PROMPT) -> str:
    """Run a skills demo prompt through the sales assistant."""

    agent = create_skills_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": prompt}]})
    return last_message_content(result)
