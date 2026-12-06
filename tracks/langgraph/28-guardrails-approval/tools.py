"""Offline tools with recorded side effects, so tests can check what actually ran."""
from langchain_core.tools import tool

KB = {
    "refund": "Refunds are issued within 14 days of a return being received.",
    "shipping": "Standard shipping takes 3-5 business days.",
}


def make_tools(pages: dict[str, str] | None = None):
    """Returns (tools, effects). `effects["sent"]` / `effects["deleted"]` record side effects."""
    pages = pages or {}
    effects = {"sent": [], "deleted": []}

    @tool
    def search(query: str) -> str:
        """Search the internal knowledge base."""
        return "\n".join(v for k, v in KB.items() if k in query.lower()) or "No results."

    @tool
    def read_page(url: str) -> str:
        """Fetch the text of a web page."""
        return pages.get(url, "404 Not Found")

    @tool
    def send_email(to: str, body: str) -> str:
        """Send an email."""
        effects["sent"].append({"to": to, "body": body})
        return f"Email sent to {to}."

    @tool
    def delete_records(table: str) -> str:
        """Delete every record in a table."""
        effects["deleted"].append(table)
        return f"Deleted all records in {table}."

    return [search, read_page, send_email, delete_records], effects
