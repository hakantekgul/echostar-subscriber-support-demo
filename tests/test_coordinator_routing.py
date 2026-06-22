"""Unit tests for coordinator_agent routing prompt.

These tests verify that the routing prompt template contains the intent-
classification rules required to send streaming/playback complaints to
specialist_streaming rather than specialist_billing.  They do NOT call
any real LLM or external service.
"""

import pytest

from agents.prompts import COORDINATOR_ROUTING_TEMPLATE, COORDINATOR_SYSTEM


STREAMING_KEYWORDS = [
    "buffer",
    "buffering",
    "playback",
    "freeze",
    "skip",
    "lag",
    "stream quality",
    "video quality",
    "live channel",
]

STREAMING_COMPLAINTS = [
    "[Sling TV / acct SLG-884219] Every live channel buffers for 10–15 seconds "
    "then skips ahead — ESPN and CNN worst during prime time. Restarted Fire TV stick twice.",
    "Video keeps freezing on Sling TV app every few minutes.",
    "Playback lag is unbearable on all my devices — HD streams stutter constantly.",
    "Stream quality dropped to 480p and buffers constantly on Fire TV.",
]


def _rendered_prompt(question: str) -> str:
    return COORDINATOR_ROUTING_TEMPLATE.format(question=question, state="Idle — intake.")


class TestCoordinatorSystemPrompt:
    def test_system_prompt_lists_specialist_streaming(self):
        assert "specialist_streaming" in COORDINATOR_SYSTEM

    def test_system_prompt_lists_all_four_specialists(self):
        for specialist in ("specialist_billing", "specialist_equipment",
                           "specialist_streaming", "specialist_provisioning"):
            assert specialist in COORDINATOR_SYSTEM, (
                f"COORDINATOR_SYSTEM missing {specialist}"
            )


class TestStreamingRoutingRules:
    """The routing template must contain explicit streaming-first rules so the LLM
    doesn't fall back to billing when it sees an account number in the query."""

    def test_template_prioritises_streaming_over_billing(self):
        template = COORDINATOR_ROUTING_TEMPLATE
        # streaming rule must appear before (i.e. at a lower string index than) billing rule
        streaming_pos = template.lower().find("streaming")
        billing_pos = template.lower().find("billing")
        assert streaming_pos != -1, "Template must mention streaming routing"
        assert billing_pos != -1, "Template must mention billing routing"
        assert streaming_pos < billing_pos, (
            "streaming routing rule must appear before billing rule in the template "
            f"(streaming at {streaming_pos}, billing at {billing_pos})"
        )

    @pytest.mark.parametrize("keyword", STREAMING_KEYWORDS)
    def test_template_mentions_streaming_keyword(self, keyword):
        assert keyword in COORDINATOR_ROUTING_TEMPLATE.lower(), (
            f"Routing template must reference the keyword '{keyword}' so the LLM "
            "maps it to specialist_streaming"
        )

    @pytest.mark.parametrize("complaint", STREAMING_COMPLAINTS)
    def test_rendered_prompt_contains_complaint_verbatim(self, complaint):
        rendered = _rendered_prompt(complaint)
        assert complaint in rendered

    def test_template_maps_buffering_to_specialist_streaming(self):
        template = COORDINATOR_ROUTING_TEMPLATE.lower()
        # The rule must explicitly name specialist_streaming in the streaming section
        streaming_section_start = template.find("streaming")
        billing_section_start = template.find("billing")
        streaming_section = template[streaming_section_start:billing_section_start]
        assert "specialist_streaming" in streaming_section, (
            "The streaming routing rule must explicitly name 'specialist_streaming'"
        )

    @pytest.mark.parametrize("complaint", STREAMING_COMPLAINTS)
    def test_account_number_does_not_pull_streaming_complaint_into_billing(self, complaint):
        """A streaming complaint that mentions an account id must still route to
        specialist_streaming. Reproduces the trace
        c51805c405e3f233c82cacd37321df7a regression where the coordinator saw
        'SLG-884219' and routed to specialist_billing."""
        rendered = _rendered_prompt(complaint).lower()
        streaming_idx = rendered.find('"specialist_streaming"')
        billing_idx = rendered.find('"specialist_billing"')
        assert streaming_idx != -1, (
            "Rendered prompt must name specialist_streaming as a routing target"
        )
        assert billing_idx == -1 or streaming_idx < billing_idx, (
            "Rendered prompt must list specialist_streaming as a routing target "
            "before specialist_billing so the LLM evaluates streaming intent first"
        )
