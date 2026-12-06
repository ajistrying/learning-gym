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
TRACK_ORDER = ["python", "typescript", "applied-ai", "langgraph", "sql", "dsa", "math"]
INTERVALS = [1, 3, 7, 21, 60]  # days until the next cold re-solve, per successful solve
HIDDEN = {"solution.py", "solution.ts", "solution.sql", "meta.toml", "__pycache__",
          "mutants", "reference", "node_modules"}  # graders read these from the track (GYM_SRC); never in your workspace
EDITABLE = {"pytest": "exercise.py", "ts": "exercise.ts", "sql": "exercise.sql"}  # sql is graded by pytest
KINDS = {"typescript": "ts", "sql": "sql"}  # every other track is plain pytest
TSC = ROOT / "node_modules" / ".bin" / "tsc"
LIBRARY = ROOT / "library"  # cloned course repos (git-ignored); filled by `gym fetch`

app = typer.Typer(no_args_is_help=True, add_completion=False, help=__doc__)
con = Console()


# ---------- content ----------

def _module_order(track: str) -> dict[str, int]:
    """Exercise number -> position in track.toml's modules, so `gym next` follows the same path as the UI."""
    cfg = TRACKS / track / "track.toml"
    nums = [n for m in tomllib.loads(cfg.read_text()).get("module", []) for n in m["exercises"]] if cfg.exists() else []
    return {n: i for i, n in enumerate(nums)}


def track_config(track: str) -> dict:
    cfg = TRACKS / track / "track.toml"
    return tomllib.loads(cfg.read_text()) if cfg.exists() else {}


def course_items(track: str, cfg: dict) -> list[dict]:
    """A `kind = "course"` track lists course repos ([[course]]); each lecture, homework, project... is an item (see courses.py)."""
    import courses
    out = []
    for c in cfg.get("course", []):
        if not (course := courses.load(c, LIBRARY / "repos" / c["id"])):
            continue  # not fetched yet: `gym fetch`
        for m in course["modules"]:
            out += [{"id": f"{track}/{c['id']}/{it['slug']}", "track": track, "kind": "course", "src": LIBRARY / "repos" / c["id"],
                     "meta": {"title": it["title"]}, "module": m["title"], "item": it,
                     "group": f"{course['number']}: {course['title']}"} for it in m["items"]]
    return out


def exercises(track: str | None = None) -> list[dict]:
    out = []
    for t in TRACK_ORDER:
        if track and t != track:
            continue
        if (cfg := track_config(t)).get("kind") == "course":
            out += course_items(t, cfg)
            continue
        for d in sorted((p for p in (TRACKS / t).glob("*") if p.is_dir() and (p / "meta.toml").exists()),
                        key=lambda p, order=_module_order(t): (order.get(p.name.split("-")[0], len(order)), p.name)):
            meta = tomllib.loads((d / "meta.toml").read_text())
            out.append({"id": f"{t}/{d.name}", "track": t, "src": d, "meta": meta,
                        "kind": KINDS.get(t, "pytest")})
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


def mark_done(ex_id: str, done: bool) -> None:
    """Course items are marked done by hand and never come back for review."""
    with db() as c:
        c.execute("insert or ignore into progress(id) values(?)", (ex_id,))
        c.execute("update progress set solved_at=?, due=null where id=?", (dt.date.today().isoformat() if done else None, ex_id))


def progress() -> dict[str, tuple]:
    return {r[0]: r[1:] for r in db().execute("select id, step, due, attempts, solved_at from progress")}


# ---------- grading ----------

def grader_env(ex: dict) -> dict:
    """Graders that need hidden files (planted mutants, reference suites) or the gym's node_modules find them here."""
    return {**os.environ, "GYM_SRC": str(ex["src"]), "GYM_ROOT": str(ROOT)}


