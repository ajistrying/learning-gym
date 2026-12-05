# gym

A personal learn-by-doing gym with four tracks, with software design and refactoring first:
**Python design** (ArjanCodes-style: design principles, refactoring katas, architecture patterns, design
interviews, multi-part projects), **TypeScript design** (types that make illegal states unrepresentable,
design patterns and refactoring), **DSA in Python** (boot.dev / NeetCode-style), and **LangGraph**
(CodeCrafters-style stages that build a research agent and then this gym's own tutor).

Every exercise follows the same loop:
**Learn** (short lesson) → **Predict** (one question) → **Do** → **Check** (tests, plus `tsc --strict` for TypeScript) →
**Review** (AI critique) → **Resurface** (spaced repetition: 1, 3, 7, 21, 60 days, re-solved cold).

## Setup

```bash
uv sync                      # Python 3.12 venv with langgraph, pytest, rich, typer
npm install                  # TypeScript track toolchain (tsc + @types/node); needs Node 22.18+
echo "ANTHROPIC_API_KEY=..." > .env  # only for the AI tutor; git-ignored, loaded automatically
```

## The web UI (recommended)

```bash
cd web && npm install && npm run build && cd ..   # once, and after UI changes
uv run gym ui                                     # opens http://localhost:8765
```

- **Dashboard:** overall, per-track and per-module progress bars. Projects are shown as segmented
  steppers, one segment per part. Reviews that are due are listed at the top.
- **Sidebar:** collapsible (a slide-over drawer on narrow screens). Every track, then modules and projects, then exercises, each with its status
  (✓ solved, ↻ review due, ◉ attempted).
- **Exercise view:** the lesson and a predict card on the left, then **Hints** (written, progressive, revealed
  one at a time only if you ask) and **Read more** (free, vetted docs for that exercise's concepts). On the right,
  a Monaco editor (the editor from VS Code) with your `exercise.py` / `exercise.ts` editable and tests as
  read-only tabs.
- Below the editor: test results and the AI tutor (**Ask tutor** nudges about your actual code). ⌘S saves (it also autosaves), ⌘↵ runs the tests.
  Passing shows the follow-up question and a "Next exercise" button. Once solved, a **Reference** tab
  shows one model answer (hidden again while a review is due, so reviews stay from memory).

Built with React, shadcn/ui (Base UI and Tailwind), Monaco and FastAPI. The UI and the CLI share the
same `workspace/` and `.gym/progress.db`, so you can switch between them freely.
For UI development, run `uv run gym ui` and `npm run dev` in `web/` together (Vite proxies `/api`).

## Daily use (CLI)

| command | what it does |
|---|---|
| `uv run gym status` | progress per track and reviews due |
| `uv run gym next [track]` | a due review first, otherwise the next new exercise |
| `uv run gym watch` | re-run tests on every save (code tracks) |
| `uv run gym check` | grade the current exercise |
| `uv run gym hint` | reveal the next written hint (`--ai` asks the tutor about your code) |
| `uv run gym review` | design critique of your passing solution from Claude |
| `uv run gym show`, `gym reset`, `gym go <id>`, `gym list [track]` | |

Your work lives in `workspace/` and progress in `.gym/progress.db`. Both are git-ignored, and
`tracks/` stays pristine.

**Suggested rhythm:** about 45 minutes a day. Clear due reviews first, then one new Python or TypeScript design
exercise and one DSA exercise. Do the LangGraph track once Python 1-12 are done.

When you solve the LangGraph capstone, `gym hint --ai` / `gym review` switch to *your* tutor automatically.
The model defaults to `claude-opus-5-5`; override it with `GYM_MODEL`.

## Authoring

Modules and projects are defined per track in `tracks/<track>/track.toml`. An exercise is a folder
`tracks/<track>/NN-slug/` containing `meta.toml`, `lesson.md`, and:

- Python tracks: `exercise.py` (stub) + `solution.py` + `test_exercise.py` (pytest).
- TypeScript: `exercise.ts` (stub) + `solution.ts` + `exercise.test.ts`. Grading runs `tsc --noEmit --strict`
  (with `--erasableSyntaxOnly`, so no `enum`/`namespace`/parameter properties) and then `node --test`. Tests import
  `./exercise.ts` and put type-level checks (`// @ts-expect-error`) inside an exported, never-called function.

`meta.toml`:

```toml
title = "..."
concepts = ["..."]
hints = ["a nudge", "a bigger nudge", "nearly the answer"]   # top-level, before any [table]; 2-4, progressive

[[resources]]                  # 1-4 free, no-signup links, most useful first
title = "Python docs: dataclasses"
url = "https://docs.python.org/3/library/dataclasses.html"
note = "optional: what to read it for"

[predict]                      # one multiple-choice question; answer is 0-based
question = "..."
choices = ["...", "..."]
answer = 1
why = "..."

[followup]                     # asked after passing
question = "..."
answer = "..."
```

`uv run gym validate [track]` checks that every stub fails, every reference solution passes, and every exercise
has hints and resources. `uv run gym links [track]` checks every resource URL answers.
