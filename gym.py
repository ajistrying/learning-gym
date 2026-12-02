"""gym: a personal learn-by-doing CLI. Learn -> Predict -> Do -> Check -> Review -> Resurface."""

import datetime as dt
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")  # ANTHROPIC_API_KEY for the tutor; real env vars win
TRACKS = ROOT / "tracks"
WORKSPACE = ROOT / "workspace"
DB_PATH = ROOT / ".gym" / "progress.db"
TRACK_ORDER = ["python", "dsa", "linux", "langgraph"]
INTERVALS = [1, 3, 7, 21, 60]  # days until the next cold re-solve, per successful solve
CONTAINER = "gym-linux"
HIDDEN = {"solution.py", "solution.sh", "setup.sh", "check.sh", "meta.toml", "__pycache__"}

app = typer.Typer(no_args_is_help=True, add_completion=False, help=__doc__)
con = Console()


# ---------- content ----------

def exercises(track: str | None = None) -> list[dict]:
    out = []
    for t in TRACK_ORDER:
        if track and t != track:
            continue
        for d in sorted(p for p in (TRACKS / t).glob("*") if p.is_dir() and (p / "meta.toml").exists()):
            meta = tomllib.loads((d / "meta.toml").read_text())
            out.append({"id": f"{t}/{d.name}", "track": t, "src": d, "meta": meta,
                        "kind": "linux" if t == "linux" else "pytest"})
    return out


def find(ex_id: str) -> dict:
    matches = [e for e in exercises() if e["id"] == ex_id or e["id"].endswith("/" + ex_id)]
    if not matches:
        raise typer.BadParameter(f"no exercise '{ex_id}' (see `gym list`)")
    return matches[0]


def ws(ex: dict) -> Path:
    return WORKSPACE / ex["id"]


def prepare(ex: dict, fresh: bool) -> Path:
    dst = ws(ex)
    if fresh and dst.exists():
        shutil.rmtree(dst)
    if not dst.exists():
        shutil.copytree(ex["src"], dst, ignore=shutil.ignore_patterns(*HIDDEN))
    if ex["kind"] == "linux":
        ensure_container()
        # setup re-randomises the mission, so run it once per container (or on reset), not on every open
        marker = "/root/.gym-ready/" + ex["id"].replace("/", "_")
        if fresh or subprocess.run(["docker", "exec", CONTAINER, "test", "-e", marker]).returncode:
            sh(ex["src"] / "setup.sh", user="root")
            subprocess.run(["docker", "exec", CONTAINER, "sh", "-c", f"mkdir -p /root/.gym-ready && touch {marker}"])
    return dst


# ---------- progress (sqlite) ----------

def db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.execute("create table if not exists progress(id text primary key, step int default 0, "
              "due text, attempts int default 0, solved_at text)")
    c.execute("create table if not exists state(key text primary key, value text)")
    return c


def get_state(key: str) -> str | None:
    row = db().execute("select value from state where key=?", (key,)).fetchone()
    return row[0] if row else None


def set_state(key: str, value: str) -> None:
    with db() as c:
        c.execute("insert or replace into state values(?,?)", (key, value))


def record(ex_id: str, passed: bool) -> int:
    """Count the attempt; on pass advance the spaced-repetition step. Returns days until next review."""
    today = dt.date.today()
    with db() as c:
        c.execute("insert or ignore into progress(id) values(?)", (ex_id,))
        c.execute("update progress set attempts=attempts+1 where id=?", (ex_id,))
        if not passed:
            return 0
        step, due = c.execute("select step, due from progress where id=?", (ex_id,)).fetchone()
        if due and dt.date.fromisoformat(due) > today:  # re-passing before it is due doesn't count
            return (dt.date.fromisoformat(due) - today).days
        days = INTERVALS[min(step, len(INTERVALS) - 1)]
        c.execute("update progress set step=?, due=?, solved_at=coalesce(solved_at, ?) where id=?",
                  (step + 1, (today + dt.timedelta(days=days)).isoformat(), today.isoformat(), ex_id))
        return days


