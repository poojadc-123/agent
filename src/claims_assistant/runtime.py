"""Process-wide Protegrity runtime (agent identity and Federated Guardrails endpoints)."""

from functools import lru_cache

from pty_agent_sdk import AgentRuntime


@lru_cache(maxsize=1)
def runtime() -> AgentRuntime:
    return AgentRuntime.load()
