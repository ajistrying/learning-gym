"""Reference review of pr.py (daily engagement rollup)."""
from review import Comment

REVIEW: list[Comment] = [
    Comment(71, "blocker",
            "Off-by-one: range((end - start).days) excludes `end`, but the docstring says inclusive. "
            "run_daily passes start=end, so the nightly job produces ZERO rows every night. "
            "Use range((end - start).days + 1) and add a test for a single-day range."),
    Comment(93, "blocker",
            "Mutable default: `seen` is created once when `def` runs and shared by every call, so "
            "active_users keeps growing across accounts and days (account B includes account A's users). "
            "Make it a local: `return len({e.user_id for e in events})`. Tests passed only because each "
            "test computed a single row."),
    Comment(54, "major",
            "`except Exception: continue` silently drops any bad row (missing column, bad timestamp, "
            "naive timestamp). Billing numbers can be short with no trace. Catch (KeyError, ValueError), "
            "count the skipped rows, log a warning with the row number, and fail if the share is high."),
    Comment(68, "major",
            "datetime.fromtimestamp() without tz converts to the SERVER's local zone, but DailyRow.day is "
            "documented as the UTC day. Events near midnight land on the wrong day whenever the host is "
            "not UTC (laptops, some CI). Use event.at.astimezone(timezone.utc).date()."),
    Comment(80, "major",
            "N+1: get_account is called once per (day, account) pair inside the loop, ~40 ms each, so a "
            "30-day backfill over 2k accounts is ~40 minutes of sequential HTTP. Fetch each account once "
            "before the loop (dict account_id -> account), ideally with a batch endpoint."),
    Comment(85, "minor",
            "account.get('plan') returns None for accounts without a plan, but DailyRow.plan is typed str "
            "and the dashboard groups by it. Decide the rule explicitly: a default like 'unknown', or "
            "account['plan'] to fail loudly."),
    Comment(102, "minor",
            "date.today() is the host's local date; the job runs at 00:30 UTC, so on a host west of UTC "
            "'yesterday' is two days ago. Use datetime.now(timezone.utc).date() - timedelta(days=1)."),
    Comment(9, "nit", "nit: `json` is imported but never used; drop it (ruff F401 would flag it)."),
]
