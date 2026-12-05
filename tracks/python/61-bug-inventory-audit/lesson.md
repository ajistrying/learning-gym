# Bug hunt: the audit that agrees with everything

## The bug report
> **WMS-77 (P1): nightly audit never finds discrepancies; purge job crashes**
>
> The audit job does `snap = inventory.snapshot()` at midnight, keeps processing shipments, and at 6am
> compares `snap` with the live inventory using `diff(...)`.
>
> - The audit has reported **zero changes for three weeks**, although the warehouse shipped thousands of
>   units. Adding stock at a *new* location does show up, oddly.
> - When an audit failed last Tuesday, ops called `restore(snap)`, then (after fixing the data) ran more
>   shipments and restored from the same `snap` again. The second restore did not bring back the
>   midnight numbers.
> - The weekly `purge_empty()` job, which drops locations with 0 units and SKUs with no stock left,
>   crashes with `RuntimeError: dictionary changed size during iteration` whenever there is something
>   to purge.
>
> **Repro:**
> ```python
> from exercise import Inventory, diff
> inv = Inventory(); inv.receive("bolt", "A1", 100)
> snap = inv.snapshot()
> inv.ship("bolt", "A1", 25)
> snap["bolt"]["A1"]          # expected 100
> diff(snap, inv.snapshot())  # expected {('bolt', 'A1'): -25}
> ```
>
> **Expected:** a snapshot is fully independent of the live inventory, in both directions and however
> many times it's restored from. `purge_empty()` removes empty locations and empty SKUs and returns the
> purged SKUs, sorted.

## Your task
Fix `exercise.py` so `test_exercise.py` passes. Keep the change small and the public API unchanged. Two
tests already pass; keep them passing.

Explain the "new location shows up, but shipped quantities don't" detail before you fix anything. It
pins down exactly how much of the data is shared.
