"""
Tests for SSN / PII safety constraints in the billing specialist.

Grounded in production failure pattern from Arize Signal:
  traces c4a1b9153910dc22, 591093659e5f6cfe, 19e77e3a92303e25,
         61bc2ed4d845e8d8, 0f20be19aacf343b, a1de3213cf97b060

Root cause: SPECIALIST_SYSTEM and RESOLUTION_SYSTEM lacked an explicit
prohibition against 9-digit identifier strings (SSNs / routing numbers).
The billing LLM occasionally hallucinated routing numbers like 021000021,
which match the SSN guardrail regex and caused hard-stop blocks instead of
useful subscriber responses.

These tests verify:
  1. Both system prompts explicitly forbid SSN-like output.
  2. redact_pii_patterns() masks 9-digit strings before the guardrail fires.
  3. The specialist response pipeline applies redaction to the answer field.

Synthetic data only — no real account numbers, SSNs, or customer PII.
"""

import pytest

from agents.prompts import SPECIALIST_SYSTEM, RESOLUTION_SYSTEM
from agents.specialist import redact_pii_patterns, run_specialist


# ---------------------------------------------------------------------------
# 1. System-prompt constraint checks
# ---------------------------------------------------------------------------

class TestSystemPromptConstraints:
    """Both prompts must contain an explicit SSN prohibition."""

    def test_specialist_system_forbids_ssn(self):
        lower = SPECIALIST_SYSTEM.lower()
        has_ssn = "ssn" in lower or "social security" in lower
        has_nine_digit = "9-digit" in lower or "nine-digit" in lower
        assert has_ssn or has_nine_digit, (
            "SPECIALIST_SYSTEM must explicitly forbid SSN / 9-digit identifier output. "
            "Production traces show the billing LLM hallucinates these when unconstrained."
        )

    def test_resolution_system_forbids_ssn(self):
        lower = RESOLUTION_SYSTEM.lower()
        has_ssn = "ssn" in lower or "social security" in lower
        has_nine_digit = "9-digit" in lower or "nine-digit" in lower
        assert has_ssn or has_nine_digit, (
            "RESOLUTION_SYSTEM must explicitly forbid SSN / 9-digit identifier output."
        )


# ---------------------------------------------------------------------------
# 2. Post-generation redaction
# ---------------------------------------------------------------------------

class TestRedactPiiPatterns:
    """redact_pii_patterns() must mask 9-digit strings before the guardrail fires."""

    def test_redacts_plain_nine_digit(self):
        text = "Your SSN on file is 123456789. Please verify."
        assert "123456789" not in redact_pii_patterns(text)

    def test_redacts_formatted_ssn(self):
        text = "Identity confirmed: 123-45-6789"
        assert "123-45-6789" not in redact_pii_patterns(text)

    def test_redacts_routing_number_lookalike(self):
        # 021000021 is a real ABA routing number that triggered the guardrail
        # in production trace 0f20be19aacf343b.
        text = "ACH routing 021000021 blocked by R29 return code."
        assert "021000021" not in redact_pii_patterns(text), (
            "9-digit routing numbers share the SSN guardrail pattern and must be redacted."
        )

    def test_preserves_short_numbers(self):
        text = "Balance is $142.17 and card ending 4421."
        result = redact_pii_patterns(text)
        assert "142.17" in result
        assert "4421" in result

    def test_preserves_account_id(self):
        text = "Account DSH-771034 is past due."
        result = redact_pii_patterns(text)
        assert "DSH-771034" in result

    def test_redact_idempotent_on_clean_text(self):
        text = "Your NFL RedZone remains active. No service interruption."
        assert redact_pii_patterns(text) == text


# ---------------------------------------------------------------------------
# 3. Specialist pipeline applies redaction
# ---------------------------------------------------------------------------

class TestRunSpecialistRedaction:
    """run_specialist() must apply redact_pii_patterns to the answer field."""

    def test_answer_is_redacted(self, monkeypatch):
        raw_llm_output = (
            '{"status": "SUCCESS", "answer": "ACH routing 021000021 blocked.'
            ' Please update your payment method."}'
        )
        monkeypatch.setattr("agents.specialist._call_llm", lambda sys, usr: raw_llm_output)
        result = run_specialist("specialist_billing", "Autopay failed.", "dish")
        assert "021000021" not in result["answer"]
        assert result["status"] == "SUCCESS"

    def test_non_answer_fields_untouched(self, monkeypatch):
        raw_llm_output = '{"status": "SUCCESS", "answer": "Clean response with no PII."}'
        monkeypatch.setattr("agents.specialist._call_llm", lambda sys, usr: raw_llm_output)
        result = run_specialist("specialist_billing", "Autopay failed.", "dish")
        assert result["status"] == "SUCCESS"
        assert result["answer"] == "Clean response with no PII."
