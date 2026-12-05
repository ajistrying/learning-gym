"""CRM nightly export: one CSV row per customer, lead or partner contact.

Three people wrote these three functions by copy-paste. Marketing now wants plus-addressing removed
from every exported email ("ada+news@x.com" -> "ada@x.com"). Today that's three edits, and the
fourth export someone adds next month will miss it.

TODO (see lesson.md): extract clean_name and clean_email, make the three row functions use them,
then implement the plus-address rule once.
"""


def customer_row(customer: dict) -> str:
    name = " ".join(customer["name"].split())
    name = name.title()
    email = customer["email"].strip().lower()
    if email.count("@") != 1:
        raise ValueError(f"invalid email: {customer['email']!r}")
    return f"customer,{customer['id']},{name},{email},{customer['plan']}"


def lead_row(lead: dict) -> str:
    name = " ".join(lead["name"].split())
    name = name.title()
    email = lead["email"].strip().lower()
    if email.count("@") != 1:
        raise ValueError(f"invalid email: {lead['email']!r}")
    source = lead.get("source") or "unknown"
    return f"lead,{lead['id']},{name},{email},{source}"


def partner_row(partner: dict) -> str:
    name = " ".join(partner["contact_name"].split())
    name = name.title()
    email = partner["contact_email"].strip().lower()
    if email.count("@") != 1:
        raise ValueError(f"invalid email: {partner['contact_email']!r}")
    return f"partner,{partner['id']},{name},{email},{partner['company']}"
