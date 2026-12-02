# Capstone: the gym tutor

**What you're building.** The real brain behind `gym hint` and `gym review`. The CLI will import
`run_tutor` from *your* copy of this file and pass a real `ChatAnthropic` model, so it must work with
any LangChain chat model, using nothing but `invoke` and `.text`.

**The design, using every piece so far**
- A deterministic **supervisor** (stage 15, but rule-based: the mode is known, so don't pay an LLM
  to route) decides who acts next from what is already in state, and routes with `Command(goto=...)`.
- **diagnose** is stage 14's subgraph (classify + explain) behind a wrapper node. Given to you.
- **hint** and **reviewer** are specialists (stage 05) with their own prompts. Given to you.
- A **guard** (stage 12's critic, made deterministic) enforces the tutor's core rule: *a hint nudges
  with a question and never pastes a solution*. Prompts are requests; the guard is a guarantee.
  Violations: a fenced code block longer than `MAX_CODE_LINES` lines, or no question mark.
  First violation -> re-ask the hint specialist once with feedback. Still bad -> redact long blocks
  and append a question. Bounded retry, deterministic fallback.

```
               +--> diagnose --+                (hint mode)
START -> supervisor <----------+
            |  +--> hint --> guard --(retry once)--> hint
            |                  +--(final)--> supervisor
            |  +--> reviewer --------------> supervisor     (review mode)
            +--(final set)--> END
```

Supervisor rules: `hint` mode: no `diagnosis` yet -> `diagnose`; no `final` yet -> `hint`;
else `END`. `review` mode: no `final` -> `reviewer`; else `END`.

## Your task (`exercise.py`)
1. `code_blocks(text) -> list[str]`: bodies of fenced blocks (```` ```lang ... ``` ````); an
   unclosed fence runs to the end of the text. (Given.)
2. `find_violations(text) -> list[str]`: one message per block longer than `MAX_CODE_LINES` lines
   (count lines of the body with blank edges stripped), plus one if `"?"` is not in the text.
3. `redact(text) -> str`: replace each over-long fenced block (fences included) with `REDACTED`; if
   the result has no `"?"`, append `"\n\n" + FALLBACK_QUESTION`.
4. `guard(state) -> Command`: no violations -> `goto="supervisor"`, `final = draft`. Violations and
   `attempts < MAX_HINT_ATTEMPTS` -> `goto="hint"` with `feedback` listing them. Otherwise
   `goto="supervisor"` with `final = redact(draft)`.
5. `supervisor(state) -> Command` with the rules above; raise `ValueError` for an unknown mode.
6. `build_tutor(model)` wires it (node names: `supervisor`, `diagnose`, `hint`, `guard`, `reviewer`)
   and `run_tutor(mode, lesson, code, test_output, model) -> str` returns `final`.
