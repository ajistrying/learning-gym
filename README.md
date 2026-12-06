# gym

A personal learn-by-doing gym with four tracks, with software design and refactoring first:
**Python design** (ArjanCodes-style: design principles, refactoring katas, architecture patterns, design
interviews, multi-part projects), **TypeScript design** (types that make illegal states unrepresentable,
design patterns and refactoring), **DSA in Python** (boot.dev / NeetCode-style), and **LangGraph**
(CodeCrafters-style stages that build a research agent and then this gym's own tutor). A **Math** track follows
Michigan Robotics' ROB 101 (Computational Linear Algebra) and ROB 201 (Calculus for the Modern Engineer) lecture by
lecture (run `uv run gym fetch` first).

Every exercise follows the same loop:
**Learn** (short lesson) → **Predict** (one question) → **Do** → **Check** (tests, plus `tsc --strict` for TypeScript) →
**Review** (AI critique) → **Resurface** (spaced repetition: 1, 3, 7, 21, 60 days, re-solved cold).

## Setup

```bash
uv sync                      # Python 3.12 venv with langgraph, pytest, rich, typer
npm install                  # tsc + @types/node (TypeScript track) and pyright (editor type-checking); Node 22.18+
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
  The editor has real language support: TypeScript uses Monaco's built-in TS service with the grader's strict
  flags (autocomplete, hover types, parameter hints, red squiggles, cross-file imports); Python gets completions,
  hover docs and parameter hints from Jedi and type-check squiggles from Pyright, both run by the local server.
- Below the editor: test results and the **Mentor**, a chat with an engineering mentor (Claude) about the
  exercise. It sees the lesson, your current code and the latest test output on every turn; it guides with
  questions and escalating hints instead of handing over the solution, explains concepts and trade-offs, and
  reviews your code when asked. Conversations are kept per exercise in your browser. **Ask mentor** and
  **Review** in the header start one with a ready-made question. ⌘S saves (it also autosaves), ⌘↵ runs the tests.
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
| `uv run gym fetch [course]` | clone the course tracks' repos (ROB 101, ROB 201) into `library/repos/`; run again to update them |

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
minutes = 20                   # target time; the UI's interview timer shows it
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

Exercise shapes beyond "implement this":

- **Refactoring reps / legacy rescue:** the stub is working-but-smelly code. Characterization tests pin the
  behaviour (they pass on the stub); structural tests (ast checks, function length, new names exist) fail until
  the refactor is done. Usually ends with a small new requirement that the refactor makes easy.
- **Bug hunts:** the stub is plausible code with 1-3 realistic bugs; the tests fail. The lesson describes the
  symptom (a bug report), never the cause. Hints walk from "where to look" to "what's wrong".
- **Leveled interview problems:** one spec in 4 levels, each adding requirements to the same code (like timed
  industry coding assessments). Tests are grouped and ordered by level (`TestLevel1`..`TestLevel4` in pytest,
  `describe("level 1")`.. in TS), and the lesson reveals all levels, with a suggested time per level.
- **Writing tests:** the learner writes pytest tests in `exercise.py` against a provided module. `test_exercise.py`
  runs those tests against the correct implementation (must pass) and against planted mutants (each must fail).

- **Code review:** the change under review is a read-only file (`pr.py` / `pr.ts`, plus the PR description in the
  lesson). The learner writes findings in `exercise.py` / `exercise.ts` as `REVIEW = [Comment(line, severity, note)]`
  pointing at lines of the PR file; the grader matches them against planted issues by line range and minimum severity
  (all blockers required, most others, limited noise). The follow-up reveals the full issue list.
- **SQL track** (kind `sql`): the learner edits `exercise.sql`, a set of named queries (`-- name: top_customers`),
  graded by `test_exercise.py` against a seeded SQLite database (`seed.sql` or built in the test).
- **Course tracks** (`kind = "course"` in `track.toml`, e.g. `tracks/math/`): no exercise folders. Each `[[course]]`
  names a git repo (`gym fetch` clones it into `library/repos/<id>/`, git-ignored) and where things live in it; `courses.py`
  generates the items from the repo's README schedule table (`| Lecture | Topic | [Notes] | [Chapter] | YouTube |
  Assignments due |`): one item per lecture or lab, plus homework sets, recitations and projects placed where they're due.
  A lesson page embeds the YouTube video and shows the notes, textbook (at the chapter), notebooks and code from
  `library/`, with a **Mark done** button; nothing is graded and nothing comes back for review. Modules are either listed
  in `track.toml` (`[[course.module]]` with `lectures = [...]`, or `links = [...]` for a link-only module) or, by
  default, one per homework cycle. See the docstring in `courses.py` for every option.
- **Applied AI track:** code that calls Claude is graded offline against real, recorded API responses
  (`replay.py` + `fixtures/*.json`, copied from `tracks/applied-ai/_shared/replay.py`). Tests marked `live` run only
  with `GYM_LIVE=1` (real API, costs money, default model `claude-haiku-5-5`, override with `GYM_LIVE_MODEL`).

`uv run gym validate [track]` checks that every stub fails, every reference solution passes, and every exercise
has hints and resources. `uv run gym links [track]` checks every resource URL answers.
