import inspect

import pytest

import exercise

ARTICLE = {"id": 42, "title": "Rates <up>", "body": "Fish & chips cost more."}
FOOTER = "(c) Acme Media. Reply STOP to unsubscribe."
HTML = "<h1>Rates &lt;up&gt;</h1>\n<p>Fish &amp; chips cost more.</p>"
PLAIN = "Rates <up>\n\nFish & chips cost more."
PIXEL = '<img src="/px.gif?a=42">'

# ---- characterization: every existing variant renders exactly as before ----

@pytest.mark.parametrize("variant,expected", [
    ("plain", PLAIN),
    ("html", HTML),
    ("html+footer", f"{HTML}\n{FOOTER}"),
    ("html+footer+tracking", f"{HTML}\n{FOOTER}\n{PIXEL}"),
    ("plain+footer", f"{PLAIN}\n{FOOTER}"),
])
def test_existing_variants(variant, expected):
    assert exercise.export(ARTICLE, variant) == expected


def test_unknown_format_raises_key_error():
    with pytest.raises(KeyError):
        exercise.export(ARTICLE, "pdf")


# ---- structure: composition, not a class per combination ----

def test_no_class_inherits_from_another_class_in_this_module():
    own = {c for _, c in inspect.getmembers(exercise, inspect.isclass) if c.__module__ == exercise.__name__}
    inheriting = sorted(c.__name__ for c in own if any(base in own for base in c.__mro__[1:]))
    assert not inheriting, f"still inheriting behaviour: {inheriting}"


def test_exporter_is_composed_from_parts():
    exporter = exercise.Exporter(exercise.FORMATS["html"], (exercise.EXTRAS["footer"],))
    assert exporter.render(ARTICLE) == f"{HTML}\n{FOOTER}"
    assert exercise.Exporter(exercise.FORMATS["plain"]).render(ARTICLE) == PLAIN


def test_extras_apply_in_order_and_accept_any_callable():
    shout = lambda text, article: text.upper()   # noqa: E731
    exporter = exercise.Exporter(exercise.FORMATS["plain"], (exercise.EXTRAS["footer"], shout))
    assert exporter.render(ARTICLE) == f"{PLAIN}\n{FOOTER}".upper()


def test_combinations_nobody_wrote_a_class_for():
    assert exercise.export(ARTICLE, "html+tracking") == f"{HTML}\n{PIXEL}"
    assert exercise.export(ARTICLE, "plain+footer+tracking") == f"{PLAIN}\n{FOOTER}\n{PIXEL}"


# ---- new requirement: a "draft" extra that works with every variant ----

@pytest.mark.parametrize("variant,base", [
    ("plain+draft", PLAIN),
    ("html+draft", HTML),
    ("html+footer+draft", f"{HTML}\n{FOOTER}"),
])
def test_draft_banner(variant, base):
    assert exercise.export(ARTICLE, variant) == "[DRAFT] " + base
