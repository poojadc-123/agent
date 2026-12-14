"""CrewAI agent whose model calls go through the AI Gateway with the NHI agent identity."""

import os

from anthropic import Anthropic, AsyncAnthropic
from crewai import Agent, Crew, LLM, Task
from protegrity_agent_sdk import nht

PROFILE = "crewai_assistant"

_kwargs = nht.anthropic_client_kwargs()

# CrewAI rejects the single http_client that the SDK returns, so the LLM gets a sync and an async SDK client.
# _client and _async_client are internal CrewAI attributes; pin the CrewAI version.
llm = LLM(
    model=f"anthropic/{os.environ.get('PTY_MODEL', 'claude-haiku-4-5')}",
    base_url=_kwargs["base_url"],
    api_key=_kwargs["api_key"],
    max_tokens=1024,
)
llm._client = Anthropic(**_kwargs)
llm._async_client = AsyncAnthropic(**nht.anthropic_client_kwargs(async_client=True))

analyst = Agent(
    role="Claims analyst",
    goal="Answer insurance claims questions briefly and accurately",
    backstory="You help customers understand the status of their claims.",
    llm=llm,
    allow_delegation=False,
)

answer = Task(
    description="{question}",
    expected_output="A short answer",
    agent=analyst,
)

crew = Crew(agents=[analyst], tasks=[answer])


@nht.agent(PROFILE)
def run(question: str) -> str:
    return str(crew.kickoff(inputs={"question": question}))
