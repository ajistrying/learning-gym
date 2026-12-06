"""Importer for "course" tracks: turns a cloned course repository (library/repos/<id>/) into modules and items,
generated from the repo itself. The track's track.toml says where things live; the schedule comes from the
course README's table:

    | Lecture | Topic | [Lecture Notes] | [Chapter] | YouTube | Assignments Due |

One item per schedule row (lectures, and labs like "L3"), plus one per homework set, project and recitation,
placed right after the lecture where it is due. Videos stream from YouTube; PDFs, notebooks and code are served
from library/. Nothing is graded: items are marked done by hand.

A [[course]] in track.toml:
    id, number, title, repo        clone source; cloned to library/repos/<id>
    dir = "Fall 2021"              term folder inside the repo (default: the root)
    notes = "Lecture Notes/F21_Lecture_{n:02d}"   notes when the table has no notes column (a .pdf or a folder)
    notes_number = {"6" = 5, "26" = "x.ipynb"}  when the notes' numbering differs from the schedule's (or a path)
    textbook = "Textbook/*.pdf"    linked from every lecture (at its chapter when the table has one)
    labs = "Labs/lab{n}.ipynb"     notebook for lab rows "L<n>"
    homework_extra = "Homework/Julia/*HW{n:02d}"  more files for homework n (e.g. code alongside a PDF)
    recitations = "Recitations/Recitation {n}"    recitation n goes right before homework n
    projects = "Projects/*.pdf"    files for a project whose schedule link has no folder of its own
    solutions_in_pdf = true        say so on homework pages
    [[course.module]]              optional: title + lectures = ["01", ...], or links = [{title, url, note}];
                                   without modules, a new module starts after each homework is due
"""

import glob
import html
import re
import urllib.parse
from pathlib import Path

SHOWN = {".pdf", ".ipynb", ".jl", ".md", ".py", ".csv", ".html"}  # files worth listing from a homework/project folder
_LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]*)\)")
_YT = re.compile(r"(?:youtube\.com/watch\?v=|youtu\.be/)([\w-]{11})")


def _table(readme: str) -> list[dict[str, str]]:
    """The first markdown table whose header has 'Lecture' and 'Topic', as dicts keyed by lower-case header."""
    lines = readme.splitlines()
    for i, line in enumerate(lines):
        cells = [c.strip().lower() for c in line.strip().strip("|").split("|")]
        if "lecture" in cells and "topic" in cells:
            rows = []
            for row in lines[i + 2:]:
                if not row.strip().startswith("|"):
                    break
                rows.append(dict(zip(cells, (c.strip() for c in row.strip().strip("|").split("|")))))
            return rows
    return []


def _col(row: dict, *names: str) -> str:
    return next((v for k, v in row.items() if any(n in k for n in names)), "")


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _page(intro: str, rows: list[tuple[str, str]]) -> str:
    """Item HTML: a line of context, then its materials (#res/<key> opens one in the viewer, #page/<slug> an item)."""
    lis = "".join(f'<li><a href="#{href}">{html.escape(text)}</a></li>' for href, text in rows)
    return f"<p>{intro}</p>" + (f"<ul>{lis}</ul>" if lis else "")


