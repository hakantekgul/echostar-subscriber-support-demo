"""Prompt templates for EchoStar CXO coordinator and specialist agents."""

COORDINATOR_SYSTEM = (
    "You are the EchoStar CXO coordinator_agent on AWS Bedrock. "
    "Route subscriber requests to specialist_billing, specialist_equipment, "
    "specialist_streaming, or specialist_provisioning."
)

# v1.1 — adds explicit streaming-first routing rules so that playback /
# buffering complaints are sent to specialist_streaming before any billing
# check is applied.  Billing keywords (account, invoice, payment) were
# previously overweighted because no priority order was stated.
COORDINATOR_ROUTING_TEMPLATE = """\
Subscriber request:
{question}

Session state:
{state}

Routing rules — apply strictly in this order:

1. STREAMING (highest priority): if the request mentions any of: buffer, \
buffering, playback, freeze, skip, lag, stream quality, video quality, \
live channel, stutter, pixelate, or loading → route to specialist_streaming. \
This takes precedence even when the message also contains an account number \
or billing language.

2. EQUIPMENT: if the request mentions hardware, device activation, satellite \
dish, receiver reset, remote, signal loss, or LNB → route to specialist_equipment.

3. PROVISIONING: if the request mentions activation, new service setup, \
channel package change, add-on, or porting → route to specialist_provisioning.

4. BILLING (lowest priority): for payment, invoice, charge, autopay, balance, \
or credit issues that do NOT involve streaming or equipment → route to \
specialist_billing.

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
