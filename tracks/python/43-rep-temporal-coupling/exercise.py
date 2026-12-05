"""Weekly payroll for hourly staff. Pay is in cents; hours over 40 are paid at 1.5x (floored).

`PayrollRun` only works if you call load_timesheets, set_rates and tally, in that order, before
payslips. Forget tally and you get `{}`: nobody gets paid, and nothing raises. The order lives
only in `run_payroll` and in people's heads.

TODO (see lesson.md): make the wrong order impossible: the constructor takes everything it needs and
`payslips()` is the only public method. Then validate the rates up front.
"""

REGULAR_HOURS = 40


class PayrollRun:
    def __init__(self):
        self.entries = []
        self.rates = {}
        self.hours = {}

    def load_timesheets(self, entries: list[tuple[str, int]]) -> None:
        self.entries = entries

    def set_rates(self, rates: dict[str, int]) -> None:
        self.rates = rates

    def tally(self) -> None:
        self.hours = {}
        for employee, hours in self.entries:
            self.hours[employee] = self.hours.get(employee, 0) + hours

    def payslips(self) -> dict[str, int]:
        slips = {}
        for employee, hours in self.hours.items():
            rate = self.rates[employee]
            regular = min(hours, REGULAR_HOURS)
            overtime = max(hours - REGULAR_HOURS, 0)
            slips[employee] = regular * rate + overtime * rate * 3 // 2
        return slips


def run_payroll(entries: list[tuple[str, int]], rates: dict[str, int]) -> dict[str, int]:
    run = PayrollRun()
    run.load_timesheets(entries)
    run.set_rates(rates)
    run.tally()
    return run.payslips()
