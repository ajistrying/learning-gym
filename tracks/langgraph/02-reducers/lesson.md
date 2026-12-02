# Reducers: how updates are merged

**Why this exists.** In stage 01 a node's update simply *overwrote* each key. That breaks down twice:
when you want to **accumulate** (a log, a list of messages, a running total), and when **two nodes run
in the same step** and both write the same key. LangGraph needs to know how to combine values.

**First principles**
- Each state key has a **reducer**: `reducer(current_value, update) -> new_value`.
- The default reducer is "replace". If two parallel nodes write a replace-only key in the same step,
  LangGraph raises `InvalidUpdateError`: it refuses to guess.
- Attach a reducer with `typing.Annotated`:

```python
class State(TypedDict):
    log: Annotated[list[str], operator.add]   # [a] + [b] -> [a, b]
    total: Annotated[int, operator.add]       # 1 + 2 -> 3
    tags: Annotated[list[str], merge_unique]  # your own function
```

- Any two-argument function works as a reducer. It must not mutate its inputs; return a new value.
- The input you pass to `invoke` is also applied through the reducers (it is just the first update).

**Fan-out / fan-in.** Two edges out of `START` make both nodes run in the *same* step (in parallel).
An edge from each into `join` makes `join` wait for both:

```
          +-> spell_check --+
START ----+                 +--> join -> END
          +-> word_stats  --+
```

Both branches append to `log`, add to `total`, and contribute `tags`. Reducers make the merge
well-defined.

## Your task (`exercise.py`)
1. `merge_unique(left, right)`: return a new list with the items of `left`, then the items of `right`
   that are not already present, preserving first-seen order. `None` counts as an empty list. Do not
   mutate either argument.
2. Fill in `State` with reducers: `text: str` (replace), `log: list[str]` (concatenate),
   `total: int` (sum), `tags: list[str]` (`merge_unique`).
3. Nodes (already wired for you to read the spec, bodies are TODO):
   - `spell_check`: `{"log": ["spell_check"], "total": 1, "tags": ["checked"]}` plus the tag `"typo"`
     if the text contains `"teh"`.
   - `word_stats`: `{"log": ["word_stats"], "total": <number of words>, "tags": ["checked", "stats"]}`.
   - `join`: `{"log": ["join"]}`.
4. `build_graph()`: the fan-out / fan-in graph above, compiled.

Expected: `invoke({"text": "teh cat sat", "log": [], "total": 0, "tags": []})` gives `total == 4`,
`log` ending with `"join"` and containing both branch names, and `tags == ["checked", ...]` with no
duplicates.
