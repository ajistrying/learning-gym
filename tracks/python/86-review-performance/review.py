"""Support module for code-review exercises. Read-only: import it, don't edit it.

Severity scale (lowest to highest):
  nit      style or taste; fine to ignore. Prefix the note with "nit:" in real reviews.
  minor    a real but small problem: a confusing name, a missing log, a small inefficiency.
           Worth fixing, does not block the merge.
  major    a bug, a performance or maintainability problem that will hurt soon, or a missing test
           for risky logic. Should be fixed before merge unless there is an agreed follow-up.
  blocker  must not ship: wrong results on the main path, data loss, a security hole, a broken
           public contract, runaway cost. The PR cannot merge until it is fixed.
"""
from dataclasses import dataclass
from typing import Literal

Severity = Literal["blocker", "major", "minor", "nit"]
SEVERITIES: tuple[Severity, ...] = ("nit", "minor", "major", "blocker")  # ascending


@dataclass(frozen=True)
class Comment:
    line: int          # 1-based line number in pr.py (any line inside the problem code counts)
    severity: Severity
    note: str          # what is wrong, why it matters, and the fix you suggest
