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
    if ex["kind"] == "linux":
        code = "(Linux mission: the learner works in a shell; no code file.)"
    else:
        code = "\n\n".join(f"# {p.name}\n{p.read_text()}" for p in sorted(ws.glob("*.py"))
                           if not p.name.startswith("test_"))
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
