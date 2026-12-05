"""CRM nightly export: the contact-cleaning rules live in exactly one place."""


def clean_name(raw: str) -> str:
    return " ".join(raw.split()).title()


def clean_email(raw: str) -> str:
    email = raw.strip().lower()
    if email.count("@") != 1:
        raise ValueError(f"invalid email: {raw!r}")
    local, domain = email.split("@")
    return f"{local.split('+')[0]}@{domain}"


def customer_row(customer: dict) -> str:
    return f"customer,{customer['id']},{clean_name(customer['name'])},{clean_email(customer['email'])},{customer['plan']}"


def lead_row(lead: dict) -> str:
    source = lead.get("source") or "unknown"
    return f"lead,{lead['id']},{clean_name(lead['name'])},{clean_email(lead['email'])},{source}"


def partner_row(partner: dict) -> str:
    name, email = clean_name(partner["contact_name"]), clean_email(partner["contact_email"])
    return f"partner,{partner['id']},{name},{email},{partner['company']}"
