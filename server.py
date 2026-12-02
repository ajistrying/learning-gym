"""Web UI backend: a thin HTTP/WebSocket layer over gym.py. Run with `gym ui`."""

import asyncio
import datetime as dt
import fcntl
import os
import pty
import signal
import struct
import termios
import tomllib

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import gym

app = FastAPI(title="gym")
EDITABLE = "exercise.py"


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
    name = "solution.sh" if ex["kind"] == "linux" else "solution.py"
    return {"name": name, "content": (ex["src"] / name).read_text()}


@app.get("/api/exercise/{ex_id:path}")
async def exercise(ex_id: str):
    ex = _ex(ex_id)
    try:
        ws = await run_in_threadpool(gym.prepare, ex, False)
    except Exception:  # Linux missions need Docker; gym.ensure_container exits when it's down
        raise HTTPException(503, "The Linux sandbox needs Docker. Start Docker Desktop and reload.")
    gym.set_state("current", ex["id"])
    files = []
    if ex["kind"] == "pytest":
        names = sorted((p for p in ws.glob("*.py")), key=lambda p: (p.name != EDITABLE, p.name.startswith("test_"), p.name))
        files = [{"name": p.name, "content": p.read_text(), "editable": p.name == EDITABLE} for p in names]
    meta = ex["meta"]
    return {"id": ex["id"], "track": ex["track"], "kind": ex["kind"], "title": meta["title"],
            "concepts": meta.get("concepts", []), "lesson": (ex["src"] / "lesson.md").read_text(),
            "predict": meta.get("predict"), "followup": meta.get("followup"), "files": files,
            **_status(ex["id"], gym.progress(), dt.date.today().isoformat())}


class FileBody(BaseModel):
    content: str


@app.put("/api/exercise/{ex_id:path}/file")
def save(ex_id: str, body: FileBody):
    ex = _ex(ex_id)
    (gym.ws(ex) / EDITABLE).write_text(body.content)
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


@app.websocket("/api/terminal")
async def terminal(sock: WebSocket):
    """Bridge xterm.js <-> `docker exec -it` through a real PTY (so colors, vim, Ctrl-C and resize work)."""
    await sock.accept()
    try:
        await run_in_threadpool(gym.ensure_container)
    except BaseException as e:  # ensure_container raises typer.Exit when Docker is down
        await sock.send_text(f"\r\nCould not start the Linux sandbox ({e!r}). Is Docker running?\r\n")
        await sock.close()
        return
    pid, fd = pty.fork()
    if pid == 0:  # child: become the docker client attached to this PTY
        os.execvp("docker", ["docker", "exec", "-it", "-u", "learner", "-w", "/home/learner",
                             "-e", "TERM=xterm-256color", gym.CONTAINER, "bash", "-l"])
    loop = asyncio.get_running_loop()
    out: asyncio.Queue[bytes] = asyncio.Queue()

    def readable():
        try:
            out.put_nowait(os.read(fd, 65536))
        except OSError:
            out.put_nowait(b"")

    loop.add_reader(fd, readable)

    async def pump():
        while data := await out.get():
            await sock.send_bytes(data)
        await sock.close()

    pump_task = asyncio.create_task(pump())
    try:
        while True:
            msg = await sock.receive_text()
            if msg.startswith("\x00resize:"):  # control message from the client: "\0resize:<cols>x<rows>"
                cols, rows = map(int, msg[8:].split("x"))
                fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
            else:
                os.write(fd, msg.encode())
    except (WebSocketDisconnect, RuntimeError, OSError):
        pass
    finally:
        loop.remove_reader(fd)
        pump_task.cancel()
        try:
            os.kill(pid, signal.SIGHUP)
            os.waitpid(pid, 0)
        except (ProcessLookupError, ChildProcessError):
            pass
        os.close(fd)


dist = gym.ROOT / "web" / "dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")
