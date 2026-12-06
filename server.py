"""Web UI backend: a thin HTTP/WebSocket layer over gym.py. Run with `gym ui`."""

import datetime as dt
import os

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import gym

app = FastAPI(title="gym")


def _ex(ex_id: str, course_ok: bool = False) -> dict:
    try:
        ex = gym.find(ex_id)
    except Exception:
        raise HTTPException(404, f"no exercise {ex_id}")
    if ex["kind"] == "course" and not course_ok:  # course items have no workspace, tests or tutor
        raise HTTPException(400, f"{ex_id} is a course session")
    return ex


def _status(ex_id: str, prog: dict, today: str) -> dict:
    step, due, attempts, solved = prog.get(ex_id, (0, None, 0, None))
    return {"solved": bool(solved), "attempts": attempts, "due": due, "review_due": bool(due and due <= today)}


@app.get("/api/tracks")
def tracks():
    prog, today = gym.progress(), dt.date.today().isoformat()
    out = []
    for t in gym.TRACK_ORDER:
        exs = gym.exercises(t)
        cfg = gym.track_config(t)
        by_num = {e["src"].name.split("-")[0]: e for e in exs}
        modules, used = [], set()
        if cfg.get("kind") == "course":  # modules come from the course packages, in order
            for e in exs:  # grouped by course, then unit
                if not modules or (modules[-1]["group"], modules[-1]["title"]) != (e["group"], e["module"]):
                    modules.append({"title": e["module"], "group": e["group"], "project": False, "exercises": []})
                modules[-1]["exercises"].append(e)
            used = {e["id"] for e in exs}
        for m in cfg.get("module", []):
            members = [by_num[n] for n in m["exercises"] if n in by_num]
            used |= {e["id"] for e in members}
            modules.append({"title": m["title"], "project": m.get("project", False), "exercises": members})
        if rest := [e for e in exs if e["id"] not in used]:  # anything not grouped still shows up
            modules.append({"title": "More", "project": False, "exercises": rest})
        out.append({
            "id": t, "title": cfg.get("title", t), "blurb": cfg.get("blurb", ""), "kind": cfg.get("kind", "code"),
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
    name = "solution." + {"ts": "ts", "sql": "sql"}.get(ex["kind"], "py")
    return {"name": name, "content": (ex["src"] / name).read_text()}


class DoneBody(BaseModel):
    done: bool = True


@app.post("/api/exercise/{ex_id:path}/done")
def mark_done(ex_id: str, body: DoneBody):
    ex = _ex(ex_id, course_ok=True)
    if ex["kind"] != "course":
        raise HTTPException(400, "code exercises are marked done by passing their tests")
    gym.mark_done(ex["id"], body.done)
    return _status(ex["id"], gym.progress(), dt.date.today().isoformat())


def _course_session(ex: dict) -> dict:
    it = ex["item"]
    return {"id": ex["id"], "track": ex["track"], "kind": "course", "title": it["title"], "module": ex["module"], "group": ex["group"],
            "kind_of": it["kind"], "html": it["html"], "resources": it["resources"],
            "library": f"/api/library/repos/{ex['src'].name}/",
            **_status(ex["id"], gym.progress(), dt.date.today().isoformat())}


@app.get("/api/exercise/{ex_id:path}")
async def exercise(ex_id: str):
    ex = _ex(ex_id, course_ok=True)
    if ex["kind"] == "course":
        gym.set_state("current", ex["id"])
        return _course_session(ex)
    ws = await run_in_threadpool(gym.prepare, ex, False)
    gym.set_state("current", ex["id"])
    editable = gym.EDITABLE[ex["kind"]]
    is_test = lambda p: p.name.startswith("test_") or p.name.endswith(".test.ts")  # noqa: E731
    names = sorted((p for p in ws.glob("*") if p.suffix in {".py", ".ts", ".sql"}), key=lambda p: (p.name != editable, is_test(p), p.name))
    files = [{"name": p.name, "content": p.read_text(), "editable": p.name == editable} for p in names]
    meta = ex["meta"]
    return {"id": ex["id"], "track": ex["track"], "kind": ex["kind"], "title": meta["title"],
            "concepts": meta.get("concepts", []), "lesson": (ex["src"] / "lesson.md").read_text(),
            "predict": meta.get("predict"), "followup": meta.get("followup"), "files": files,
            "hints": meta.get("hints", []), "resources": meta.get("resources", []), "minutes": meta.get("minutes"),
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


class ChatBody(BaseModel):
    messages: list[dict]   # [{"role": "user"|"assistant", "content": str}, ...], last one from the user
    test_output: str = ""


@app.post("/api/exercise/{ex_id:path}/chat")
def chat(ex_id: str, body: ChatBody):
    """Multi-turn mentor conversation about this exercise, streamed as plain text."""
    from fastapi.responses import StreamingResponse
    from tutor import chat as mentor
    ex = _ex(ex_id)
    msgs = [{"role": m["role"], "content": str(m["content"])} for m in body.messages
            if m.get("role") in ("user", "assistant") and m.get("content")][-40:]
    if not msgs or msgs[-1]["role"] != "user":
        raise HTTPException(400, "last message must be from the user")
    return StreamingResponse(mentor(ex, gym.ws(ex), msgs, body.test_output), media_type="text/plain; charset=utf-8")


# ---------- editor intelligence ----------
# TypeScript runs fully in the browser (Monaco's TS worker); it only needs Node's type declarations.
# Python has no in-browser service, so completions/hover/signatures come from Jedi and diagnostics from Pyright.

@app.get("/api/ts/types")
def ts_types():
    base = gym.ROOT / "node_modules" / "@types" / "node"
    libs = [{"path": f"file:///node_modules/@types/node/{p.relative_to(base)}", "content": p.read_text()}
            for p in sorted(base.rglob("*.d.ts")) if "ts5.6" not in p.parts]
    # npm packages exercises import (e.g. fast-check), as node_modules/<pkg>/index.d.ts so imports resolve
    for pkg, dts in [("fast-check", "lib/fast-check.d.ts")]:
        if (f := gym.ROOT / "node_modules" / pkg / dts).exists():
            libs.append({"path": f"file:///node_modules/{pkg}/index.d.ts", "content": f.read_text()})
    return libs


class PySource(BaseModel):
    source: str
    line: int = 1    # 1-based, like Monaco
    column: int = 1  # 1-based


def _script(ex_id: str, body: PySource):
    import jedi
    w = gym.ws(_ex(ex_id))
    return jedi.Script(body.source, path=w / "exercise.py", project=jedi.Project(w))


@app.post("/api/py/{ex_id:path}/complete")
def py_complete(ex_id: str, body: PySource):
    out = []
    for c in _script(ex_id, body).complete(body.line, body.column - 1)[:200]:
        out.append({"label": c.name, "kind": c.type, "detail": c.description})
    return out


@app.post("/api/py/{ex_id:path}/hover")
def py_hover(ex_id: str, body: PySource):
    for n in _script(ex_id, body).help(body.line, body.column - 1):
        sig = "\n".join(s.to_string() for s in n.get_signatures()) or n.description
        doc = n.docstring(raw=True).strip()
        return {"markdown": f"```python\n{sig}\n```" + (f"\n\n{doc[:1500]}" if doc else "")}
    return {"markdown": ""}


@app.post("/api/py/{ex_id:path}/signature")
def py_signature(ex_id: str, body: PySource):
    sigs = _script(ex_id, body).get_signatures(body.line, body.column - 1)
    return [{"label": s.to_string(), "params": [p.to_string() for p in s.params], "active": s.index,
             "doc": s.docstring(raw=True)[:800]} for s in sigs]


@app.post("/api/py/{ex_id:path}/diagnostics")
def py_diagnostics(ex_id: str, body: PySource):
    """Pyright on the unsaved buffer, checked beside the real files so sibling imports resolve."""
    import json
    import subprocess
    import tempfile
    pyright = gym.ROOT / "node_modules" / ".bin" / "pyright"
    if not pyright.exists():
        return []
    w = gym.ws(_ex(ex_id))
    with tempfile.NamedTemporaryFile("w", suffix=".py", prefix="_gymcheck_", dir=w, delete=False) as f:
        f.write(body.source)
    try:
        r = subprocess.run([str(pyright), "--outputjson", "--pythonpath", gym.sys.executable, f.name],
                           capture_output=True, text=True, timeout=30, cwd=w)
        diags = json.loads(r.stdout or "{}").get("generalDiagnostics", [])
    except (subprocess.TimeoutExpired, json.JSONDecodeError):
        diags = []
    finally:
        os.unlink(f.name)
    return [{"severity": d["severity"], "message": d["message"], "rule": d.get("rule"),
             "start": d["range"]["start"], "end": d["range"]["end"]} for d in diags]


# Cloned course repos (PDFs, notebooks, code) from library/; StaticFiles refuses paths outside it.
app.mount("/api/library", StaticFiles(directory=gym.LIBRARY, check_dir=False), name="library")

dist = gym.ROOT / "web" / "dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")
