"""Tools. Each call goes through Federated Guardrails (FG 1.1 ``/mediate/{binding_id}`` envelope)."""

import json

from langchain_core.tools import tool
from pty_agent_sdk import GatewayBlocked

from .runtime import runtime


def _mediate(receiver: str, operation: str, content: dict) -> str:
    try:
        return json.dumps(runtime().call_tool(receiver, operation, content))
    except GatewayBlocked as exc:
        return f"BLOCKED by Federated Guardrails ({exc.error}, request {exc.request_id})"


@tool
def lookup_customer(customer_id: str) -> str:
    """Look up a customer and their orders by customer id (for example C-1001)."""
    return _mediate("customer-db-lookup", "lookup_customer", {"customer_id": customer_id})


@tool
def issue_refund(customer_id: str, order_id: str, amount: int) -> str:
    """Issue a refund in whole dollars for one order of a customer."""
    return _mediate("payments-refund", "issue_refund",
                    {"customer_id": customer_id, "order_id": order_id, "amount": amount})
