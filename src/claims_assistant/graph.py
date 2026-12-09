"""Claims assistant workflow: triage -> specialist agent -> response."""

from typing import Annotated, Literal, Optional

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

from .agents import customer_agent, refund_agent
from .llm import make_llm
from .prompts import RESPONDER_PROMPT, TRIAGE_PROMPT


class Triage(BaseModel):
    intent: Literal["lookup", "refund", "other"]
    customer_id: Optional[str] = Field(None, description="Customer id such as C-1001")
    order_id: Optional[str] = Field(None, description="Order id such as O-77")
    amount: Optional[int] = Field(None, description="Refund amount in whole dollars")


class ClaimsState(TypedDict):
    messages: Annotated[list, add_messages]
    triage: Optional[dict]
    findings: Optional[str]


def triage(state: ClaimsState) -> dict:
    result = make_llm().with_structured_output(Triage).invoke(
        [SystemMessage(content=TRIAGE_PROMPT), *state["messages"]])
    return {"triage": result.model_dump()}


def route(state: ClaimsState) -> str:
    intent = (state.get("triage") or {}).get("intent")
    return {"lookup": "customer_specialist", "refund": "refund_specialist"}.get(intent, "respond")


def _run_specialist(agent, state: ClaimsState) -> dict:
    request = state["messages"][-1].content
    result = agent().invoke({"messages": [HumanMessage(content=f"{request}\n\nTriage: {state.get('triage')}")]})
    return {"findings": result["messages"][-1].content}


def customer_specialist(state: ClaimsState) -> dict:
    return _run_specialist(customer_agent, state)


def refund_specialist(state: ClaimsState) -> dict:
    return _run_specialist(refund_agent, state)


def respond(state: ClaimsState) -> dict:
    answer = make_llm().invoke([
        SystemMessage(content=RESPONDER_PROMPT),
        HumanMessage(content=f"Request: {state['messages'][-1].content}\nFindings: {state.get('findings') or 'none'}"),
    ])
    return {"messages": [AIMessage(content=answer.content)]}


builder = StateGraph(ClaimsState)
builder.add_node("triage", triage)
builder.add_node("customer_specialist", customer_specialist)
builder.add_node("refund_specialist", refund_specialist)
builder.add_node("respond", respond)
builder.add_edge(START, "triage")
builder.add_conditional_edges("triage", route, ["customer_specialist", "refund_specialist", "respond"])
builder.add_edge("customer_specialist", "respond")
builder.add_edge("refund_specialist", "respond")
builder.add_edge("respond", END)

graph = builder.compile()
