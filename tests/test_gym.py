import datetime as dt

import gym


def test_spaced_repetition_schedule(tmp_path, monkeypatch):
    monkeypatch.setattr(gym, "DB_PATH", tmp_path / "p.db")
    today = dt.date.today()
    assert gym.record("x", passed=False) == 0           # a failure just counts the attempt
    assert gym.record("x", passed=True) == 1            # first solve -> review tomorrow
    assert gym.record("x", passed=True) == 1            # re-passing before due doesn't advance
    with gym.db() as c:                                 # pretend the review came due
        c.execute("update progress set due=? where id='x'", (today.isoformat(),))
    assert gym.record("x", passed=True) == 3
    step, due, attempts, solved = gym.progress()["x"]
    assert (step, attempts, solved) == (2, 4, today.isoformat())


def test_validate_reference_exercises():
    for ex in gym.exercises("python")[:1]:
        assert gym.validate_code(ex) == []


def test_fetch_clones_then_updates(tmp_path, monkeypatch):
    import subprocess
    src = tmp_path / "src"
    src.mkdir()
    (src / "README.md").write_text("# course")
    for cmd in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
        subprocess.run(["git", "-C", str(src), *cmd], check=True)
    monkeypatch.setattr(gym, "LIBRARY", tmp_path / "library")
    monkeypatch.setattr(gym, "course_repos", lambda: {"demo": str(src)})
    gym.fetch(None)
    assert (tmp_path / "library" / "repos" / "demo" / "README.md").read_text() == "# course"
    gym.fetch("demo")  # second run pulls instead of cloning


def test_course_track_is_generated_from_the_repo(tmp_path, monkeypatch):
    """A tiny course repo: a README schedule, notes, a textbook, a homework folder and a lab notebook."""
    root = tmp_path / "library" / "repos" / "demo"
    for f in ["Notes/L01.pdf", "Notes/L02.pdf", "Book/book.pdf", "HW/Homework 1/hw1.pdf", "HW/Homework 1/hw1.ipynb",
              "HW/Homework 1/data/big.csv", "Labs/lab1.ipynb", "Rec/Recitation 1/drill.pdf"]:
        (root / f).parent.mkdir(parents=True, exist_ok=True)
        (root / f).write_text("x")
    (root / "README.md").write_text("""# Demo
| Lecture | Topic | Chapter | YouTube | Assignments due |
|---|---|---|---|---|
| 1 | Vectors <b> | 1-2 | [Video](https://www.youtube.com/watch?v=AAAAAAAAAAA) | |
| L1 | Lab: Setup | | [Video](https://www.youtube.com/watch?v=BBBBBBBBBBB&list=x) | |
| 2 | Matrices | 3 | [Video](https://youtu.be/CCCCCCCCCCC) | [Homework 1](https://github.com/org/demo/tree/main/HW/Homework%201) |
| 3 | Wrap | | | |

More text.
""")
    (tmp_path / "tracks" / "m").mkdir(parents=True)
    (tmp_path / "tracks" / "m" / "track.toml").write_text("""kind = "course"
[[course]]
id = "demo"
number = "D 1"
title = "Demo"
repo = "https://github.com/org/demo"
notes = "Notes/L{n:02d}.pdf"
textbook = "Book/*.pdf"
labs = "Labs/lab{n}.ipynb"
recitations = "Rec/Recitation {n}"
notes_number = { "3" = "Notes/L01.pdf" }
[[course]]
id = "missing"
repo = "https://example.invalid/x"
""")
    monkeypatch.setattr(gym, "LIBRARY", tmp_path / "library")
    monkeypatch.setattr(gym, "TRACKS", tmp_path / "tracks")
    monkeypatch.setattr(gym, "TRACK_ORDER", ["m"])
    monkeypatch.setattr(gym, "DB_PATH", tmp_path / "p.db")

    items = gym.exercises("m")  # the unfetched course is skipped
    assert [i["id"].split("/", 1)[1] for i in items] == [
        "demo/lecture-01", "demo/lab-01", "demo/lecture-02", "demo/recitation-01", "demo/hw-01", "demo/lecture-03"]
    assert [(i["group"], i["module"]) for i in items][::5] == [("D 1: Demo", "Lectures 1–2 · Homework 1"), ("D 1: Demo", "Lecture 3")]
    lec1, lab, lec2, rec, hw, lec3 = (i["item"] for i in items)
    assert lec1["resources"]["video"]["youtube"] == "AAAAAAAAAAA"
    assert lec1["resources"]["textbook"]["file"] == "Book/book.pdf#nameddest=chapter.1"
    assert "Vectors &lt;b&gt;" in lec1["html"]  # README text is escaped
    assert lab["resources"]["lab"]["type"] == "notebook" and "textbook" not in lab["resources"]
    assert '"#page/hw-01"' in lec2["html"]
    assert sorted(r["file"].rsplit("/", 1)[1] for r in hw["resources"].values()) == ["hw1.ipynb", "hw1.pdf"]  # no data/
    assert [r["title"] for r in rec["resources"].values()] == ["drill.pdf"]
    assert lec3["resources"]["notes0"]["file"] == "Notes/L01.pdf"  # notes_number override

    from fastapi.testclient import TestClient
    import server
    api = TestClient(server.app)
    page = api.get(f"/api/exercise/{items[0]['id']}").json()
    assert page["library"] == "/api/library/repos/demo/" and page["resources"]["video"]["youtube"] == "AAAAAAAAAAA"
    assert api.get(page["library"] + "Notes/L01.pdf").text == "x"  # served from library/
    assert api.post(f"/api/exercise/{items[0]['id']}/done", json={"done": True}).json()["solved"]
    _, due, _, solved = gym.progress()[items[0]["id"]]
    assert solved and due is None  # done, and never scheduled for review
