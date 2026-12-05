"""Billing rules with one class per plan. A new plan is a new class plus one registration."""
from typing import Protocol


class Plan(Protocol):
    def price(self, seats: int) -> int: ...
    def allows(self, feature: str) -> bool: ...
    def sla_hours(self) -> int | None: ...


class FreePlan:
    MAX_SEATS = 3

    def price(self, seats: int) -> int:
        if seats > self.MAX_SEATS:
            raise ValueError(f"the free plan allows at most {self.MAX_SEATS} seats")
        return 0

    def allows(self, feature: str) -> bool:
        return feature == "projects"

    def sla_hours(self) -> int | None:
        return None


class ProPlan:
    def price(self, seats: int) -> int:
        return 1200 * seats

    def allows(self, feature: str) -> bool:
        return feature in ("projects", "api")

    def sla_hours(self) -> int | None:
        return 24


class EnterprisePlan:
    def price(self, seats: int) -> int:
        return max(50000, 900 * seats)

    def allows(self, feature: str) -> bool:
        return True

    def sla_hours(self) -> int | None:
        return 1


PLANS: dict[str, Plan] = {"free": FreePlan(), "pro": ProPlan(), "enterprise": EnterprisePlan()}


def register_plan(code: str, plan: Plan) -> None:
    PLANS[code] = plan


def get_plan(code: str) -> Plan:
    try:
        return PLANS[code]
    except KeyError:
        raise ValueError(f"unknown plan: {code}") from None


def monthly_bill(plan: str, seats: int) -> int:
    return get_plan(plan).price(seats)


def can_use(plan: str, feature: str) -> bool:
    return get_plan(plan).allows(feature)


def support_sla_hours(plan: str) -> int | None:
    return get_plan(plan).sla_hours()
