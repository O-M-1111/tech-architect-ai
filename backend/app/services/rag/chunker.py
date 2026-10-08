"""
Deterministic markdown chunker.

Strategy (in order):
    1. split by H1/H2/H3 headers into sections
    2. within a section, split by blank-line paragraphs
    3. accumulate paragraphs into ~chunk_size character chunks with overlap
"""
import hashlib
import re
from dataclasses import dataclass


_HEADER_RE = re.compile(r"^(#{1,3})\s+(.*)$", re.MULTILINE)


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    doc_title: str
    source_path: str
    heading: str | None
    text: str


def _stable_id(doc_id: str, heading: str | None, text: str, ordinal: int) -> str:
    h = hashlib.sha256()
    h.update(doc_id.encode())
    h.update(b"|")
    h.update((heading or "").encode())
    h.update(b"|")
    h.update(text.encode())
    h.update(b"|")
    h.update(str(ordinal).encode())
    return h.hexdigest()[:16]


def _split_sections(text: str) -> list[tuple[str | None, str]]:
    sections: list[tuple[str | None, str]] = []
    matches = list(_HEADER_RE.finditer(text))
    if not matches:
        return [(None, text.strip())]
    if matches[0].start() > 0:
        preamble = text[: matches[0].start()].strip()
        if preamble:
            sections.append((None, preamble))
    for i, m in enumerate(matches):
        heading = m.group(2).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        if body:
            sections.append((heading, body))
    return sections


def _split_paragraphs(body: str) -> list[str]:
    parts = [p.strip() for p in re.split(r"\n\s*\n", body)]
    return [p for p in parts if p]


def chunk_document(
    *,
    doc_id: str,
    doc_title: str,
    source_path: str,
    text: str,
    chunk_size: int,
    chunk_overlap: int,
) -> list[Chunk]:
    out: list[Chunk] = []
    ordinal = 0

    for heading, body in _split_sections(text):
        paragraphs = _split_paragraphs(body)
        buffer = ""
        for p in paragraphs:
            if not buffer:
                buffer = p
            elif len(buffer) + 2 + len(p) <= chunk_size:
                buffer = f"{buffer}\n\n{p}"
            else:
                out.append(_make_chunk(doc_id, doc_title, source_path, heading, buffer, ordinal))
                ordinal += 1
                overlap = buffer[-chunk_overlap:] if chunk_overlap > 0 else ""
                buffer = (overlap + "\n\n" + p).strip() if overlap else p
                if len(buffer) > chunk_size * 2:
                    out.append(_make_chunk(doc_id, doc_title, source_path, heading, buffer[:chunk_size], ordinal))
                    ordinal += 1
                    buffer = buffer[chunk_size - chunk_overlap:]
        if buffer.strip():
            out.append(_make_chunk(doc_id, doc_title, source_path, heading, buffer.strip(), ordinal))
            ordinal += 1

    return out


def _make_chunk(doc_id, doc_title, source_path, heading, text, ordinal) -> Chunk:
    return Chunk(
        chunk_id=_stable_id(doc_id, heading, text, ordinal),
        doc_id=doc_id,
        doc_title=doc_title,
        source_path=source_path,
        heading=heading,
        text=text,
    )
