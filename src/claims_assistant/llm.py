"""LLM factory. Every model call goes through Federated Guardrails, which holds the provider API key.

Build a new client per call: the runtime caches the agent's access token and renews it before expiry."""

import os

from langchain_anthropic import ChatAnthropic

from .runtime import runtime


def make_llm() -> ChatAnthropic:
    return ChatAnthropic(
        model=os.environ.get("PTY_MODEL", "claude-haiku-4-5"),
        max_tokens=1024,
        max_retries=0,
        **runtime().anthropic_kwargs(),
    )
