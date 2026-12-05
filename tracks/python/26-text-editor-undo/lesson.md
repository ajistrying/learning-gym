# Design interview: text editor with undo/redo

## The prompt
> "Implement the buffer behind a simple text editor: insert, backspace, cursor movement, and
> unlimited undo and redo."

The interviewer is looking for the **command pattern**: every edit is an object that knows how to
apply and revert itself, and history is two stacks of those objects.

## Clarify first
- *What's the delete operation?* Backspace: remove up to `n` characters **before** the cursor.
- *Are cursor moves undoable?* No. Only edits are. But undo/redo put the cursor back sensibly.
- *Where does the cursor go on undo?* Undoing an insert puts it where the insert started. Undoing a
  delete puts it back after the restored text (where it was before the delete). Redo leaves it
  exactly as the original edit did. This uses the positions recorded with the edit, not wherever
  the cursor is now.
- *What happens to redo after a new edit?* It's cleared.
- *Does every keystroke become its own undo step?* No: consecutive typing merges (rule below).
- *Out-of-range moves?* Clamp to the text, no error.

## Design sketch
```
Editor: text, cursor
  insert/delete ──► build an Edit ──► edit.apply(editor) ──► push on undo, clear redo
  undo: pop undo ──► edit.revert(editor) ──► push on redo
  redo: pop redo ──► edit.apply(editor)  ──► push on undo

Edit (Protocol): apply(editor), revert(editor)
  ├── Insert(pos, text)   revert = remove text at pos
  └── Delete(pos, text)   remembers the removed text, revert = put it back
```
- Each edit records its **position and text**, so it's invertible on its own.
- Merging a typing run is just extending the `text` of the `Insert` on top of the undo stack.
- `str` slicing is O(n) per edit; fine here. Real editors use a gap buffer, rope or piece table.

## Your task (`exercise.py`)
`Editor()` starts empty with the cursor at 0.
1. `text: str` and `cursor: int` are readable (attributes or properties).
2. `insert(s: str) -> None`: insert at the cursor; the cursor moves to just after `s`.
3. `delete(n: int = 1) -> None`: remove up to `n` characters before the cursor (fewer if the cursor
   is closer to 0); the cursor moves back by the number removed.
4. `move_left(n: int = 1)` / `move_right(n: int = 1) -> None`: move the cursor, clamped to
   `0..len(text)`.
5. `delete`, `move_left` and `move_right` raise `ValueError` for negative `n`.
6. `undo() -> bool` / `redo() -> bool`: revert / re-apply one step and return `True`; with nothing
   to undo / redo, return `False` and change nothing. Cursor rules as in *Clarify first*.
7. Any edit that changes the text clears the redo history. `insert("")` and a `delete` that removes
   nothing are complete no-ops: nothing is recorded and redo history is kept.
8. **Typing runs.** A single-character insert **extends the previous undo step** when the previous
   call to the editor was also a single-character insert (that changed the text). Any other call in
   between (a multi-character insert, a delete that removed something, any `move_left`/`move_right`
   even if the cursor didn't move, `undo`, `redo`) ends the run. A multi-character insert is always
   its own step. Undoing a run removes all of it. Calls that change nothing (`insert("")`, a
   `backspace` at the start) record no step and don't end the run.

## Follow-ups an interviewer asks
- **Huge files.** Swap `str` for a rope or piece table so an edit is O(log n), not O(n).
- **Memory cap.** Bound the undo stack (`deque(maxlen=...)`) or coalesce older steps.
- **Collaboration.** Two users editing at once: commands must be transformed against each other
  (operational transformation) or replaced by CRDTs.
- **Undo tree.** Instead of discarding redo on a new edit, keep branches (like Vim's undo tree).