class _Course:
    def __init__(self, cfg: dict, root: Path):
        self.cfg, self.root = cfg, root
        self.base = root / cfg.get("dir", "")
        self.textbook = self.glob(cfg["textbook"])[:1] if cfg.get("textbook") else []

    def glob(self, pattern: str, **fmt) -> list[Path]:
        """Paths under the term folder; `*` is a wildcard, everything else literal (folder names have spaces)."""
        pat = pattern.format(**fmt)
        return sorted(Path(p) for p in glob.glob(glob.escape(str(self.base) + "/") + "*".join(glob.escape(s) for s in pat.split("*"))))

    def local(self, href: str) -> Path | None:
        """A schedule link as a path in the clone: relative ('Homework/x.pdf') or a GitHub URL into this repo."""
        href = urllib.parse.unquote(href.split("#")[0])
        if m := re.match(r"https://github\.com/[^/]+/[^/]+/(?:tree|blob)/[^/]+/(.*)", href):
            p = self.root / m.group(1)
        elif href and not href.startswith(("http:", "https:")):
            p = self.base / href
        else:
            return None
        return p if p.exists() else None

    @staticmethod
    def files(p: Path) -> list[Path]:
        """A file, or the shown files in a folder (recursively, skipping data folders and dotfiles)."""
        if p.is_file():
            return [p]
        return sorted((f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in SHOWN
                       and "data" not in f.relative_to(p).parts[:-1] and not f.name.startswith(".")),
                      key=lambda f: (f.suffix.lower() != ".pdf", f.suffix.lower() == ".html", f.name.lower()))  # PDFs first

    def res(self, f: Path, title: str | None = None, frag: str = "") -> dict:
        rel = f.relative_to(self.root).as_posix()
        return {"type": {".pdf": "pdf", ".ipynb": "notebook", ".html": "html"}.get(f.suffix.lower(), "code"), "title": title or f.name,
                "file": urllib.parse.quote(rel) + frag, "github": f"{self.cfg['repo']}/blob/HEAD/{urllib.parse.quote(rel)}"}


def _build(cfg: dict, root: Path) -> dict:
    c = _Course(cfg, root)
    number = cfg.get("number", root.name)
    items: list[dict] = []  # schedule order
    made: dict[str, dict] = {}

    def assignment(text: str, href: str) -> dict | None:
        """The homework / project item a schedule link names (made once, where it is first due)."""
        m = re.search(r"(?:HW|Homework)\s*0?(\d+)|Project\s*0?(\d+)", text, re.I)
        if not m:
            return None
        hw = m.group(1) is not None
        n = int(m.group(1) or m.group(2))
        slug = f"{'hw' if hw else 'project'}-{n:02d}"
        if slug in made:
            return made[slug]
        where = c.local(href)
        files = c.files(where) if where else ([] if hw else [f for p in c.glob(cfg.get("projects", "")) for f in c.files(p)] if cfg.get("projects") else [])
        if hw and cfg.get("homework_extra"):
            files += [f for p in c.glob(cfg["homework_extra"], n=n) for f in c.files(p)]
        res = {f"f{i}": c.res(f) for i, f in enumerate(files)}
        title = f"Homework {n}" if hw else f"Project {n}"
        intro = f"{number} {title}. The gym doesn't grade it: work it, check your answers, then mark it done."
        if hw and cfg.get("solutions_in_pdf"):
            intro += " Written solutions are at the end of the PDF."
        if not hw and not where:
            intro += " The course publishes only this overview of the projects; full project files are available on request from the department."
        made[slug] = {"slug": slug, "title": title, "kind": "hw" if hw else "project", "resources": res,
                      "html": _page(intro, [(f"res/{k}", r["title"]) for k, r in res.items()])}
        return made[slug]

    for row in _table((c.base / "README.md").read_text()):
        num, topic = _col(row, "lecture"), _col(row, "topic")
        lab = num.upper().startswith("L")
        n = int(re.sub(r"\D", "", num) or 0)
        res, rows = {}, []
        if yt := _YT.search(_col(row, "youtube")):
            res["video"] = {"type": "video", "title": "Lab video" if lab else "Lecture video", "youtube": yt.group(1), "start": None, "end": None}
            rows.append(("res/video", res["video"]["title"]))
        if lab:
            notes = []
        elif _col(row, "notes"):
            notes = [p for _, h in _LINK.findall(_col(row, "notes")) if (p := c.local(h))]
        elif isinstance(alt := cfg.get("notes_number", {}).get(str(n)), str):
            notes = c.glob(alt)
        else:
            notes = c.glob(cfg["notes"] + "*", n=alt or n) if cfg.get("notes") else []
        for f in (f for p in notes for f in c.files(p)):
            key = f"notes{len(res)}"
            res[key] = c.res(f, "Lecture notes" if f.suffix == ".pdf" else f.name)
            rows.append((f"res/{key}", res[key]["title"] + (" (PDF)" if f.suffix == ".pdf" else "")))
        if lab and cfg.get("labs"):
            for f in c.glob(cfg["labs"], n=n):
                res["lab"] = c.res(f, f"Lab {n} notebook")
                rows.append(("res/lab", res["lab"]["title"]))
        if c.textbook and not lab:
            chapters = _col(row, "chapter")
            ch = re.match(r"\d+", chapters)
            res["textbook"] = c.res(c.textbook[0], f"Textbook, chapter {ch.group(0)}" if ch else "Textbook",
                                    f"#nameddest=chapter.{ch.group(0)}" if ch else "")
            rows.append(("res/textbook", f"Textbook, chapters {chapters}" if ch and "-" in chapters else res["textbook"]["title"]))
        due = [a for t, h in _LINK.findall(_col(row, "assignment", "due")) if (a := assignment(t, h))]
        rows += [(f"page/{a['slug']}", f"Due: {a['title']}") for a in due]
        title = f"Lab {n}: {re.sub(r'^Lab:\s*', '', topic)}" if lab else f"Lecture {n}: {topic}"
        items.append({"slug": f"lab-{n:02d}" if lab else f"lecture-{n:02d}", "title": title, "kind": "lab" if lab else "lecture",
                      "lecture": num, "resources": res, "html": _page(f"{number} · {html.escape(topic)}", rows)})
        for a in due:  # recitation n just before homework n
            if a["kind"] == "hw" and cfg.get("recitations"):
                k = int(a["slug"][3:])
                for folder in c.glob(cfg["recitations"], n=k):
                    rres = {f"f{i}": c.res(f) for i, f in enumerate(c.files(folder))}
                    items.append({"slug": f"recitation-{k:02d}", "title": f"Recitation {k}", "kind": "recitation",
                                  "resources": rres, "html": _page(f"Recitation material for homework {k}: drill problems and worked examples.",
                                                                   [(f"res/{x}", r["title"]) for x, r in rres.items()])})
            items.append(a)
    return {"id": root.name, "number": number, "title": cfg.get("title", number), "modules": _group(cfg, items)}


