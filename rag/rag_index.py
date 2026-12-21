"""Build and query a local SQLite full-text index for PCCOE crawled pages/PDF text."""
import json
import os
import re
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("RAG_DATA", BASE / "data"))
DB_PATH = Path(os.environ.get("RAG_DB", BASE.parent / "data" / "rag.sqlite3"))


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


def init_db(conn):
    conn.execute("""CREATE TABLE IF NOT EXISTS documents (
        id TEXT PRIMARY KEY, source TEXT NOT NULL, title TEXT, source_type TEXT,
        chunk_index INTEGER, text TEXT NOT NULL, crawled_at TEXT
    )""")
    try:
        conn.execute("DROP TABLE IF EXISTS documents_fts")
        conn.execute("CREATE VIRTUAL TABLE documents_fts USING fts5(text, id UNINDEXED)")
    except sqlite3.OperationalError:
        pass


def build_index():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    init_db(conn)
    conn.execute("DELETE FROM documents")
    try:
        conn.execute("DELETE FROM documents_fts")
    except sqlite3.OperationalError:
        pass

    count = 0
    for path in sorted((DATA / "pages").glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        source = data.get("url", str(path))
        title = data.get("title", path.stem)
        for index, chunk in enumerate(chunks(data.get("text", ""))):
            doc_id = f"page:{path.stem}:{index}"
            conn.execute("INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?)",
                         (doc_id, source, title, "webpage", index, chunk,
                          data.get("crawled_at")))
            try:
                conn.execute("INSERT INTO documents_fts(text, id) VALUES (?, ?)", (chunk, doc_id))
            except sqlite3.OperationalError:
                pass
            count += 1

    conn.commit()
    conn.close()
    return count


STOPWORDS = {
    "what", "whats", "is", "are", "the", "of", "for", "an", "to", "in", "on", "at", "do", "does", "did", "me", "my",
    "can", "could", "you", "i", "how", "much", "many", "which", "who", "when", "where", "why", "there", "this", "that",
    "tell", "about", "please", "have", "has", "with", "and", "or", "be", "it", "its", "from", "by", "any", "give",
}
PHRASES = ((r"\bb\.?\s*tech\b", "b tech"), (r"\bm\.?\s*tech\b", "m tech"), (r"\bb\.?\s*voc\b", "b voc"))


def _terms(query):
    q = query.lower()
    phrases = []
    for pattern, phrase in PHRASES:
        if re.search(pattern, q):
            phrases.append(phrase)
            q = re.sub(pattern, " ", q)
    words = [w for w in re.findall(r"[a-z0-9]+", q) if len(w) > 1 and w not in STOPWORDS]
    return words, phrases


def _stem(w):
    return w[:-1] if len(w) > 3 and w.endswith("s") else w


def search(query, limit=5, min_coverage=0.6):
    words, phrases = _terms(query)
    if not words and not phrases:
        return []
    parts = [f'"{p}"' for p in phrases]
    parts += [f'"{_stem(w)}"*' if len(w) >= 3 else f'"{w}"' for w in words[:12]]
    fts_query = " OR ".join(parts)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute("""
            SELECT d.*, bm25(documents_fts) AS bm
            FROM documents_fts
            JOIN documents d ON d.id = documents_fts.id
            WHERE documents_fts MATCH ?
            ORDER BY bm
            LIMIT 150
        """, (fts_query,)).fetchall()
    except sqlite3.OperationalError:
        rows = []
    conn.close()

    source_bonus = {"verified_pdf": 6.0, "pdf": 1.0, "webpage": 0.0}
    scored = []
    for row in rows:
        text = f"{row['title']} {row['text']}".lower()
        tokens = set(re.findall(r"[a-z0-9]+", text))
        flat = " ".join(re.findall(r"[a-z0-9]+", text))
        matched = sum(1 for w in words if any(t.startswith(_stem(w)) for t in tokens))
        coverage = matched / max(len(words), 1)
        phrase_hits = sum(1 for p in phrases if p in flat)
        label_bonus = 0.0
        if row["source_type"] == "verified_pdf" and ": " in row["title"]:
            label = re.findall(r"[a-z0-9]+", row["title"].split(": ")[-1].lower())
            if label:
                qset = set(words) | {t for p in phrases for t in p.split()}
                label_bonus = 4 * sum(1 for t in label if t in qset) / len(label) + (3 if label[0] in qset else 0)
        score = (coverage * 10 + phrase_hits * 3 + label_bonus
                 + (-row["bm"]) * 0.3 + source_bonus.get(row["source_type"], 0.0))
        scored.append((score, coverage, dict(row)))

    scored.sort(key=lambda item: item[0], reverse=True)
    scored = [item for item in scored if item[1] >= min_coverage]
    return [dict(r, relevance=round(cov, 3)) for _, cov, r in scored[:limit]]


if __name__ == "__main__":
    print(f"Indexed {build_index()} chunks")
