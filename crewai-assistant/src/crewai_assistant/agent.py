"""CrewAI agent whose model calls go through the AI Gateway with the NHI agent identity."""

import os

from anthropic import Anthropic, AsyncAnthropic
from crewai import Agent, Crew, LLM, Task
from protegrity_agent_sdk import nht

PROFILE = "crewai_assistant"


def make_llm() -> LLM:
    """Build the CrewAI LLM, then swap in SDK clients so the SDK adds and refreshes the identity token.

    CrewAI rejects the single http_client that the SDK returns, so it gets a sync and an async client.
    _client and _async_client are internal CrewAI attributes; pin the CrewAI version.
    """
    kwargs = nht.anthropic_client_kwargs()
    llm = LLM(
        model=f"anthropic/{os.environ.get('PTY_MODEL', 'claude-haiku-4-5')}",
        base_url=kwargs["base_url"],
        api_key=kwargs["api_key"],
        max_tokens=1024,
    )
    llm._client = Anthropic(**kwargs)
    llm._async_client = AsyncAnthropic(**nht.anthropic_client_kwargs(async_client=True))
    return llm


@nht.agent(PROFILE)
def run(question: str) -> str:
    llm = make_llm()
    analyst = Agent(
        role="Claims analyst",
        goal="Answer insurance claims questions briefly and accurately",
        backstory="You help customers understand the status of their claims.",
        llm=llm,
        allow_delegation=False,
    )
    task = Task(description=question, expected_output="A short answer", agent=analyst)
    return str(Crew(agents=[analyst], tasks=[task]).kickoff())