def grade(ex: dict, where: Path) -> tuple[bool, str]:
    if ex["kind"] == "ts":
        return grade_ts(where, grader_env(ex))
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "--no-header", "--color=no",
                        "-W", "ignore::DeprecationWarning", "."], cwd=where, capture_output=True, text=True,
                       env=grader_env(ex))
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def grade_ts(where: Path, env: dict | None = None) -> tuple[bool, str]:
    """Type-check first (types are half the lesson), then run the tests with Node's built-in runner."""
    if not TSC.exists():
        return False, "TypeScript isn't installed: run `npm install` in the gym root."
    files = sorted(p.name for p in where.glob("*.ts"))
    r = subprocess.run([str(TSC), "--noEmit", "--strict", "--target", "es2023", "--module", "nodenext",
                        "--allowImportingTsExtensions", "--erasableSyntaxOnly", "--noUncheckedIndexedAccess",
                        "--typeRoots", str(ROOT / "node_modules" / "@types"), "--types", "node", "--pretty", "false",
                        *files], cwd=where, capture_output=True, text=True)
    if r.returncode:
        return False, "Type errors:\n" + (r.stdout + r.stderr).strip()
    r = subprocess.run(["node", "--test", "--test-reporter=spec", "--disable-warning=ExperimentalWarning",
                        "--disable-warning=MODULE_TYPELESS_PACKAGE_JSON",
                        *(p for p in files if p.endswith(".test.ts"))], cwd=where, capture_output=True, text=True,
                       env={**(env or os.environ), "NO_COLOR": "1"})
    return r.returncode == 0, (r.stdout + r.stderr).strip()


# ---------- presentation ----------

def show_lesson(ex: dict) -> None:
    m = ex["meta"]
    con.print(Panel(Markdown((ex["src"] / "lesson.md").read_text()),
                    title=f"[bold]{m['title']}[/]  ({ex['id']})", border_style="cyan"))
    if res := m.get("resources"):
        con.print("[bold]Read more:[/]")
        for r in res:
            con.print(f"  • {r['title']}: [link={r['url']}]{r['url']}[/]")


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
    con.print(f"\nEdit [bold]{os.path.relpath(ws(ex) / EDITABLE[ex['kind']])}[/]   then: [bold]gym check[/] (or [bold]gym watch[/])")


def code_only(ex: dict) -> dict:
    if ex["kind"] == "course":
        con.print(f"{ex['id']} is a course session: open it with [bold]gym ui[/] and mark it done there.")
        raise typer.Exit(1)
    return ex


def current() -> dict:
    cur = get_state("current")
    if not cur:
        con.print("No current exercise. Run [bold]gym next[/].")
        raise typer.Exit(1)
    return code_only(find(cur))


# ---------- commands ----------

@app.command("list")
def list_(track: str = typer.Argument(None, help="python | typescript | applied-ai | langgraph | sql | dsa | math")):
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
def next_(track: str = typer.Argument(None, help="python | typescript | applied-ai | langgraph | sql | dsa | math")):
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
    if ex["kind"] == "course":
        con.print(f"Next: [bold]{ex['meta']['title']}[/] ({ex['module']}). Watch and work it in [bold]gym ui[/].")
        return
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
    ex = code_only(find(ex_id)) if ex_id else current()
    show_lesson(ex)
    where_to_work(ex)


@app.command()
def check(ex_id: str = typer.Argument(None), quiet: bool = False) -> bool:
    """Grade the current exercise."""
    ex = code_only(find(ex_id)) if ex_id else current()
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
    stamp = lambda: max(p.stat().st_mtime for p in ws(ex).rglob("*") if p.suffix in {".py", ".ts", ".sql"})  # noqa: E731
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
    ex = code_only(find(ex_id)) if ex_id else current()
    prepare(ex, fresh=True)
    con.print(f"Reset {ex['id']}.")


@app.command()
def hint(ai: bool = typer.Option(False, "--ai", help="ask the AI tutor instead of the written hints")):
    """Reveal the next written hint (each call shows one more), or --ai for a tutor nudge."""
    ex = current()
    hints = ex["meta"].get("hints", [])
    if not ai and hints:
        key = f"hints:{ex['id']}"
        n = min(int(get_state(key) or 0) + 1, len(hints))
        set_state(key, str(n))
        for i, h in enumerate(hints[:n], 1):
            con.print(f"[bold magenta]Hint {i}/{len(hints)}:[/] {h}")
        if n == len(hints):
            con.print("[dim]That's all the written hints. `gym hint --ai` asks the tutor about your code.[/]")
        return
    from tutor import ask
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
    for ex in (e for e in exercises(track) if e["kind"] != "course"):  # course items come from cloned course repos
        try:
            problems = validate_code(ex) + validate_meta(ex)
        except Exception as e:  # report and keep going so one broken exercise doesn't hide the rest
            problems = [repr(e)]
        con.print(("[green]ok  [/]" if not problems else "[red]BAD [/]") + ex["id"])
        for p in problems:
            con.print(f"     {p[-1500:]}")
        bad += problems and [ex["id"]]
    if bad:
        raise typer.Exit(1)


