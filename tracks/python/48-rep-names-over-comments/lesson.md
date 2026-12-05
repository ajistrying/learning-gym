# Refactoring rep: mysterious names and explaining comments → rename and extract

**The smell.** `calc(d, n, h)` with a comment block decoding what `d`, `n` and `h` are. `# skip
Saturday (5) and Sunday (6)` above `x.weekday() >= 5`. The comments are doing the job names should
do, and they've already drifted (they mention a "p3" priority the code doesn't have).

**Why it hurts.** Comments aren't executed or tested, so they rot while the code keeps changing.
Every reader has to hold a decoding table in their head (`x` is the candidate due date, `c` counts
business days so far). And a name like `calc` tells a caller nothing at the call site, where the
comment is invisible.

**The move: rename, extract variable, extract function**
For each comment, ask: "what name would make this comment unnecessary?"
1. **Rename parameters and locals** whose meaning is explained in a comment: `d` → `opened_on`,
   `n` → `business_days`. Use your editor's rename, not find/replace.
2. **Rename functions** to say what they return or answer: `calc` → `sla_due_date`,
   `f2` → `is_overdue` (`is_` for a boolean question).
3. **Extract function** for a commented block: `# skip weekends ... # skip holidays` is the
   question `is_business_day(day, holidays)`. Then the loop reads "advance until enough business
   days".
4. **Extract** a magic rule (`1 if p == "p1" else 3 if ...`) into a named function or table.
5. Delete each comment once the code says the same thing. Keep comments only for *why* (a legal
   reason, a surprising edge case), never for *what*.

## Your task (`exercise.py`)
Behaviour stays identical (the characterization tests call whichever name exists, so they pass
before and after the rename). Then:

1. Functions with exactly these signatures (parameter names checked):
   `sla_due_date(opened_on, business_days, holidays) -> date`,
   `is_business_day(day, holidays) -> bool`, `sla_business_days(priority) -> int`,
   `is_overdue(ticket, today, holidays) -> bool`.
2. `calc` and `f2` no longer exist.
3. The file contains **no** `#` comments (docstrings are fine).
4. No single-letter names anywhere in the file (variables, parameters, loop variables; `_` is allowed).
5. **New priority:** `"p0"` gets 0 business days (due the day it was opened).

## How this connects
- **27-kata-long-method**: comments labelling blocks were extraction points there too.
- **39-rep-named-constants**: `5` for Saturday is a magic number; naming it finishes the job.
- **49-rep-split-phase**: good names for each phase are what make split code readable.
