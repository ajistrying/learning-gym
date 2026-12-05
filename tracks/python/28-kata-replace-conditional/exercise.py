"""Legacy billing rules for a SaaS product. Every function switches on the plan code.

Adding a "team" plan means editing all three functions (and the ones you haven't found yet).
Replace the switches with polymorphism: see lesson.md.
"""


def monthly_bill(plan, seats):
    """Price in cents for one month."""
    if plan == "free":
        if seats > 3:
            raise ValueError("the free plan allows at most 3 seats")
        return 0
    elif plan == "pro":
        return 1200 * seats
    elif plan == "enterprise":
        return max(50000, 900 * seats)
    else:
        raise ValueError(f"unknown plan: {plan}")


def can_use(plan, feature):
    if plan == "free":
        return feature == "projects"
    elif plan == "pro":
        return feature in ("projects", "api")
    elif plan == "enterprise":
        return True
    else:
        raise ValueError(f"unknown plan: {plan}")


def support_sla_hours(plan):
    """Guaranteed first-response time, or None for community support only."""
    if plan == "free":
        return None
    elif plan == "pro":
        return 24
    elif plan == "enterprise":
        return 1
    else:
        raise ValueError(f"unknown plan: {plan}")


# TODO: Plan protocol, FreePlan / ProPlan / EnterprisePlan, a registry (PLANS, get_plan,
# register_plan), and turn the three functions above into one-line delegations.