def validate_code(ex: dict) -> list[str]:
    ext = {"ts": "ts", "sql": "sql"}.get(ex["kind"], "py")
    sol, test = f"solution.{ext}", ("exercise.test.ts" if ext == "ts" else "test_exercise.py")
    problems = [f"missing {f}" for f in ["lesson.md", f"exercise.{ext}", sol, test] if not (ex["src"] / f).exists()]
    if problems:
        return problems
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "ex"
        shutil.copytree(ex["src"], d, ignore=shutil.ignore_patterns(sol, "meta.toml", "__pycache__", "node_modules"))
        (Path(tmp) / "package.json").write_text('{"type": "module"}')  # same module mode as the real workspace
        (Path(tmp) / "node_modules").symlink_to(ROOT / "node_modules")  # resolve npm packages as the workspace does
        ok, out = grade(ex, d)
        if ok:
            problems.append("stub already passes")
        shutil.copy(ex["src"] / sol, d / f"exercise.{ext}")
        ok, out = grade(ex, d)
        if not ok:
            problems.append("solution fails:\n" + out)
    return problems


def validate_meta(ex: dict) -> list[str]:
    """Every exercise ships 2+ progressive hints and 1+ free reference link."""
    m, problems = ex["meta"], []
    if not isinstance(m.get("minutes"), int):
        problems.append("needs minutes = <target time>")
    if len(m.get("hints", [])) < 2:
        problems.append("needs 2+ hints")
    res = m.get("resources", [])
    if not res:
        problems.append("needs 1+ [[resources]]")
    problems += [f"resource missing title/url: {r}" for r in res if not (r.get("title") and str(r.get("url", "")).startswith("https://"))]
    return problems


@app.command()
def links(track: str = typer.Argument(None)):
    """Author tool: check every resource URL answers (HTTP < 400)."""
    import concurrent.futures as cf
    import urllib.request
    def probe(url: str) -> str | None:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (gym link checker)"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return None if r.status < 400 else str(r.status)
        except Exception as e:
            return repr(e)[:120]
    urls = sorted({(r["url"], e["id"]) for e in exercises(track) for r in e["meta"].get("resources", [])})
    with cf.ThreadPoolExecutor(16) as pool:
        bad = [(u, i, err) for (u, i), err in zip(urls, pool.map(lambda x: probe(x[0]), urls)) if err]
    for u, i, err in bad:
        con.print(f"[red]BAD[/] {i}  {u}  {err}")
    con.print(f"{len(urls) - len(bad)}/{len(urls)} links ok")
    if bad:
        raise typer.Exit(1)


def course_repos() -> dict[str, str]:
    """Course id -> git URL, from every course track's [[course]] tables."""
    return {c["id"]: c["repo"] for t in TRACK_ORDER for c in track_config(t).get("course", []) if c.get("repo")}


@app.command()
def fetch(course: str = typer.Argument(None, help="a course id from a course track (default: all)")):
    """Clone (or update) the course repositories into library/repos/ (needs internet and git)."""
    repos = course_repos()
    if course and course not in repos:
        raise typer.BadParameter(f"unknown course '{course}' (have: {', '.join(repos)})")
    for name in [course] if course else list(repos):
        dest = LIBRARY / "repos" / name
        if (dest / ".git").exists():
            cmd, verb = ["git", "-C", str(dest), "pull", "--ff-only", "--quiet"], "updated"
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            cmd, verb = ["git", "clone", "--depth", "1", "--quiet", repos[name], str(dest)], "cloned"
        con.print(f"[dim]{name}: {' '.join(cmd[:3])} ...[/]")
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            con.print(f"[red]failed[/] {name}: {r.stderr.strip()}")
            raise typer.Exit(1)
        con.print(f"[green]{verb}[/]  {name}  -> {os.path.relpath(dest)}")


@app.command()
def ui(port: int = 8765, open_browser: bool = True):
    """Open the web UI (editor, tests, progress)."""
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
