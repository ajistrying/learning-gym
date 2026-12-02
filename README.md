# gym

A personal learn-by-doing gym with four tracks: **Python design** (ArjanCodes-style), **DSA in Python**
(boot.dev / NeetCode-style), **Linux** (Bandit / Penguin Gym-style missions in a Docker sandbox), and
**LangGraph** (CodeCrafters-style stages that build a research agent and then this gym's own tutor).

Every exercise follows the same loop:
**Learn** (short lesson) → **Predict** (one question) → **Do** → **Check** (tests or a state checker) →
**Review** (AI critique) → **Resurface** (spaced repetition: 1, 3, 7, 21, 60 days, re-solved cold).

## Setup

```bash
uv sync                      # Python 3.12 venv with langgraph, pytest, rich, typer
echo "ANTHROPIC_API_KEY=..." > .env  # only for hint/review; git-ignored, loaded automatically
```
Docker Desktop must be running for the Linux track. The sandbox image builds on first use.

## The web UI (recommended)

```bash
cd web && npm install && npm run build && cd ..   # once, and after UI changes
uv run gym ui                                     # opens http://localhost:8765
```

- **Dashboard:** overall, per-track and per-module progress bars. Projects are shown as segmented
  steppers, one segment per part. Reviews that are due are listed at the top.
- **Sidebar:** collapsible (a slide-over drawer on narrow screens). Every track, then modules and projects, then exercises, each with its status
  (✓ solved, ↻ review due, ◉ attempted).
- **Exercise view:** the lesson and a predict card on the left. On the right, a Monaco editor
  (the editor from VS Code) with your `exercise.py` editable and tests and support files as read-only tabs.
  Linux missions get a real terminal (xterm.js) into the sandbox instead.
- Below the editor: test results and the AI tutor. ⌘S saves (it also autosaves), ⌘↵ runs the tests.
  Passing shows the follow-up question and a "Next exercise" button. Once solved, a **Reference** tab
  shows one model answer (hidden again while a review is due, so reviews stay from memory).

Built with React, shadcn/ui (Base UI and Tailwind), Monaco, xterm.js and FastAPI. The UI and the CLI share the
same `workspace/` and `.gym/progress.db`, so you can switch between them freely.
For UI development, run `uv run gym ui` and `npm run dev` in `web/` together (Vite proxies `/api`).

## Daily use (CLI)

| command | what it does |
|---|---|
| `uv run gym status` | progress per track and reviews due |
| `uv run gym next [track]` | a due review first, otherwise the next new exercise |
| `uv run gym watch` | re-run tests on every save (code tracks) |
| `uv run gym check` | grade the current exercise |
| `uv run gym shell` | open the Linux sandbox (as `learner`, with sudo) |
| `uv run gym hint` / `gym review` | Socratic nudge / design critique from Claude |
| `uv run gym show`, `gym reset`, `gym go <id>`, `gym list [track]` | |

Your work lives in `workspace/` and progress in `.gym/progress.db`. Both are git-ignored, and
`tracks/` stays pristine. Reset the Linux sandbox completely with `docker rm -f gym-linux`.

**Suggested rhythm:** about 45 minutes a day. Clear due reviews first, then one new Python or DSA exercise and one
Linux mission. Do the LangGraph track once Python 1-12 are done.

When you solve the LangGraph capstone, `gym hint` / `gym review` switch to *your* tutor automatically.
The model defaults to `claude-opus-5-5`; override it with `GYM_MODEL`.

## Authoring

Modules and projects are defined per track in `tracks/<track>/track.toml`. An exercise is a folder `tracks/<track>/NN-slug/` containing `meta.toml`, `lesson.md`, and either
`exercise.py` + `solution.py` + `test_exercise.py` (code tracks) or `setup.sh` + `check.sh` + `solution.sh`
(Linux). `uv run gym validate [track]` checks that every stub fails and every reference solution passes.