def progress() -> dict[str, tuple]:
    return {r[0]: r[1:] for r in db().execute("select id, step, due, attempts, solved_at from progress")}


# ---------- grading ----------

def sh(script: Path, user: str = "root") -> subprocess.CompletedProcess:
    return subprocess.run(["docker", "exec", "-i", "-u", user, "-w", "/home/learner", CONTAINER, "bash", "-s"],
                          stdin=script.open(), capture_output=True, text=True)


def ensure_container(name: str = CONTAINER) -> None:
    if subprocess.run(["docker", "info"], capture_output=True).returncode:
        con.print("[red]Docker is not running. Start Docker Desktop and retry.[/]")
        raise typer.Exit(1)
    if subprocess.run(["docker", "image", "inspect", CONTAINER], capture_output=True).returncode:
        con.print("Building the Linux sandbox image (one time)...")
        subprocess.run(["docker", "build", "-t", CONTAINER, str(ROOT / "linux")], check=True)
    running = subprocess.run(["docker", "inspect", "-f", "{{.State.Running}}", name], capture_output=True, text=True)
    if running.stdout.strip() != "true":
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
        subprocess.run(["docker", "run", "-d", "--name", name, "--hostname", "penguin", CONTAINER,
                        "sleep", "infinity"], check=True, capture_output=True)


def grade(ex: dict, where: Path) -> tuple[bool, str]:
    if ex["kind"] == "linux":
        ensure_container()
        r = sh(ex["src"] / "check.sh")
    else:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "--no-header", "--color=no",
                            "-W", "ignore::DeprecationWarning", "."], cwd=where, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


# ---------- presentation ----------

def show_lesson(ex: dict) -> None:
    m = ex["meta"]
    con.print(Panel(Markdown((ex["src"] / "lesson.md").read_text()),
                    title=f"[bold]{m['title']}[/]  ({ex['id']})", border_style="cyan"))


def ask_predict(ex: dict) -> None:
    p = ex["meta"].get("predict")
    if not p:
        return
    con.print(f"\n[bold magenta]Predict first:[/] {p['question']}")
    for i, choice in enumerate(p["choices"]):
        con.print(f"  {chr(97 + i)}) {choice}")
    guess = typer.prompt("your answer", default="").strip().lower()[:1]
    right = chr(97 + p["answer"])
    con.print("[green]Correct.[/]" if guess == right else f"[yellow]Answer: {right}).[/]", p.get("why", ""))


def where_to_work(ex: dict) -> None:
    if ex["kind"] == "linux":
        con.print("\nWork in the sandbox: [bold]gym shell[/]   then: [bold]gym check[/]")
    else:
        con.print(f"\nEdit [bold]{os.path.relpath(ws(ex) / 'exercise.py')}[/]   then: [bold]gym check[/] (or [bold]gym watch[/])")


def current() -> dict:
    cur = get_state("current")
    if not cur:
        con.print("No current exercise. Run [bold]gym next[/].")
        raise typer.Exit(1)
    return find(cur)


# ---------- commands ----------

@app.command("list")
def list_(track: str = typer.Argument(None, help="python | dsa | linux | langgraph")):
    """List exercises and their status."""
    prog, today = progress(), dt.date.today().isoformat()
    t = Table("id", "title", "status", "next review")
    for e in exercises(track):
        step, due, attempts, solved = prog.get(e["id"], (0, None, 0, None))
        status = "[green]solved[/]" if solved else (f"[yellow]{attempts} tries[/]" if attempts else "")
        t.add_row(e["id"], e["meta"]["title"], status, f"[red]{due}[/]" if due and due <= today else (due or ""))
    con.print(t)


