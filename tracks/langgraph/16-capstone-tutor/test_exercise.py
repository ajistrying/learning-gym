import inspect

import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel

from exercise import (FALLBACK_QUESTION, MAX_CODE_LINES, REDACTED, build_tutor, find_violations, redact,
                      run_tutor)
from fakes import ScriptedChatModel

LESSON = "# Reducers\nUse Annotated[list, operator.add]."
CODE = "def merge_unique(left, right):\n    raise NotImplementedError"
FAIL = "E   NotImplementedError\nFAILED test_exercise.py::test_merge_unique"
LONG = "```python\n" + "\n".join(f"line_{i} = {i}" for i in range(10)) + "\n```"
SHORT = "```python\nout = list(left or [])\n```"


def scripted(hints, review="Nice and small. Consider a set for O(1) lookups."):
    """Answers by role: diagnose -> fixed text, hint -> next item of `hints`, review -> `review`."""
    hints = list(hints)

    def respond(msgs):
        system = msgs[0].content
        if system.startswith("Explain"):
            return "The function has not been written yet."
        if "tutor" in system:
            return hints.pop(0)
        return review

    return ScriptedChatModel(respond=respond)


def roles(model):
    return ["diagnose" if c[0].content.startswith("Explain") else "hint" if "tutor" in c[0].content else "review"
            for c in model.calls]


def test_signature_is_the_cli_contract():
    assert list(inspect.signature(run_tutor).parameters) == ["mode", "lesson", "code", "test_output", "model"]


def test_find_violations():
    assert find_violations("Try iterating over `right`. What happens to duplicates?") == []
    assert find_violations(SHORT + "\nWhat is out after the loop?") == []
    assert len(find_violations(LONG + "\nDoes that help?")) == 1
    assert len(find_violations("Just add a loop.")) == 1
    assert len(find_violations(LONG)) == 2
    unclosed = "Look:\n```python\n" + "x\n" * (MAX_CODE_LINES + 2)
    assert len(find_violations(unclosed + "?")) == 1, "an unclosed fence still counts"


def test_redact():
    out = redact("Here:\n" + LONG + "\nWhy?")
    assert REDACTED in out and "line_5" not in out and out.endswith("Why?")
    assert redact(SHORT + "\nok?") == SHORT + "\nok?"
    assert redact("No question here.").endswith(FALLBACK_QUESTION)


def test_hint_happy_path():
    model = scripted(["What should happen to items of `right` already in `left`?"])
    out = run_tutor("hint", LESSON, CODE, FAIL, model)
    assert out == "What should happen to items of `right` already in `left`?"
    assert roles(model) == ["diagnose", "hint"]
    hint_prompt = model.calls[1][-1].content
    assert "merge_unique" in hint_prompt and "NotImplementedError" in hint_prompt
    assert "not been written yet" in hint_prompt, "the hint sees the diagnosis"


def test_hint_with_solution_is_re_asked_once():
    model = scripted(["Here is the answer:\n" + LONG + "\nGot it?", "Which list should you copy first?"])
    out = run_tutor("hint", LESSON, CODE, FAIL, model)
    assert out == "Which list should you copy first?"
    assert roles(model) == ["diagnose", "hint", "hint"]
    assert "rejected" in model.calls[2][-1].content, "the retry tells the model what was wrong"


def test_stubborn_model_gets_redacted():
    model = scripted(["Solution:\n" + LONG, "Solution again:\n" + LONG])
    out = run_tutor("hint", LESSON, CODE, FAIL, model)
    assert roles(model) == ["diagnose", "hint", "hint"], "re-ask exactly once"
    assert find_violations(out) == [] and "line_5" not in out and REDACTED in out


def test_review_mode():
    model = scripted([])
    out = run_tutor("review", LESSON, CODE, "1 passed", model)
    assert out.startswith("Nice and small.")
    assert roles(model) == ["review"]


def test_unknown_mode():
    with pytest.raises(ValueError):
        run_tutor("solve", LESSON, CODE, FAIL, scripted([]))


def test_graph_shape():
    nodes = set(build_tutor(scripted([])).get_graph().nodes)
    assert {"supervisor", "diagnose", "hint", "guard", "reviewer"} <= nodes


def test_works_with_any_chat_model():
    model = GenericFakeChatModel(messages=iter(["Nothing is implemented yet.", "Where would you start?"]))
    assert run_tutor("hint", LESSON, CODE, FAIL, model) == "Where would you start?"
