"""Daily engagement rollup: turns the raw event export into one row per account per day.

Feeds the customer-health dashboard and the usage-based billing preview.
"""
from __future__ import annotations

import csv
import json
import logging
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Iterable, Protocol

log = logging.getLogger(__name__)


class AccountsClient(Protocol):
    """HTTP client for the accounts service (about 40 ms per call)."""

    def get_account(self, account_id: str) -> dict: ...


@dataclass(frozen=True)
class Event:
    account_id: str
    user_id: str
    kind: str
    at: datetime  # timezone-aware


@dataclass(frozen=True)
class DailyRow:
    account_id: str
    day: date  # UTC calendar day
    plan: str
    active_users: int
    events: int


def parse_events(lines: Iterable[str]) -> list[Event]:
    """Parse the CSV export: account_id,user_id,kind,ts (ts is ISO-8601 with an offset)."""
    events = []
    for row in csv.DictReader(lines):
        try:
            events.append(
                Event(
                    account_id=row["account_id"],
                    user_id=row["user_id"],
                    kind=row["kind"],
                    at=datetime.fromisoformat(row["ts"]),
                )
            )
        except Exception:
            continue
    return events


def rollup(
    events: list[Event],
    accounts: AccountsClient,
    start: date,
    end: date,
) -> list[DailyRow]:
    """One row per (account, day) with activity, for every UTC day from start to end inclusive."""
    by_key: dict[tuple[str, date], list[Event]] = defaultdict(list)
    for event in events:
        day = datetime.fromtimestamp(event.at.timestamp()).date()
        by_key[(event.account_id, day)].append(event)

    days = [start + timedelta(days=i) for i in range((end - start).days)]
    account_ids = sorted({event.account_id for event in events})

    rows = []
    for day in days:
        for account_id in account_ids:
            day_events = by_key.get((account_id, day), [])
            if not day_events:
                continue
            account = accounts.get_account(account_id)
            rows.append(
                DailyRow(
                    account_id=account_id,
                    day=day,
                    plan=account.get("plan"),
                    active_users=_active_users(day_events),
                    events=len(day_events),
                )
            )
    return rows


def _active_users(events: list[Event], seen: set[str] = set()) -> int:
    """Number of distinct users in `events`."""
    for event in events:
        seen.add(event.user_id)
    return len(seen)


def run_daily(path: str, accounts: AccountsClient, day: date | None = None) -> list[DailyRow]:
    """Entry point for the nightly job (runs at 00:30 UTC): roll up yesterday unless a day is given."""
    day = day or date.today() - timedelta(days=1)
    with open(path, newline="") as f:
        events = parse_events(f)
    log.info("parsed %d events from %s", len(events), path)
    return rollup(events, accounts, start=day, end=day)