@app.command()
def status():
    """Progress per track and reviews due today."""
    prog, today = progress(), dt.date.today().isoformat()
    t = Table("track", "solved", "total", "due today")
    for track in TRACK_ORDER:
        exs = exercises(track)
        solved = sum(1 for e in exs if prog.get(e["id"], (0, None, 0, None))[3])
        due = sum(1 for e in exs if (d := prog.get(e["id"], (0, None))[1]) and d <= today)
        t.add_row(track, str(solved), str(len(exs)), str(due))
    con.print(t)
    if cur := get_state("current"):
        con.print(f"current: [bold]{cur}[/]")


@app.command("next")
def next_(track: str = typer.Argument(None, help="python | dsa | linux | langgraph")):
    """Start the next thing: a due review first, else the first unsolved exercise."""
    prog, today = progress(), dt.date.today().isoformat()
    exs = exercises(track)
    due = sorted((e for e in exs if (d := prog.get(e["id"], (0, None))[1]) and d <= today),
                 key=lambda e: prog[e["id"]][1])
    if due:
        ex, review = due[0], True
    else:
        unsolved = [e for e in exs if not prog.get(e["id"], (0, None, 0, None))[3]]
        if not unsolved:
            con.print("[green]Nothing due and nothing unsolved here. Nice.[/]")
            return
        ex, review = unsolved[0], False
    start(ex, review)


def start(ex: dict, review: bool) -> None:
    set_state("current", ex["id"])
    if review:
        con.print(Panel(f"[bold]Review:[/] solve [bold]{ex['meta']['title']}[/] again from a blank stub, "
                        "without looking at your old answer.", border_style="magenta"))
        prepare(ex, fresh=True)
        con.print("(`gym show` prints the lesson if you need it.)")
    else:
        show_lesson(ex)
        ask_predict(ex)
        prepare(ex, fresh=False)
    where_to_work(ex)


@app.command()
def go(ex_id: str):
    """Jump to a specific exercise, e.g. `gym go dsa/03-two-sum`."""
    start(find(ex_id), review=False)


@app.command()
def show(ex_id: str = typer.Argument(None)):
    """Print the lesson for the current (or given) exercise."""
    ex = find(ex_id) if ex_id else current()
    show_lesson(ex)
    where_to_work(ex)


@app.command()
def check(ex_id: str = typer.Argument(None), quiet: bool = False) -> bool:
    """Grade the current exercise."""
    ex = find(ex_id) if ex_id else current()
    if not ws(ex).exists():
        prepare(ex, fresh=False)
    ok, out = grade(ex, ws(ex))
    days = record(ex["id"], ok)
    if ok:
        con.print(Panel(f"[bold green]PASS[/] {ex['meta']['title']}. Next review in {days} day(s).",
                        border_style="green"))
        if f := ex["meta"].get("followup"):
            con.print(f"\n[bold magenta]Before moving on:[/] {f['question']}")
            typer.prompt("your answer", default="")
            con.print(f"[cyan]Reference:[/] {f['answer']}")
        con.print("\n[dim]Optional: `gym review` for a design critique, then `gym next`.[/]")
    else:
        con.print(Panel(out[-3000:] or "check failed", title="[red]not yet[/]", border_style="red"))
        if not quiet:
            con.print("[dim]Stuck? `gym hint`[/]")
    return ok


@app.command()
def watch():
    """Re-run the check every time you save."""
    ex = current()
    if ex["kind"] == "linux":
        con.print("watch is for code exercises; use `gym check` for Linux.")
        raise typer.Exit(1)
    stamp = lambda: max(p.stat().st_mtime for p in ws(ex).rglob("*.py"))  # noqa: E731
    last = 0.0
    con.print(f"Watching {ws(ex)} (Ctrl-C to stop)")
    while True:
        if (s := stamp()) != last:
            last = s
            con.clear()
            if check(None, quiet=True):
                return
        time.sleep(0.5)


@app.command()
def reset(ex_id: str = typer.Argument(None)):
    """Throw away your work on an exercise and start from the stub again."""
    ex = find(ex_id) if ex_id else current()
    prepare(ex, fresh=True)
    con.print(f"Reset {ex['id']}.")


@app.command()
def shell():
    """Open a shell in the Linux sandbox."""
    ensure_container()
    subprocess.run(["docker", "exec", "-it", "-u", "learner", "-w", "/home/learner", CONTAINER, "bash", "-l"])


