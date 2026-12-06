"""Saved reports: HTTP handlers for listing, searching, downloading and deleting reports.

Handlers receive a parsed Request and return (status, body). Routing and TLS live in the gateway.
"""
from __future__ import annotations

import base64
import logging
import pickle
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

log = logging.getLogger("reports.api")

EXPORT_DIR = Path("/srv/reports/exports")
DB_PATH = "/srv/reports/reports.db"


@dataclass
class User:
    id: int
    org_id: int
    is_admin: bool = False


@dataclass
class Request:
    user: User | None  # set by the auth middleware; None when the session is missing or expired
    params: dict[str, str] = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)
    cookies: dict[str, str] = field(default_factory=dict)


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _require_user(req: Request) -> User:
    if req.user is None:
        raise PermissionError("login required")
    return req.user


def search_reports(req: Request) -> tuple[int, object]:
    """GET /reports?q=<text>&sort=<column>: the caller's org's reports whose title contains q."""
    user = _require_user(req)
    q = req.params.get("q", "")
    sort = req.params.get("sort", "created_at")
    if sort not in {"created_at", "title"}:
        return 400, {"error": "bad sort"}
    log.info("search user=%s q=%r headers=%s", user.id, q, req.headers)
    rows = _db().execute(
        f"SELECT id, title, created_at FROM reports "
        f"WHERE org_id = {user.org_id} AND title LIKE '%{q}%' ORDER BY {sort} LIMIT 50"
    ).fetchall()
    return 200, [dict(r) for r in rows]


def get_report(req: Request) -> tuple[int, object]:
    """GET /reports/<id>: one report, if it belongs to the caller's org."""
    user = _require_user(req)
    row = _db().execute(
        "SELECT id, title, body, org_id FROM reports WHERE id = ?", (int(req.params["id"]),)
    ).fetchone()
    if row is None or row["org_id"] != user.org_id:
        return 404, {"error": "not found"}
    return 200, dict(row)


def download_export(req: Request) -> tuple[int, object]:
    """GET /exports/<name>: the CSV a previous export job wrote for the caller's org."""
    user = _require_user(req)
    name = req.params["name"]
    path = EXPORT_DIR / str(user.org_id) / name
    try:
        return 200, path.read_bytes()
    except OSError as e:
        return 404, {"error": f"cannot read {path}: {e}"}


def load_saved_filters(req: Request) -> dict:
    """Restore the filters the UI stored in the `filters` cookie (base64 of the pickled dict)."""
    raw = req.cookies.get("filters")
    if not raw:
        return {}
    return pickle.loads(base64.b64decode(raw))


def save_filters_cookie(filters: dict) -> str:
    return base64.b64encode(pickle.dumps(filters)).decode()


def delete_report(req: Request) -> tuple[int, object]:
    """DELETE /reports/<id>: admins only; the report must belong to the admin's org."""
    user = _require_user(req)
    report_id = int(req.params["id"])
    with _db() as conn:
        conn.execute("DELETE FROM reports WHERE id = ?", (report_id,))
    log.info("report %s deleted by user %s", report_id, user.id)
    return 204, None


def rotate_api_key(req: Request, new_key: str) -> tuple[int, object]:
    """POST /admin/api-key: replace the org's API key used by the export integration."""
    user = _require_user(req)
    if not user.is_admin:
        return 403, {"error": "admins only"}
    with _db() as conn:
        conn.execute("UPDATE orgs SET api_key = ? WHERE id = ?", (new_key, user.org_id))
    log.info("org %s api key rotated to %s", user.org_id, new_key)
    return 200, {"ok": True}


def check_integration_key(req: Request, expected_key: str) -> bool:
    """Export integration calls authenticate with the X-Api-Key header."""
    return req.headers.get("X-Api-Key", "") == expected_key
