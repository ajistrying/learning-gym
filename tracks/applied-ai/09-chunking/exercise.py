from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    doc_id: str
    chunk_id: str  # f"{doc_id}#{i}", i counting from 0 within the document
    text: str      # always exactly doc[start:end]
    start: int
    end: int
    section: str   # heading path like "Billing > Refunds"; "" before the first heading


def fixed_chunks(doc_id: str, text: str, size: int, overlap: int) -> list[Chunk]:
    """Windows of `size` characters, each starting `size - overlap` after the previous one."""
    raise NotImplementedError


def structure_chunks(doc_id: str, text: str, max_chars: int) -> list[Chunk]:
    """Markdown-aware chunks: never cross a heading, never split a code fence, pack blocks up to max_chars."""
    raise NotImplementedError


def size_stats(chunks: list[Chunk]) -> dict:
    """{"count", "min", "max", "mean", "p50", "p95"} of len(chunk.text); nearest-rank percentiles."""
    raise NotImplementedError
