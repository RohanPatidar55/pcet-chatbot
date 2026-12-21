import json
import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAG_DATA = Path(os.environ.get("RAG_DATA", BASE_DIR / "data"))
DB = Path(os.environ.get("RAG_DB", BASE_DIR.parent / "data" / "rag.sqlite3"))
JSONL = RAG_DATA / "verified_admissions.jsonl"
URL = "https://www.pccoepune.com/admission-home.php"
SRC = "admission-home.php and fee structure notes"
recs = []
def add(title, text, url=URL):
    recs.append({"title": title, "source_file": SRC, "url": url, "page": 1, "chunk": len(recs) + 1, "text": text,
                 "verified_by_hand": True, "verified_on": "2026-11-29"})

add("PCCoE fee table: meaning of the asterisk (star) mark",
    "In the PCCoE first year fee structure tables, a '*' (asterisk, also called a star mark) in a fee cell means that fee is "
    "reimbursed from State/Central Government as a freeship/scholarship for SC/ST/VJNT/OBC/SBC/EWS/SEBC/PMSSS students. "
    "The student must apply on the MAHADBT portal in the stipulated time; if the student does not apply, they must pay the full "
    "fees applicable to OPEN category students. If the Government does not reimburse the fees, the student pays the difference "
    "within three weeks of receiving the information from the MAHADBT portal. Contact the scholarship section on 9890236693.")
steps = [
 ("1", "Guidance Desk", "Guidance Desk is on the 4th floor of Academic Building No. 6 (near the lift). Present the CAP Allotment Letter, Seat Acceptance Form and Acknowledgement of SC Center. Reserved category candidates collect the Scholarship Form here. Parents and students may wait in Classroom 6401CR until called."),
 ("2", "Document Verification", "Document verification is in rooms 6501CR and 6502CR. Submit the printed ERP Admission Form (if not printed, collect a printout from 6503LA), produce all original documents as per the checklist, and submit two self-attested photocopy (xerox) sets of all required documents."),
 ("3", "Fee payment and admission acceptance", "Where to pay the fees during admission: fee payment and admission acceptance is done at room 6510CR (Accounts Section)."),
 ("4", "Online seat confirmation on the DTE portal", "Online seat confirmation on the DTE portal is done at room 6504LA."),
 ("5", "ERP entry", "ERP entry is done at room 6505LA."),
 ("6", "Submission of original documents", "Submit all original documents along with one self-attested photocopy (xerox) set at the lobby near room 6504LA."),
 ("7", "ID card generation", "ID card generation is done at room 6509CR."),
 ("8", "Uniform measurement", "Uniform measurement is done at room 6515CR."),
]
for n, name, text in steps:
    add(f"PCCoE first year B.Tech CAP admission steps: step {n}, {name}",
        f"First year B.Tech CAP admission at PCCoE, step {n} of 8 ({name}). " + text)

conn = sqlite3.connect(DB)
names = [c[1] for c in conn.execute("PRAGMA table_info(documents)").fetchall()]
assert len(names) == 7 and names[0] == "id" and names[2] == "title" and names[3] == "source_type" and names[5] == "text", names
try: conn.execute("DELETE FROM documents_fts WHERE id LIKE 'verified_faq:%'")
except sqlite3.OperationalError: pass
conn.execute("DELETE FROM documents WHERE id LIKE 'verified_faq:%'")
for i, r in enumerate(recs):
    did = f"verified_faq:{i}"
    conn.execute("INSERT INTO documents VALUES (?,?,?,?,?,?,?)", (did, r["url"], r["title"], "verified_pdf", i, r["text"], r["verified_on"]))
    conn.execute("INSERT INTO documents_fts(text, id) VALUES (?, ?)", (r["text"], did))
conn.commit(); conn.close()
if JSONL:
    RAG_DATA.mkdir(parents=True, exist_ok=True)
    keep = [l for l in JSONL.open(encoding="utf-8") if '"source_file": "admission-home.php and fee structure notes"' not in l] if JSONL.exists() else []
    keep += [json.dumps(r, ensure_ascii=False) + "\n" for r in recs]
    JSONL.write_text("".join(keep), encoding="utf-8")
print(len(recs), "FAQ records added to", DB)
