"""Rebuild the app's SQLite FTS index from crawled and verified RAG records."""
import json
import os
import re
import sqlite3
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAG_DATA = Path(os.environ.get("RAG_DATA", BASE_DIR / "data"))
RAG_DB = Path(os.environ.get("RAG_DB", BASE_DIR.parent / "data" / "rag.sqlite3"))
VERIFIED_FILES = (
    RAG_DATA / "verified_fees.jsonl",
    RAG_DATA / "verified_admissions.jsonl",
    RAG_DATA / "verified_more.jsonl",
)


def chunks(text, size=900, overlap=150):
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return
    for start in range(0, len(text), size - overlap):
        chunk = text[start:start + size].strip()
        if len(chunk) >= 80:
            yield chunk
        if start + size >= len(text):
            break


def read_jsonl(path):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                yield json.loads(line)


def normalized_title(title):
    return " ".join(str(title or "").split()).casefold()


def record_id(source_type, source_name, index, record):
    return ":".join((
        source_type,
        Path(source_name).stem,
        str(record.get("page", 0)),
        str(record.get("chunk", index)),
        str(index),
    ))


def add_document(conn, counts, doc_id, source, title, source_type,
                 chunk_index, text, crawled_at=""):
    conn.execute(
        "INSERT INTO documents (id, source, title, source_type, chunk_index, text, crawled_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (doc_id, source or "", title or "", source_type, chunk_index, text, crawled_at or ""),
    )
    conn.execute("INSERT INTO documents_fts (text, id) VALUES (?, ?)", (text, doc_id))
    counts[source_type] += 1


def build_index():
    verified_titles = {
        normalized_title(record.get("title"))
        for path in VERIFIED_FILES
        if path.exists()
        for record in read_jsonl(path)
    }

    RAG_DB.parent.mkdir(parents=True, exist_ok=True)
    for suffix in ("", "-wal", "-shm"):
        candidate = Path(f"{RAG_DB}{suffix}")
        if candidate.exists():
            candidate.unlink()

    counts = Counter()
    with sqlite3.connect(RAG_DB) as conn:
        conn.execute("""CREATE TABLE documents (
            id TEXT PRIMARY KEY, source TEXT NOT NULL, title TEXT, source_type TEXT,
            chunk_index INTEGER, text TEXT NOT NULL, crawled_at TEXT
        )""")
        conn.execute("CREATE VIRTUAL TABLE documents_fts USING fts5(text, id UNINDEXED)")

        pages_dir = RAG_DATA / "pages"
        for path in sorted(pages_dir.glob("*.json")):
            page = json.loads(path.read_text(encoding="utf-8"))
            title = page.get("title") or path.stem
            if title.startswith("PCCOE Internal Complaint"):
                continue
            for index, text in enumerate(chunks(page.get("text", ""))):
                add_document(
                    conn, counts, f"page:{path.stem}:{index}",
                    page.get("url") or "", title, "webpage", index, text,
                    page.get("crawled_at", ""),
                )

        pdf_path = RAG_DATA / "pdf_chunks.jsonl"
        for index, record in enumerate(read_jsonl(pdf_path)):
            if normalized_title(record.get("title")) in verified_titles:
                continue
            add_document(
                conn, counts, record_id("pdf", record.get("source_file", pdf_path.name), index, record),
                record.get("url") or "", record.get("title") or record.get("source_file", "PCCoE PDF"),
                "pdf", record.get("chunk", index), record["text"],
            )

        for path in VERIFIED_FILES:
            if not path.exists():
                continue
            for index, record in enumerate(read_jsonl(path)):
                add_document(
                    conn, counts, record_id("verified", path.name, index, record),
                    record.get("url") or "", record.get("title") or record.get("source_file", "Verified PCCoE record"),
                    "verified_pdf", record.get("chunk", index), record["text"],
                    record.get("verified_on", ""),
                )
        conn.commit()
    return counts


if __name__ == "__main__":
    for source_type, count in sorted(build_index().items()):
        print(f"{source_type}: {count}")
