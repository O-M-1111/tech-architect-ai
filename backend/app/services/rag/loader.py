"""
Reads markdown files from the configured knowledge base directory.
"""
from dataclasses import dataclass
from pathlib import Path

from app.core.config import get_settings


@dataclass
class LoadedDoc:
    doc_id: str
    doc_title: str
    source_path: str
    text: str


def _title_from(text: str, fallback: str) -> str:
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            return s[2:].strip() or fallback
    return fallback


def knowledge_dir() -> Path:
    s = get_settings()
    p = Path(s.knowledge_base_dir)
    if not p.is_absolute():
        p = (Path.cwd() / p).resolve()
    return p


def list_files() -> list[Path]:
    d = knowledge_dir()
    if not d.exists():
        return []
    return sorted([p for p in d.glob("*.md") if p.is_file()])


def load_documents() -> list[LoadedDoc]:
    out: list[LoadedDoc] = []
    for p in list_files():
        text = p.read_text(encoding="utf-8")
        doc_id = p.stem
        out.append(
            LoadedDoc(
                doc_id=doc_id,
                doc_title=_title_from(text, fallback=doc_id.replace("_", " ").title()),
                source_path=str(p),
                text=text,
            )
        )
    return out
