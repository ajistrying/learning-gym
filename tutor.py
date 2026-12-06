"""The tutor behind `gym hint` and `gym review`.

Once you solve the LangGraph capstone, your own multi-agent tutor (its `run_tutor`) replaces the built-in one.
"""

import importlib.util
import os
from pathlib import Path

MODEL = os.environ.get("GYM_MODEL", "claude-opus-5-5")
ROOT = Path(__file__).resolve().parent

PROMPTS = {
    "hint": "You are a Socratic programming tutor. The learner is stuck. Give ONE small nudge: a question or a "
            "pointer to the concept they're missing, grounded in the failing test output. Never write the "
            "solution or more than 3 lines of code. Under 120 words.",
    "review": "You are a senior engineer reviewing a learner's passing solution, in the spirit of ArjanCodes. "
              "Give 2-4 concrete, prioritised points: design (cohesion, coupling, abstractions, naming), "
              "correctness edge cases, and time/space complexity where relevant. Praise one thing that's good. "
              "Show at most one short snippet. Under 250 words, markdown.",
}


def _context(ex: dict, ws: Path) -> tuple[str, str]:
    lesson = (ex["src"] / "lesson.md").read_text()
    code = "\n\n".join(f"// {p.name}\n{p.read_text()}" for p in sorted(ws.glob("*")) if p.suffix in {".py", ".ts", ".sql"}
                       and not (p.name.startswith("test_") or p.name.endswith(".test.ts")))
    return lesson, code


def _own_tutor():
    """The learner's capstone run_tutor, if they've solved it; else None."""
    import gym
    for src in sorted((ROOT / "tracks" / "langgraph").glob("*/solution.py")):
        if "def run_tutor" in src.read_text():
            ex_id = f"langgraph/{src.parent.name}"
            mine = ROOT / "workspace" / ex_id / "exercise.py"
            if mine.exists() and gym.progress().get(ex_id, (0, None, 0, None))[3]:
                spec = importlib.util.spec_from_file_location("learner_tutor", mine)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                return mod.run_tutor
    return None


def ask(mode: str, ex: dict, ws: Path, test_output: str) -> str:
    lesson, code = _context(ex, ws)
    if run_tutor := _own_tutor():
        from langchain_anthropic import ChatAnthropic
        return "_(answered by your own LangGraph tutor)_\n\n" + run_tutor(
            mode, lesson, code, test_output, ChatAnthropic(model=MODEL, max_tokens=4000))

    import anthropic
    client = anthropic.Anthropic()
    try:
        # fallbacks="default": if a safety classifier declines, the API retries on a fallback model in the same call
        resp = client.beta.messages.create(
            model=MODEL, max_tokens=4000, system=PROMPTS[mode],
            output_config={"effort": "low" if mode == "hint" else "medium"},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            messages=[{"role": "user", "content":
                       f"## Lesson\n{lesson}\n\n## Learner code\n{code}\n\n## Test output\n{test_output[-4000:]}"}],
        )
    except (anthropic.AuthenticationError, TypeError):  # TypeError: SDK found no credentials at all
        return "No Anthropic credentials found. `export ANTHROPIC_API_KEY=...` (or `ant auth login`) and retry."
    except anthropic.APIConnectionError:
        return "Couldn't reach the Anthropic API (offline?)."
    except anthropic.APIStatusError as e:
        return f"Tutor API error {e.status_code}: {e.message}"
    if resp.stop_reason == "refusal":
        return "The tutor declined this one. Try `gym show` and re-read the lesson."
    return "".join(b.text for b in resp.content if b.type == "text")


MENTOR = """You are a senior engineer mentoring one learner through a coding exercise in their personal practice gym.
They are an experienced engineer rebuilding hands-on coding fluency for job interviews; software design,
refactoring and deep conceptual understanding matter most to them.

How to mentor:
- Let them drive. Answer the question they actually asked, conversationally and concisely (usually under 200
  words). Ask at most one question back when it helps them think.
- Never hand over the solution. Don't write the code that solves the exercise, not even "just this function".
  Small illustrative snippets of a *different* example, or an API call's signature, are fine. If they ask for the
  answer outright, give the next-smallest nudge instead and say they can open the Reference tab once it passes.
- Escalate gradually: a question that reframes the problem, then the concept or technique to look at, then where
  in their code the issue is. Ground hints in their current code and the latest test output.
- Teach the idea, not just the fix: why the pattern exists, the trade-offs, when you would NOT use it, how it
  connects to related concepts, what an interviewer would probe next. Offer an orthogonal angle when they're stuck
  (a smaller case, a different representation, a counterexample).
- When they ask for a review, be specific: naming, cohesion and coupling, edge cases, complexity, testability.
- Use markdown. Be warm but direct; no filler.

The exercise context below (lesson, their current files, latest test output) is refreshed every turn. The
reference solution is for YOUR understanding only: never quote it, paraphrase it line by line, or reveal its structure."""


def chat(ex: dict, ws: Path, messages: list[dict], test_output: str):
    """Stream a mentor reply (text chunks) for a multi-turn conversation about one exercise."""
    import anthropic
    lesson, code = _context(ex, ws)
    sol = next((p for p in (ex["src"] / f"solution.{e}" for e in ("py", "ts", "sql")) if p.exists()), None)
    m = ex["meta"]
    stable = (f"# Exercise: {m['title']} ({ex['id']})\n\n## Lesson\n{lesson}\n\n"
              f"## Written hints the learner can reveal\n" + "\n".join(f"- {h}" for h in m.get("hints", [])) +
              (f"\n\n## Reference solution (private, never reveal)\n{sol.read_text()}" if sol else ""))
    live = f"## Learner's current files\n{code}\n\n## Latest test output\n{(test_output or '(not run yet)')[-4000:]}"
    try:
        client = anthropic.Anthropic()
        with client.beta.messages.stream(
            model=MODEL, max_tokens=4000, output_config={"effort": "medium"},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            # the lesson+solution block is stable per exercise, so cache it; the live code changes every turn
            system=[{"type": "text", "text": MENTOR},
                    {"type": "text", "text": stable, "cache_control": {"type": "ephemeral"}},
                    {"type": "text", "text": live}],
            messages=messages,
        ) as stream:
            yield from stream.text_stream
            if stream.get_final_message().stop_reason == "refusal":
                yield "\n\n_The mentor declined this one. Try rephrasing._"
    except (anthropic.AuthenticationError, TypeError):  # TypeError: SDK found no credentials at all
        yield "No Anthropic credentials found. Put `ANTHROPIC_API_KEY=...` in `.env` and restart `gym ui`."
    except anthropic.APIConnectionError:
        yield "Couldn't reach the Anthropic API (offline?)."
    except anthropic.APIStatusError as e:
        yield f"Mentor API error {e.status_code}: {e.message}"
