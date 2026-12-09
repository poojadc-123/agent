"""Specialist agents (nested inside the workflow graph). Built per run so each run uses a fresh token."""

from langchain.agents import create_agent

from .llm import make_llm
from .prompts import CUSTOMER_SPECIALIST_PROMPT, REFUND_SPECIALIST_PROMPT
from .tools import issue_refund, lookup_customer


def customer_agent():
    return create_agent(make_llm(), [lookup_customer], system_prompt=CUSTOMER_SPECIALIST_PROMPT)


def refund_agent():
    return create_agent(make_llm(), [lookup_customer, issue_refund], system_prompt=REFUND_SPECIALIST_PROMPT)
