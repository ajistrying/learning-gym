import json
from pathlib import Path

import pytest

from exercise import Chunk, fixed_chunks, size_stats, structure_chunks

CORPUS = json.loads((Path(__file__).parent / "corpus.json").read_text())

DOC = """# Webhooks

Intro paragraph about webhooks.

## Setup

Add an endpoint.
It must use HTTPS.

```python
# this is a comment, not a heading

def handler(event):
    return 200
```

## Retries

### Backoff

Retries use exponential backoff.
"""

LONG = "# Notes\n\n" + " ".join(f"word{i:03d}" for i in range(60)) + "\n"  # one 479-char paragraph


def check_offsets(doc, chunks):
    for c in chunks:
        assert c.text == doc[c.start:c.end], f"{c.chunk_id}: text must be exactly doc[start:end]"


# ---------- fixed-size ----------

def test_fixed_windows_and_overlap():
    text = "abcdefghij"  # 10 chars
    chunks = fixed_chunks("d", text, size=4, overlap=1)
    assert [c.text for c in chunks] == ["abcd", "defg", "ghij"]
    assert [(c.start, c.end) for c in chunks] == [(0, 4), (3, 7), (6, 10)]
    assert [c.chunk_id for c in chunks] == ["d#0", "d#1", "d#2"]
    assert all(c.doc_id == "d" and c.section == "" for c in chunks)


def test_fixed_last_chunk_and_no_redundant_tail():
    chunks = fixed_chunks("d", "abcdefgh", size=4, overlap=2)
    # step 2: [0,4) [2,6) [4,8); stop once a chunk reaches the end (no [6,8) that adds nothing new)
    assert [(c.start, c.end) for c in chunks] == [(0, 4), (2, 6), (4, 8)]
    assert [(c.start, c.end) for c in fixed_chunks("d", "abcdefghi", 4, 0)] == [(0, 4), (4, 8), (8, 9)]


def test_fixed_edge_cases():
    assert fixed_chunks("d", "", 10, 2) == []
    assert [c.text for c in fixed_chunks("d", "short", 10, 2)] == ["short"]
    for size, overlap in [(0, 0), (4, 4), (4, 5), (4, -1)]:
        with pytest.raises(ValueError):
            fixed_chunks("d", "abc", size, overlap)


def test_fixed_cuts_mid_word_and_mid_code():
    """The point of the comparison: fixed windows ignore structure."""
    chunks = fixed_chunks("d", DOC, size=60, overlap=10)
    check_offsets(DOC, chunks)
    assert any("```" in c.text and c.text.count("```") == 1 for c in chunks), "some window splits the code fence"


# ---------- structure-aware ----------

def test_sections_and_packing():
    chunks = structure_chunks("wh", DOC, max_chars=200)
    check_offsets(DOC, chunks)
    assert [c.section for c in chunks] == ["Webhooks", "Webhooks > Setup", "Webhooks > Retries",
                                           "Webhooks > Retries > Backoff"]
    assert chunks[0].text == "# Webhooks\n\nIntro paragraph about webhooks."
    assert chunks[1].text.startswith("## Setup\n\nAdd an endpoint.\nIt must use HTTPS.\n\n```python")
    assert chunks[1].text.endswith("return 200\n```")
    assert chunks[2].text == "## Retries"
    assert chunks[3].text == "### Backoff\n\nRetries use exponential backoff."
    assert [c.chunk_id for c in chunks] == ["wh#0", "wh#1", "wh#2", "wh#3"]


def test_code_block_is_atomic_and_hash_inside_code_is_not_a_heading():
    chunks = structure_chunks("wh", DOC, max_chars=40)  # code block (~90 chars) is bigger than max_chars
    check_offsets(DOC, chunks)
    code = [c for c in chunks if "```" in c.text]
    assert len(code) == 1, "the fenced block must stay in one chunk"
    assert code[0].text.startswith("```python") and code[0].text.endswith("```")
    assert code[0].section == "Webhooks > Setup", "'# this is a comment' inside code must not start a section"
    assert "this is a comment" not in "".join(c.section for c in chunks)


def test_small_max_packs_less():
    chunks = structure_chunks("wh", DOC, max_chars=40)
    assert [c.text for c in chunks[:4]] == ["# Webhooks", "Intro paragraph about webhooks.", "## Setup",
                                            "Add an endpoint.\nIt must use HTTPS."]


def test_long_paragraph_splits_at_whitespace():
    chunks = structure_chunks("n", LONG, max_chars=100)
    check_offsets(LONG, chunks)
    body = chunks[1:]
    assert chunks[0].text == "# Notes"
    assert all(len(c.text) <= 100 for c in body)
    assert all(c.text.startswith("word") and c.text[-1].isdigit() for c in body), "never cut inside a word"
    assert " ".join(c.text for c in body) == LONG.split("\n\n", 1)[1].strip(), "nothing lost, nothing repeated"
    assert all(c.section == "Notes" for c in body)


def test_hard_cut_when_no_whitespace():
    doc = "x" * 25
    assert [(c.start, c.end) for c in structure_chunks("x", doc, 10)] == [(0, 10), (10, 20), (20, 25)]


def test_text_before_first_heading_has_empty_section():
    chunks = structure_chunks("p", "Preamble.\n\n# Title\n\nBody.", 500)
    assert [(c.section, c.text) for c in chunks] == [("", "Preamble."), ("Title", "# Title\n\nBody.")]


def test_corpus_invariants():
    """Every article: exact offsets, size limit (except code), and every non-blank character covered once."""
    total = 0
    for art in CORPUS:
        doc = art["body"]
        chunks = structure_chunks(art["id"], doc, max_chars=400)
        check_offsets(doc, chunks)
        total += len(chunks)
        for c in chunks:
            assert c.text == c.text.strip() and c.text, "chunks are trimmed and non-empty"
            assert len(c.text) <= 400 or c.text.startswith("```"), f"{c.chunk_id} too big ({len(c.text)})"
        covered = [0] * len(doc)
        for c in chunks:
            for i in range(c.start, c.end):
                covered[i] += 1
        assert all(covered[i] == 1 for i, ch in enumerate(doc) if not ch.isspace()), art["id"]
        assert [c.start for c in chunks] == sorted(c.start for c in chunks)
    assert total > len(CORPUS)


# ---------- stats ----------

def test_size_stats():
    mk = lambda n: Chunk("d", "d#0", "x" * n, 0, n, "")
    s = size_stats([mk(n) for n in [10, 40, 20, 30, 100]])
    assert s == {"count": 5, "min": 10, "max": 100, "mean": 40.0, "p50": 30, "p95": 100}
    s = size_stats([mk(n) for n in range(1, 21)])  # nearest rank: ceil(0.95 * 20) = 19th smallest
    assert (s["p50"], s["p95"]) == (10, 19)
    assert size_stats([]) == {"count": 0, "min": 0, "max": 0, "mean": 0.0, "p50": 0, "p95": 0}


def test_structure_chunks_are_more_uniform_than_articles():
    arts = size_stats([Chunk(a["id"], a["id"], a["body"], 0, len(a["body"]), "") for a in CORPUS])
    chunks = size_stats([c for a in CORPUS for c in structure_chunks(a["id"], a["body"], 400)])
    assert chunks["max"] < arts["max"] and chunks["count"] > arts["count"]
