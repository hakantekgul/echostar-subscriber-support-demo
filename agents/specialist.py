"""EchoStar CXO specialist agents (billing, streaming, equipment, provisioning)."""

import json
import re

from agents.prompts import SPECIALIST_RESOLUTION_TEMPLATE, SPECIALIST_SYSTEM


def _call_llm(system: str, user: str) -> str:
    raise NotImplementedError("Wire up boto3 bedrock-runtime client here.")


def run_specialist(specialist_name: str, question: str, brand: str) -> dict:
    prompt = SPECIALIST_RESOLUTION_TEMPLATE.format(question=question, brand=brand)
    raw = _call_llm(SPECIALIST_SYSTEM, prompt)

    json_match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not json_match:
        return {"status": "ERROR", "answer": raw}
    return json.loads(json_match.group())
