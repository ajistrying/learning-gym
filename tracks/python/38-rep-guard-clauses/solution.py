"""Refund desk: each rule is one guard clause, read top to bottom."""
from datetime import date

REFUND_WINDOW_DAYS = 30


def refund_decision(order: dict, today: date) -> str:
    if order["status"] == "refunded":
        return "denied: already refunded"
    if order["status"] != "paid":
        return "denied: not paid"
    if order.get("chargeback"):
        return "denied: chargeback"
    if (today - order["paid_on"]).days > REFUND_WINDOW_DAYS:
        return "denied: window closed"
    if order["amount"] <= 0:
        return "denied: nothing to refund"
    if order["items_returned"] or order["customer_tier"] == "vip":
        return "approved: full"
    return "approved: partial"
