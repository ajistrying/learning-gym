"""Weekly payroll. A PayrollRun is complete the moment it exists, so there is no order to get wrong."""
from collections import Counter

REGULAR_HOURS = 40


class PayrollRun:
    def __init__(self, entries: list[tuple[str, int]], rates: dict[str, int]):
        self._hours = Counter()
        for employee, hours in entries:
            self._hours[employee] += hours
        missing = sorted(set(self._hours) - set(rates))
        if missing:
            raise ValueError(f"no hourly rate for: {', '.join(missing)}")
        self._rates = dict(rates)

    def payslips(self) -> dict[str, int]:
        return {employee: self._pay(hours, self._rates[employee]) for employee, hours in self._hours.items()}

    @staticmethod
    def _pay(hours: int, rate: int) -> int:
        regular = min(hours, REGULAR_HOURS)
        overtime = max(hours - REGULAR_HOURS, 0)
        return regular * rate + overtime * rate * 3 // 2


def run_payroll(entries: list[tuple[str, int]], rates: dict[str, int]) -> dict[str, int]:
    return PayrollRun(entries, rates).payslips()
