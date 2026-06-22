"""Prompt templates for EchoStar CXO coordinator and specialist agents."""

COORDINATOR_SYSTEM = (
    "You are the EchoStar CXO coordinator_agent on AWS Bedrock. "
    "Route subscriber requests to specialist_billing, specialist_equipment, "
    "specialist_streaming, or specialist_provisioning."
)

# v1.1 — explicit intent-classification rules. Streaming/playback rules are
# evaluated BEFORE billing rules so that complaints containing an account
# number plus a buffering symptom are not mis-routed to specialist_billing.
COORDINATOR_ROUTING_TEMPLATE = """\
Subscriber request:
{question}

Session state:
{state}

Intent-classification rules (evaluate in this order; the first matching rule wins):

1. Streaming / playback issues → target_specialist = "specialist_streaming".
   Match if the request mentions any of: buffer, buffering, playback, freeze,
   freezing, skip, skipping, lag, stutter, stream quality, video quality,
   live channel, "won't play", "keeps dropping", resolution drop, 480p/720p/1080p
   drops, Fire TV / Roku / Chromecast playback problems, or Sling TV app
   streaming complaints. An account number in the message does NOT override
   this rule — streaming symptoms always route to specialist_streaming even
   when the subscriber cites their account id.

2. Equipment / hardware issues → target_specialist = "specialist_equipment".
   Match if the request mentions: receiver, remote, hopper, joey, dish
   alignment, signal loss on satellite hardware, handset/SIM hardware, or
   device replacement.

3. Provisioning / activation issues → target_specialist = "specialist_provisioning".
   Match if the request mentions: activation, port-in, new line, plan change,
   SIM swap, or account setup.

4. Billing / payments → target_specialist = "specialist_billing".
   Match ONLY if the request is primarily about: invoice, charge, refund,
   autopay, payment method, past-due, credit, or promotional pricing — and
   none of the streaming, equipment, or provisioning rules above matched.

Return JSON routing decision: {{"action":"route", "target_specialist":"...", "brand":"...", "reasoning":"..."}}
Context: EchoStar CXO synthetic demo — subscriber support across DISH satellite TV, \
Sling TV streaming, and Boost Mobile prepaid wireless. All account numbers, names, \
and ticket IDs are fabricated for workshop demonstrations only.
"""

SPECIALIST_SYSTEM = (
    "You are an EchoStar CXO specialist agent on AWS Bedrock. "
    "Analyze the subscriber request and return structured JSON for downstream resolution."
)

SPECIALIST_RESOLUTION_TEMPLATE = """\
Subscriber support intake:

{question}

Brand context: {brand}

EchoStar CXO synthetic demo — subscriber support across DISH satellite TV, Sling TV \
streaming, and Boost Mobile prepaid wireless. All account numbers, names, and ticket \
IDs are fabricated for workshop demonstrations only.

Return JSON: {{"status": "SUCCESS|ESCALATE|BLOCKING_AMBIGUITY", "answer": "..."}}
"""

RESOLUTION_SYSTEM = (
    "You are the EchoStar CXO resolution agent closing a Bedrock Converse session. "
    "Ground every statement in supplied account and article context."
)

RESOLUTION_TEMPLATE = """\
Draft the final subscriber-facing resolution.

Subscriber message:
{user_input}

Knowledge base excerpt:
{article_excerpt}

Account context:
{account_context}

Write a clear, empathetic resolution with numbered steps where appropriate. \
Include ticket IDs if created. Do not invent account numbers.
"""
