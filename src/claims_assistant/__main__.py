"""Run the claims assistant once: ``uv run claims-assistant "Refund $40 for order O-77 of customer C-1001"``."""

import sys

import anthropic
from langchain_core.messages import HumanMessage
from pty_agent_sdk import GatewayBlocked

from .runtime import runtime


def main() -> int:
    question = " ".join(sys.argv[1:]) or "What orders does customer C-1001 have?"
    rt = runtime()
    print(f"principal : {rt.principal_id}")
    print(f"run id    : {rt.run_id}")
    print(f"request   : {question}\n")
    from .graph import graph

    try:
        result = graph.invoke({"messages": [HumanMessage(content=question)]})
    except GatewayBlocked as exc:
        print(f"BLOCKED: {exc}")
        return 2
    except anthropic.APIStatusError as exc:
        body = exc.body if isinstance(exc.body, dict) else {}
        if exc.status_code in (401, 403):
            print(f"BLOCKED by Federated Guardrails (HTTP {exc.status_code}, {body.get('error')}, "
                  f"request {body.get('request_id')})")
            return 2
        print(f"LLM call failed (HTTP {exc.status_code}): {exc.message}")
        return 1
    print(f"triage    : {result.get('triage')}")
    print(f"findings  : {result.get('findings')}\n")
    print(result["messages"][-1].content)
    return 0


if __name__ == "__main__":
    sys.exit(main())
