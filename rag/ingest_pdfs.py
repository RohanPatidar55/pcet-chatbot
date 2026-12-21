import json
import os
import re
from pathlib import Path

from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent
RAG_DATA = Path(os.environ.get("RAG_DATA", BASE_DIR / "data"))
OCR_DIR = RAG_DATA / "pdfs_ocr"
PDF_DIR = OCR_DIR if list(OCR_DIR.glob("*.pdf")) else RAG_DATA / "pdfs"
OUT = RAG_DATA / "pdf_chunks.jsonl"
MAX_WORDS = 220
OVERLAP_WORDS = 40
MIN_PAGE_CHARS = 40

SOURCE_URLS = {
    "pcet-brochure-2026": "https://www.pccoepune.com/pdf/pcet-brochure-2026.pdf",
    "mandatory-disclosure": "https://www.pccoepune.com/pdf/mandatory-disclosure.pdf",
    "PCCOE-SDP-Executive-Summary": "https://www.pccoepune.com/pdf/PCCOE-SDP-Executive-Summary.pdf",
}


def base_name(path):
    return re.sub(r"_[0-9a-f]{10}$", "", path.stem)


def pretty_title(name):
    return re.sub(r"[-_]+", " ", name).strip()


def split_words(text):
    words = text.split()
    step = MAX_WORDS - OVERLAP_WORDS
    for start in range(0, max(len(words), 1), step):
        piece = words[start:start + MAX_WORDS]
        if piece:
            yield " ".join(piece)
        if start + MAX_WORDS >= len(words):
            break


def main():
    total = 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as out:
        for pdf in sorted(PDF_DIR.glob("*.pdf")):
            name = base_name(pdf)
            try:
                reader = PdfReader(str(pdf))
            except Exception as e:
                print("skip", pdf.name, e)
                continue
            kept = 0
            for page_no, page in enumerate(reader.pages, start=1):
                try:
                    text = page.extract_text() or ""
                except Exception:
                    continue
                text = re.sub(r"[ \t]+", " ", text).strip()
                if len(text) < MIN_PAGE_CHARS:
                    continue
                for i, chunk in enumerate(split_words(text), start=1):
                    out.write(json.dumps({
                        "title": f"{pretty_title(name)} (page {page_no})",
                        "source_file": pdf.name,
                        "url": SOURCE_URLS.get(name, ""),
                        "page": page_no,
                        "chunk": i,
                        "text": chunk,
                    }, ensure_ascii=False) + "\n")
                    kept += 1
            print(f"{pdf.name}: {kept} chunks")
            total += kept
    print(f"done: {total} chunks -> {OUT}")


if __name__ == "__main__":
    main()