def _group(cfg: dict, items: list[dict]) -> list[dict]:
    if not cfg.get("module"):  # one module per homework cycle
        mods, cur = [], []
        for it in items:
            cur.append(it)
            if it["kind"] == "hw":
                mods.append(cur)
                cur = []
        if cur:
            mods.append(cur)

        def name(ms: list[dict]) -> str:
            lec = [int(i["lecture"]) for i in ms if i["kind"] == "lecture"]
            hw = [i["title"] for i in ms if i["kind"] == "hw"]
            span = f"Lectures {lec[0]}–{lec[-1]}" if len(lec) > 1 else f"Lecture {lec[0]}" if lec else "Wrap-up"
            return f"{span} · {hw[0]}" if hw else span
        return [{"title": name(m), "items": m} for m in mods]

    after: dict[str, list[dict]] = {}  # a schedule row with the recitation/homework/project items that follow it
    row = None
    for it in items:
        if it["kind"] in ("lecture", "lab"):
            row = it["lecture"]
        after.setdefault(row, []).append(it)
    out = []
    for m in cfg["module"]:
        if links := m.get("links"):
            members = [{"slug": _slug(l["title"]), "title": l["title"], "kind": "link",
                        "resources": {"link": {"type": "link", "title": l["title"], "url": l["url"]}},
                        "html": _page(html.escape(l.get("note", "")), [("res/link", f"Open {l['title']}")])} for l in links]
        else:
            members = [it for lec in m["lectures"] for it in after.get(lec, [])]
        out.append({"title": m["title"], "items": members})
    placed = {it["slug"] for m in out for it in m["items"]}
    if rest := [it for it in items if it["slug"] not in placed]:  # anything the config didn't place still shows up
        out.append({"title": "More", "items": rest})
    return out


_cache: dict = {}


def load(cfg: dict, root: Path) -> dict | None:
    """The course a [[course]] table describes, cloned at `root`, as
    {id, number, title, modules: [{title, items: [{slug, title, kind, html, resources}]}]}; None if not fetched yet."""
    if not (root / cfg.get("dir", "") / "README.md").exists():
        return None
    git = root / ".git"
    key = (repr(cfg), str(root), git.stat().st_mtime if git.exists() else None)  # re-import after `gym fetch` updates it
    if key not in _cache:
        _cache[key] = _build(cfg, root)
    return _cache[key]
