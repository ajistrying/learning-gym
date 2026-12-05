"""Refund desk for an online shop. Support agents call `refund_decision` before issuing money back.

It works, but every rule is buried one level deeper than the last: to find out when a refund is
denied you have to trace six levels of if/else.

TODO (see lesson.md): flatten `refund_decision` with guard clauses (no `if` inside another `if`,
`elif` or `else`), then add the chargeback rule.
"""
from datetime import date

REFUND_WINDOW_DAYS = 30


def refund_decision(order: dict, today: date) -> str:
    if order["status"] == "paid":
        if (today - order["paid_on"]).days <= REFUND_WINDOW_DAYS:
            if order["amount"] > 0:
                if order["items_returned"]:
                    return "approved: full"
                else:
                    if order["customer_tier"] == "vip":
                        return "approved: full"
                    else:
                        return "approved: partial"
            else:
                return "denied: nothing to refund"
        else:
            return "denied: window closed"
    else:
        if order["status"] == "refunded":
            return "denied: already refunded"
        else:
            return "denied: not paid"
