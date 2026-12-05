"""Web UI backend: a thin HTTP/WebSocket layer over gym.py. Run with `gym ui`."""

import datetime as dt
import tomllib

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import gym

app = FastAPI(title="gym")


def _ex(ex_id: str) -> dict:
    try:
        return gym.find(ex_id)
    except Exception:
        raise HTTPException(404, f"no exercise {ex_id}")


def _status(ex_id: str, prog: dict, today: str) -> dict:
    step, due, attempts, solved = prog.get(ex_id, (0, None, 0, None))
    return {"solved": bool(solved), "attempts": attempts, "due": due, "review_due": bool(due and due <= today)}


@app.get("/api/tracks")
def tracks():
    prog, today = gym.progress(), dt.date.today().isoformat()
    out = []
    for t in gym.TRACK_ORDER:
        exs = gym.exercises(t)
        cfg_path = gym.TRACKS / t / "track.toml"
        cfg = tomllib.loads(cfg_path.read_text()) if cfg_path.exists() else {}
        by_num = {e["src"].name.split("-")[0]: e for e in exs}
        modules, used = [], set()
        for m in cfg.get("module", []):
            members = [by_num[n] for n in m["exercises"] if n in by_num]
            used |= {e["id"] for e in members}
            modules.append({"title": m["title"], "project": m.get("project", False), "exercises": members})
        if rest := [e for e in exs if e["id"] not in used]:  # anything not grouped still shows up
            modules.append({"title": "More", "project": False, "exercises": rest})
        out.append({
            "id": t, "title": cfg.get("title", t), "blurb": cfg.get("blurb", ""),
            "modules": [{**m, "exercises": [{"id": e["id"], "title": e["meta"]["title"], "kind": e["kind"],
                                             **_status(e["id"], prog, today)} for e in m["exercises"]]}
                        for m in modules],
        })
    return {"tracks": out, "current": gym.get_state("current")}


@app.get("/api/next")
def next_exercise(track: str | None = None):
    prog, today = gym.progress(), dt.date.today().isoformat()
    exs = gym.exercises(track)
    due = sorted((e for e in exs if _status(e["id"], prog, today)["review_due"]), key=lambda e: prog[e["id"]][1])
    pick = due[0] if due else next((e for e in exs if not _status(e["id"], prog, today)["solved"]), None)
    return {"id": pick and pick["id"], "review": bool(due)}


@app.get("/api/exercise/{ex_id:path}/solution")
def solution(ex_id: str):
    """The reference answer, unlocked only once you've solved it and while no review is due (reviews are from memory)."""
    ex = _ex(ex_id)
    s = _status(ex["id"], gym.progress(), dt.date.today().isoformat())
    if not s["solved"] or s["review_due"]:
        raise HTTPException(403, "Solve it first (or finish the due review) to unlock the reference solution.")
    name = "solution.ts" if ex["kind"] == "ts" else "solution.py"
    return {"name": name, "content": (ex["src"] / name).read_text()}


@app.get("/api/exercise/{ex_id:path}")
async def exercise(ex_id: str):
    ex = _ex(ex_id)
    ws = await run_in_threadpool(gym.prepare, ex, False)
    gym.set_state("current", ex["id"])
    editable = gym.EDITABLE[ex["kind"]]
    is_test = lambda p: p.name.startswith("test_") or p.name.endswith(".test.ts")  # noqa: E731
    names = sorted((p for p in ws.glob("*.[pt][ys]")), key=lambda p: (p.name != editable, is_test(p), p.name))
    files = [{"name": p.name, "content": p.read_text(), "editable": p.name == editable} for p in names]
    meta = ex["meta"]
    return {"id": ex["id"], "track": ex["track"], "kind": ex["kind"], "title": meta["title"],
            "concepts": meta.get("concepts", []), "lesson": (ex["src"] / "lesson.md").read_text(),
            "predict": meta.get("predict"), "followup": meta.get("followup"), "files": files,
            "hints": meta.get("hints", []), "resources": meta.get("resources", []),
            **_status(ex["id"], gym.progress(), dt.date.today().isoformat())}


class FileBody(BaseModel):
    content: str


@app.put("/api/exercise/{ex_id:path}/file")
def save(ex_id: str, body: FileBody):
    ex = _ex(ex_id)
    (gym.ws(ex) / gym.EDITABLE[ex["kind"]]).write_text(body.content)
    return {"ok": True}


@app.post("/api/exercise/{ex_id:path}/check")
async def check(ex_id: str):
    ex = _ex(ex_id)
    ok, output = await run_in_threadpool(gym.grade, ex, gym.ws(ex))
    days = gym.record(ex["id"], ok)
    return {"ok": ok, "output": output, "next_review_days": days}


@app.post("/api/exercise/{ex_id:path}/reset")
async def reset(ex_id: str):
    await run_in_threadpool(gym.prepare, _ex(ex_id), True)
    return {"ok": True}


@app.post("/api/exercise/{ex_id:path}/tutor/{mode}")
async def tutor(ex_id: str, mode: str):
    if mode not in ("hint", "review"):
        raise HTTPException(400, "mode must be hint or review")
    from tutor import ask
    ex = _ex(ex_id)
    ok, output = await run_in_threadpool(gym.grade, ex, gym.ws(ex))
    if mode == "review" and not ok:
        return {"text": "Make it pass first, then ask for a review."}
    return {"text": await run_in_threadpool(ask, mode, ex, gym.ws(ex), output)}


dist = gym.ROOT / "web" / "dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")
