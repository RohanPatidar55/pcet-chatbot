"""Import verified and raw JSONL PDF chunks into the local RAG SQLite index."""
import json
import os
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent
RAG_DATA = Path(os.environ.get("RAG_DATA", BASE / "data"))
DB_PATH = Path(os.environ.get("RAG_DB", BASE.parent / "data" / "rag.sqlite3"))
VERIFIED_FILES = (
    RAG_DATA / "verified_fees.jsonl",
    RAG_DATA / "verified_admissions.jsonl",
    RAG_DATA / "verified_more.jsonl",
)
RAW_PDF = RAG_DATA / "pdf_chunks.jsonl"


def load_jsonl(path):
    records = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def import_records():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("DELETE FROM documents WHERE id LIKE 'verified:%' OR id LIKE 'pdf:%'")
    try:
        conn.execute("DELETE FROM documents_fts WHERE id LIKE 'verified:%' OR id LIKE 'pdf:%'")
    except sqlite3.OperationalError:
        pass

    imported = 0
    for path in VERIFIED_FILES:
        if not path.exists():
            continue
        for index, record in enumerate(load_jsonl(path)):
            doc_id = f"verified:{path.stem}:{record.get('source_file', '')}:{record.get('chunk', index)}:{index}"
            title = record.get("title", record.get("source_file", "Verified PCCOE document"))
            text = record["text"]
            conn.execute("INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?)",
                         (doc_id, record.get("url") or "", title, "verified_pdf",
                          record.get("chunk", index), text, record.get("verified_on", "")))
            try:
                conn.execute("INSERT INTO documents_fts(text, id) VALUES (?, ?)", (text, doc_id))
            except sqlite3.OperationalError:
                pass
            imported += 1

    if RAW_PDF.exists():
        for index, record in enumerate(load_jsonl(RAW_PDF)):
            doc_id = f"pdf:{record.get('source_file', '')}:{record.get('chunk', 0)}:{record.get('page', 0)}:{index}"
            title = record.get("title", record.get("source_file", "PCCOE PDF"))
            text = record["text"]
            conn.execute("INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?)",
                         (doc_id, record.get("url") or "", title, "pdf",
                          record.get("chunk", index), text, ""))
            try:
                conn.execute("INSERT INTO documents_fts(text, id) VALUES (?, ?)", (text, doc_id))
            except sqlite3.OperationalError:
                pass
            imported += 1

    conn.commit()
    conn.close()
    return imported


if __name__ == "__main__":
    print(f"Imported {import_records()} PDF knowledge records")
