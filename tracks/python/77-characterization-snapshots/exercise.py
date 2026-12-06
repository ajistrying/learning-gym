"""Pin the CURRENT behaviour of impl.render_report with characterization (snapshot) tests.

Workflow for each case: build an input, print what the legacy code produces today, read it
carefully (that review is the real work), then paste it in as the expected string. The test
compares the WHOLE output, so any change to any character fails it.

Behaviours to cover: a normal mixed report, inputs with nothing to report, how customers are
grouped and ordered, long names, refunds, pending and unusual statuses, and a negative total.

Run `gym check`: your tests must pass on impl.py AND fail on each planted variant.
"""
import textwrap

from impl import render_report


def snap(text: str) -> str:
    """Expected output written as an indented triple-quoted string: strip the indent and first newline."""
    return textwrap.dedent(text).lstrip("\n")


def test_single_paid_order():
    orders = [{"customer": "acme corp", "amount": 1234.5}]
    assert render_report(orders) == snap("""
        Sales report
        ============
        Customer                  Amount   Share
        ----------------------------------------
        Acme Corp               1,234.50  100.0%
        ----------------------------------------
        TOTAL                   1,234.50
        """)


# TODO: more snapshot tests. To see the current output of an input, run e.g.
#   uv run python -c "from impl import render_report; print(render_report([...]))"