@app.command()
def hint():
    """Ask the tutor for a nudge (not the answer)."""
    from tutor import ask
    ex = current()
    ok, out = grade(ex, ws(ex))
    con.print(Markdown(ask("hint", ex, ws(ex), out)))


@app.command()
def review():
    """Ask the tutor to critique your passing solution (design, naming, complexity)."""
    from tutor import ask
    ex = current()
    ok, out = grade(ex, ws(ex))
    if not ok:
        con.print("Make it pass first (`gym check`), then ask for a review.")
        raise typer.Exit(1)
    con.print(Markdown(ask("review", ex, ws(ex), out)))


@app.command()
def validate(track: str = typer.Argument(None)):
    """Author tool: every stub must FAIL its checks and every reference solution must PASS."""
    bad = []
    for ex in exercises(track):
        try:
            problems = validate_linux(ex) if ex["kind"] == "linux" else validate_pytest(ex)
        except Exception as e:  # report and keep going so one broken exercise doesn't hide the rest
            problems = [repr(e)]
        con.print(("[green]ok  [/]" if not problems else "[red]BAD [/]") + ex["id"])
        for p in problems:
            con.print(f"     {p[-1500:]}")
        bad += problems and [ex["id"]]
    if bad:
        raise typer.Exit(1)


def validate_pytest(ex: dict) -> list[str]:
    problems = []
    for f in ["lesson.md", "exercise.py", "solution.py", "test_exercise.py"]:
        if not (ex["src"] / f).exists():
            problems.append(f"missing {f}")
    if problems:
        return problems
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "ex"
        shutil.copytree(ex["src"], d, ignore=shutil.ignore_patterns("solution.py", "meta.toml", "__pycache__"))
        ok, out = grade(ex, d)
        if ok:
            problems.append("stub already passes")
        shutil.copy(ex["src"] / "solution.py", d / "exercise.py")
        ok, out = grade(ex, d)
        if not ok:
            problems.append("solution fails:\n" + out)
    return problems


def validate_linux(ex: dict) -> list[str]:
    problems = [f"missing {f}" for f in ["lesson.md", "setup.sh", "check.sh", "solution.sh"]
                if not (ex["src"] / f).exists()]
    if problems:
        return problems
    name = "gym-linux-validate"
    ensure_container()  # makes sure the image exists
    subprocess.run(["docker", "rm", "-f", name], capture_output=True)
    subprocess.run(["docker", "run", "-d", "--name", name, "--hostname", "penguin", CONTAINER, "sleep", "infinity"],
                   check=True, capture_output=True)
    run = lambda f, u: subprocess.run(  # noqa: E731
        ["docker", "exec", "-i", "-u", u, "-w", "/home/learner", name, "bash", "-s"],
        stdin=(ex["src"] / f).open(), capture_output=True, text=True)
    try:
        if (r := run("setup.sh", "root")).returncode:
            return ["setup.sh failed: " + r.stderr]
        if run("check.sh", "root").returncode == 0:
            problems.append("check passes before solving")
        if (r := run("solution.sh", "learner")).returncode:
            problems.append("solution.sh failed: " + r.stdout + r.stderr)
        if (r := run("check.sh", "root")).returncode:
            problems.append("check fails after solution: " + r.stdout + r.stderr)
    finally:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
    return problems


@app.command()
def ui(port: int = 8765, open_browser: bool = True):
    """Open the web UI (editor, terminal, progress)."""
    import threading
    import webbrowser

    import uvicorn
    if not (ROOT / "web" / "dist").exists():
        con.print("[yellow]UI not built yet: run `npm install && npm run build` in web/ first.[/]")
        raise typer.Exit(1)
    if open_browser:
        threading.Timer(1.0, webbrowser.open, [f"http://localhost:{port}"]).start()
    uvicorn.run("server:app", host="127.0.0.1", port=port)


if __name__ == "__main__":
    app()
