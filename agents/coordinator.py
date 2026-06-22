"""EchoStar CXO coordinator_agent.

Receives a subscriber request and decides which specialist to invoke.
"""

import json
import re

from agents.prompts import (
    COORDINATOR_ROUTING_TEMPLATE,
    COORDINATOR_SYSTEM,
)

VALID_SPECIALISTS = {
    "specialist_billing",
    "specialist_equipment",
    "specialist_streaming",
    "specialist_provisioning",
}


def _call_llm(system: str, user: str) -> str:
    """Stub: replaced by real boto3 Bedrock Converse call in production."""
    raise NotImplementedError("Wire up boto3 bedrock-runtime client here.")


def route_request(question: str, state: str = "Idle — intake.") -> dict:
    """Return a routing decision dict with keys: action, target_specialist, brand, reasoning."""
    prompt = COORDINATOR_ROUTING_TEMPLATE.format(question=question, state=state)
    raw = _call_llm(COORDINATOR_SYSTEM, prompt)

    # Parse JSON from LLM response (model sometimes wraps in markdown fences)
    json_match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not json_match:
        raise ValueError(f"Coordinator LLM returned non-JSON: {raw!r}")
    decision = json.loads(json_match.group())

    specialist = decision.get("target_specialist", "")
    if specialist not in VALID_SPECIALISTS:
        raise ValueError(f"Unknown specialist: {specialist!r}")

    return decision
