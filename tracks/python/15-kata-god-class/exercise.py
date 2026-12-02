from dataclasses import dataclass
from pathlib import Path


class SalesManager:
    """Parses, computes, renders and saves. Four reasons to change. Break it up."""

    def __init__(self, csv_text):
        self.rows = []
        for line in csv_text.strip().splitlines()[1:]:
            region, product, amount = line.split(",")
            self.rows.append({"region": region, "product": product, "amount": float(amount)})

    def total(self):
        return sum(r["amount"] for r in self.rows)

    def by_region(self):
        out = {}
        for r in self.rows:
            out[r["region"]] = out.get(r["region"], 0) + r["amount"]
        return dict(sorted(out.items()))

    def top_product(self):
        out = {}
        for r in self.rows:
            out[r["product"]] = out.get(r["product"], 0) + r["amount"]
        return sorted(out.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]

    def render(self):
        lines = [f"Total: {self.total():.2f}", "By region:"]
        for region, amount in self.by_region().items():
            lines.append(f"  {region}: {amount:.2f}")
        lines.append(f"Top product: {self.top_product()}")
        return "\n".join(lines) + "\n"

    def save(self, path):
        with open(path, "w") as f:
            f.write(self.render())
