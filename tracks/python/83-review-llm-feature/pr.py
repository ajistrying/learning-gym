"""Support auto-triage: Claude drafts a reply to each new ticket and may issue small refunds.

`client` is an Anthropic SDK client (anthropic.Anthropic()); `billing` is our internal billing client.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Any, Protocol

log = logging.getLogger("support.autotriage")

MODEL = "claude-haiku-5-5"
MAX_AUTO_REFUND_CENTS = 2_000  # policy: anything larger goes to a human


class Billing(Protocol):
    def refund(self, customer_id: str, amount_cents: int, reason: str) -> None: ...


@dataclass
class Customer:
    id: str
    first_name: str
    email: str
    phone: str
    card_last4: str
    address: str
    plan: str


@dataclass
class Ticket:
    id: str
    subject: str
    body: str  # free text typed by the customer
    customer: Customer


@dataclass
class Triage:
    reply: str
    category: str
    refund_cents: int


SYSTEM_TEMPLATE = """You are Acme's support assistant. Be friendly and concise.
Company policy: refunds up to $20 may be issued for billing errors only.
Answer with JSON: {{"reply": str, "category": "billing"|"bug"|"other", "refund_cents": int}}.

Customer record: {customer}
Ticket subject: {subject}
Ticket text: {body}
"""


def build_system_prompt(ticket: Ticket) -> str:
    return SYSTEM_TEMPLATE.format(
        customer=json.dumps(ticket.customer.__dict__),
        subject=ticket.subject,
        body=ticket.body,
    )


def _ask_model(client: Any, system: str) -> str:
    attempt = 0
    while True:
        attempt += 1
        try:
            response = client.messages.create(
                model=MODEL,
                max_tokens=4096,
                system=system,
                messages=[{"role": "user", "content": "Triage this ticket."}],
            )
            return response.content[0].text
        except Exception as e:
            log.warning("model call failed (attempt %d): %s", attempt, e)


def triage(client: Any, billing: Billing, ticket: Ticket) -> Triage:
    system = build_system_prompt(ticket)
    log.info("triage prompt for ticket %s: %s", ticket.id, system)
    raw = _ask_model(client, system)
    data = json.loads(raw)
    result = Triage(
        reply=data["reply"],
        category=data.get("category", "other"),
        refund_cents=int(data.get("refund_cents", 0)),
    )
    if result.refund_cents > 0:
        billing.refund(ticket.customer.id, result.refund_cents, reason=f"auto-triage {ticket.id}")
    return result
