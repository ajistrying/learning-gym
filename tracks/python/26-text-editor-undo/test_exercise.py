import pytest

from exercise import Editor


def state(ed: Editor) -> tuple[str, int]:
    return ed.text, ed.cursor


def test_starts_empty():
    ed = Editor()
    assert state(ed) == ("", 0)
    assert ed.undo() is False and ed.redo() is False


def test_insert_moves_cursor_and_inserts_mid_text():
    ed = Editor()
    ed.insert("hello")
    assert state(ed) == ("hello", 5)
    ed.move_left(5)
    ed.insert(">> ")
    assert state(ed) == (">> hello", 3)


def test_moves_clamp():
    ed = Editor()
    ed.insert("abc")
    ed.move_right(10)
    assert ed.cursor == 3
    ed.move_left(10)
    assert ed.cursor == 0
    ed.move_right()
    assert ed.cursor == 1


def test_delete_is_backspace_and_clamps():
    ed = Editor()
    ed.insert("abcdef")
    ed.move_left(2)
    ed.delete()
    assert state(ed) == ("abcef", 3)
    ed.delete(10)
    assert state(ed) == ("ef", 0)
    ed.delete()                                    # nothing before the cursor
    assert state(ed) == ("ef", 0)


@pytest.mark.parametrize("call", ["delete", "move_left", "move_right"])
def test_negative_counts_rejected(call):
    ed = Editor()
    ed.insert("abc")
    with pytest.raises(ValueError):
        getattr(ed, call)(-1)


def test_undo_redo_insert_uses_recorded_positions():
    ed = Editor()
    ed.insert("hello")
    ed.move_left(5)
    ed.insert("XY")
    ed.move_right(10)                              # cursor elsewhere when undoing
    assert ed.undo() is True
    assert state(ed) == ("hello", 0)               # cursor back where the insert started
    assert ed.undo() is True
    assert state(ed) == ("", 0)
    assert ed.undo() is False
    assert ed.redo() is True
    assert state(ed) == ("hello", 5)
    assert ed.redo() is True
    assert state(ed) == ("XYhello", 2)
    assert ed.redo() is False


def test_undo_redo_delete():
    ed = Editor()
    ed.insert("abcd")
    ed.delete(2)
    assert state(ed) == ("ab", 2)
    ed.move_left(2)
    assert ed.undo()
    assert state(ed) == ("abcd", 4)                # text restored, cursor after it
    assert ed.redo()
    assert state(ed) == ("ab", 2)


def test_cursor_moves_are_not_undo_steps():
    ed = Editor()
    ed.insert("abc")
    ed.move_left(2)
    ed.move_right(1)
    assert ed.undo()
    assert state(ed) == ("", 0)
    assert ed.undo() is False


def test_new_edit_clears_redo():
    ed = Editor()
    ed.insert("abc")
    ed.insert("def")
    ed.undo()
    ed.insert("X")
    assert ed.redo() is False
    assert state(ed) == ("abcX", 4)
    ed.undo()
    ed.delete()
    assert ed.redo() is False
    assert ed.text == "ab"


def test_noop_edits_record_nothing_and_keep_redo():
    ed = Editor()
    ed.insert("abc")
    ed.undo()
    ed.insert("")
    ed.delete()                                    # cursor at 0: removes nothing
    ed.delete(0)
    assert ed.redo() is True
    assert ed.text == "abc"
    ed.undo()
    assert ed.undo() is False


def test_typing_run_is_one_undo_step():
    ed = Editor()
    for ch in "hello":
        ed.insert(ch)
    ed.insert(" ")
    assert ed.text == "hello "
    assert ed.undo()
    assert state(ed) == ("", 0)
    assert ed.redo()
    assert state(ed) == ("hello ", 6)


def test_multi_char_insert_never_merges():
    ed = Editor()
    ed.insert("a")
    ed.insert("b")
    ed.insert("cd")                                # own step
    ed.insert("e")                                 # starts a new run
    ed.insert("f")
    ed.undo()
    assert ed.text == "abcd"
    ed.undo()
    assert ed.text == "ab"
    ed.undo()
    assert ed.text == ""

    ed = Editor()
    ed.insert("xy")
    ed.insert("z")                                 # a single char after a paste is a new step
    ed.undo()
    assert ed.text == "xy"


def test_any_move_breaks_the_run_even_without_moving():
    ed = Editor()
    ed.insert("a")
    ed.insert("b")
    ed.move_right()                                # already at the end: cursor unchanged
    ed.insert("c")
    ed.undo()
    assert ed.text == "ab"


def test_delete_breaks_the_run():
    ed = Editor()
    ed.insert("a")
    ed.insert("b")
    ed.delete()
    ed.insert("c")
    ed.insert("d")
    ed.undo()
    assert ed.text == "a"
    ed.undo()
    assert ed.text == "ab"


def test_undo_and_redo_break_the_run():
    ed = Editor()
    ed.insert("a")
    ed.insert("b")
    ed.undo()
    ed.redo()
    ed.insert("c")                                 # not merged into the redone "ab"
    ed.undo()
    assert ed.text == "ab"
    ed.insert("x")
    ed.undo()
    ed.insert("y")                                 # new run after an undo
    ed.insert("z")
    ed.undo()
    assert ed.text == "ab"
