import math
import os
import re
import sqlite3
from pathlib import Path

RAG_DB = Path(os.environ.get("RAG_DB", str(Path(__file__).resolve().parent / "data" / "rag.sqlite3")))

STOPWORDS = {
    "need", "needs", "offer", "offers", "offered", "list", "get", "want", "know", "mean", "means", "show", "find",
    "available", "provide", "what", "whats", "is", "are", "the", "of", "for", "an", "to", "in", "on", "at", "do", "does", "did", "me", "my",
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

    conn = sqlite3.connect(RAG_DB)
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
    # Rare words count more than common ones: weight = log(total docs / docs containing the word)
    total_docs = conn.execute("SELECT count(*) FROM documents").fetchone()[0]
    weights = {}
    for w in words:
        try:
            df = conn.execute("SELECT count(*) FROM documents_fts WHERE documents_fts MATCH ?", (f'"{_stem(w)}"*',)).fetchone()[0]
        except sqlite3.OperationalError:
            df = 0
        weights[w] = math.log((total_docs + 1) / (df + 1)) + 0.05
    conn.close()

    source_bonus = {"verified_pdf": 6.0, "pdf": 1.0, "webpage": 0.0}
    scored = []
    for row in rows:
        text = f"{row['title']} {row['text']}".lower()
        tokens = set(re.findall(r"[a-z0-9]+", text))
        flat = " ".join(re.findall(r"[a-z0-9]+", text))
        matched_w = sum(weights[w] for w in words if any(t.startswith(_stem(w)) for t in tokens))
        coverage = matched_w / max(sum(weights.values()), 1e-9)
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
