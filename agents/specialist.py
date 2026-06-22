"""EchoStar CXO specialist agents (billing, streaming, equipment, provisioning)."""

import json
import re

from agents.prompts import SPECIALIST_RESOLUTION_TEMPLATE, SPECIALIST_SYSTEM

# Matches bare 9-digit strings or formatted NNN-NN-NNNN that look like SSNs.
# Bank routing numbers share the same 9-digit format and must be excluded from
# subscriber-facing text for the same reason — both patterns trigger the PII guardrail.
_NINE_DIGIT_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b|\b(?<!\d)\d{9}(?!\d)\b")


def redact_pii_patterns(text: str) -> str:
    """Replace 9-digit SSN/routing-number patterns with [REDACTED] before output."""
    return _NINE_DIGIT_RE.sub("[REDACTED]", text)


def _call_llm(system: str, user: str) -> str:
    raise NotImplementedError("Wire up boto3 bedrock-runtime client here.")


def run_specialist(specialist_name: str, question: str, brand: str) -> dict:
    prompt = SPECIALIST_RESOLUTION_TEMPLATE.format(question=question, brand=brand)
    raw = _call_llm(SPECIALIST_SYSTEM, prompt)

    json_match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not json_match:
        return {"status": "ERROR", "answer": raw}
    result = json.loads(json_match.group())
    if "answer" in result:
        result["answer"] = redact_pii_patterns(result["answer"])
    return result
