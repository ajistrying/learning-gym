from exercise import eval_rpn, is_balanced


def test_balanced_examples():
    assert is_balanced("{[()]}")
    assert is_balanced("")
    assert is_balanced("a(b)c")
    assert is_balanced("()[]{}")
    assert is_balanced("def f(x): return [x, {1: (2)}]")


def test_unbalanced_examples():
    assert not is_balanced("([)]")
    assert not is_balanced("(")
    assert not is_balanced(")")
    assert not is_balanced("())(")
    assert not is_balanced("{[}")
    assert not is_balanced("]")


def test_deep_nesting():
    n = 100_000
    assert is_balanced("(" * n + ")" * n)
    assert not is_balanced("(" * n + ")" * (n - 1))


def test_rpn_examples():
    assert eval_rpn(["3", "4", "+", "2", "*"]) == 14
    assert eval_rpn(["10", "3", "-"]) == 7
    assert eval_rpn(["42"]) == 42
    assert eval_rpn(["-3", "4", "*"]) == -12


def test_rpn_division_truncates_toward_zero():
    assert eval_rpn(["7", "2", "/"]) == 3
    assert eval_rpn(["7", "-2", "/"]) == -3
    assert eval_rpn(["-7", "2", "/"]) == -3
    assert eval_rpn(["-7", "-2", "/"]) == 3
    assert eval_rpn(["1", "3", "/"]) == 0


def test_rpn_longer():
    # (5 + ((1 + 2) * 4)) - 3 = 14
    assert eval_rpn(["5", "1", "2", "+", "4", "*", "+", "3", "-"]) == 14
    # 10 * (6 / ((9 + 3) * -11)) + 17 + 5 = 10 * 0 + 22
    assert eval_rpn(["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]) == 22
