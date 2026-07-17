"""LangSmith Studio graph entrypoints for course demos."""

from langchain_intro_deepagents.module_01.basic import create_basic_agent, create_prompt_agent
from langchain_intro_deepagents.module_01.hitl import create_hitl_agent, create_hitl_respond_agent
from langchain_intro_deepagents.module_01.sql import create_sql_agent
from langchain_intro_deepagents.module_02.filesystem import create_filesystem_agent
from langchain_intro_deepagents.module_02.interpreter import (
    create_eval_agent,
    create_interpreter_agent,
)
from langchain_intro_deepagents.module_02.local_shell import create_local_shell_agent
from langchain_intro_deepagents.module_03.memory import create_memory_agent
from langchain_intro_deepagents.module_03.skills_demo import create_skills_agent
from langchain_intro_deepagents.module_03.summarization import create_summarization_agent
from langchain_intro_deepagents.module_04.concepts import create_dynamic_agent
from langchain_intro_deepagents.module_04.newsletter import create_newsletter_agent
from langchain_intro_deepagents.module_05.hello import create_hello_agent
from langchain_intro_deepagents.module_05.sales_assistant import create_sales_assistant_agent

module_01_basic = create_basic_agent()
module_01_prompt = create_prompt_agent()
module_01_sql_tools = create_sql_agent()
module_01_hitl = create_hitl_agent(include_checkpointer=False)
module_01_hitl_respond = create_hitl_respond_agent(include_checkpointer=False)

module_02_filesystem = create_filesystem_agent()
module_02_eval = create_eval_agent()
module_02_interpreter = create_interpreter_agent()

# LocalShellBackend executes commands on the host. Keep this Studio graph for
# controlled local demos only.
module_02_local_shell = create_local_shell_agent()

module_03_summarization = create_summarization_agent(include_checkpointer=False)
module_03_skills = create_skills_agent()
module_03_memory = create_memory_agent(seed=False)

module_04_newsletter = create_newsletter_agent()
module_04_dynamic = create_dynamic_agent()

module_05_hello = create_hello_agent()
module_05_sales_assistant = create_sales_assistant_agent(include_interrupts=False)
