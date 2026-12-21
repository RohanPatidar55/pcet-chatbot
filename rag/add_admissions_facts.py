import json, sqlite3, sys
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAG_DATA = Path(os.environ.get("RAG_DATA", BASE_DIR / "data"))
DB = os.environ.get("RAG_DB", str(BASE_DIR.parent / "data" / "rag.sqlite3"))
URL = "https://www.pccoepune.com/admission-home.php"
SRC = "admission-home.php (U.G. programmes table, hostel, documents, steps)"
rows = []
def add(title, text):
    rows.append({"title": title, "source_file": SRC, "url": URL, "page": 1, "chunk": len(rows) + 1, "text": text,
                 "verified_by_hand": True, "verified_on": "2026-11-29"})

# name, choice code, intake, CAP, IL, NRI, foreign/OCI/PIO, CIWGC, TFWS, EWS, J&K, PMSSS
ug = [
 ("Civil Engineering", "617519110", 60, 48, 9, 3, 6, 3, 3, 6, 1, 5),
 ("Computer Engineering", "617524510", 240, 192, 36, 12, 24, 12, 12, 24, 1, 5),
 ("Information Technology", "617524610", 120, 96, 18, 6, 12, 6, 6, 12, 1, 5),
 ("Electronics and Telecommunication Engineering", "617537210", 180, 144, 27, 9, 18, 9, 9, 18, 1, 5),
 ("Mechanical Engineering", "617561210", 180, 144, 27, 9, 18, 9, 9, 18, 1, 5),
 ("Computer Engineering (Regional Language)", "617524590L", 60, 48, 12, 0, 0, 0, 3, 6, 1, 0),
 ("Computer Science and Engineering (Artificial Intelligence and Machine Learning)", "617591110", 120, 96, 18, 6, 12, 6, 6, 12, 1, 0),
 ("Electronics Engineering (VLSI Design and Technology)", "617537810", 60, 48, 9, 3, 0, 0, 3, 6, 1, 0),
 ("Civil Engineering (Regional Language)", "617519190L", 30, 24, 6, 0, 0, 0, 2, 3, 1, 0),
]
totals = (1050, 840, 162, 48, 90, 45, 53, 105, 9, 25)
cols = list(zip(*[r[2:] for r in ug]))
assert tuple(sum(c) for c in cols) == totals, [sum(c) for c in cols]
for n, code, intake, cap, il, nri, fn, ci, tf, ew, jk, pm in ug:
    assert cap == round(intake * 0.8), n
    add(f"PCCoE U.G. B.Tech seat matrix: {n}",
        f"U.G. Engineering (B.Tech) seats at PCCoE (DTE code 6175), programme {n}, choice code {code}. "
        f"Sanctioned intake (total seats): {intake}. CAP seats: {cap}. Institute level seats: {il}. NRI seats: {nri}. "
        f"Over and above seats: Foreign National/OCI/PIO {fn}, CIWGC {ci}, TFWS {tf}, EWS {ew}, J&K {jk}, PMSSS {pm}.")
add("PCCoE U.G. B.Tech seat matrix: total seats of all branches",
    "Total U.G. Engineering (B.Tech) seats at PCCoE across all 9 programmes: sanctioned intake 1050, CAP seats 840, "
    "institute level seats 162, NRI seats 48, over and above seats: Foreign National/OCI/PIO 90, CIWGC 45, TFWS 53, EWS 105, "
    "J&K 9, PMSSS 25. Programmes: " + "; ".join(f"{r[0]} ({r[2]})" for r in ug) + ".")

mt = [("Mechanical Engineering - Design", "0617590410"), ("Computational Mechanics (Mechanical Engineering)", "0617559610"),
      ("Electronics and Telecommunication Engineering - VLSI and Embedded Systems", "0617534110"),
      ("Computer Engineering", "0617524510"), ("Artificial Intelligence and Data Science", "0617594310"),
      ("Construction Management (Civil Engineering)", "0617521010")]
add("PCCoE M.Tech programmes and intake",
    "P.G. Engineering (M.Tech) at PCCoE is a full-time two-year programme (DTE code 6175). Intake is 18 seats in each of "
    "6 programmes (108 total): " + "; ".join(f"{n} (choice code {c})" for n, c in mt) + ".")

add("PCCoE hostel information (first year)",
    "Hostel information for first year at PCCoE. Boys hostel capacity: 300 (first year). Girls hostel capacity: 150 (first year). "
    "Allotment is first-come, first-served. Hostel admission is valid for one academic year; later allotments are merit based. "
    "Each room has a maximum of 3 students. Facilities: air-conditioned rooms, 24x7 electricity and water, high-speed Wi-Fi, "
    "solar hot water with geysers as backup, gymnasium and common recreation areas, doctor on call, daily newspaper, housekeeping. "
    "Mess fees include tea, breakfast, lunch and dinner. Contacts: New Boys Hostel 020-2760 0142; Girls Hostel 020-2760 0146. "
    "The admissions page does not state the hostel fee amount.")

docs = ["ERP Admission Form", "Allotment Letter", "Seat Acceptance Form", "Acknowledgement of SC Center",
 "MHT-CET 2026 Score Card / JEE (Main 2026) Score Card", "Statement of Marks / Certificate - S.S.C. (10th)",
 "Statement of Marks / Certificate - H.S.C. (12th)", "Leaving Certificate / Transfer Certificate",
 "Migration / Equivalent Certificate (if applicable)",
 "Nationality / Birth Certificate / LC indicating Indian nationality / attested passport photocopy",
 "Domicile / Birth Certificate / LC indicating place of birth in Maharashtra (for Maharashtra students)",
 "Caste Certificate (if applicable)", "Caste Validity Certificate (if applicable)",
 "Non-Creamy Layer Certificate valid up to 31 March 2027 (if applicable)",
 "Certificates in Proforma A, B, C, D, E, G, J, K, L, M, O, U, V (if applicable)",
 "Income Certificate of FY 2025-26 (for TFWS and reserved category candidates)", "Gap Certificate (if applicable)",
 "Aadhar Card photocopy", "PAN Card photocopy (if available)", "APPAR ID (xerox copy)",
 "Aadhar-seeded bank account (xerox copy)", "Any other relevant document"]
assert len(docs) == 22
add("PCCoE first year B.Tech admission: documents required",
    "Documents required at the time of first year B.Tech admission at PCCoE: all original certificates (hard copy and scan copy), "
    "two sets of self-attested xerox copies of all documents, and one passport size photograph. The list: "
    + "; ".join(f"{i}. {d}" for i, d in enumerate(docs, 1)) + ".")
add("PCCoE first year B.Tech CAP admission: steps",
    "First year B.Tech CAP admission steps at PCCoE (college code 6175). Before reporting: complete seat acceptance (Freeze/Betterment) "
    "through the CET login, then fill the ERP Admission Form at learner.pceterp.in/pre-admission and take a printout. At the college: "
    "1. Guidance Desk, 4th floor, Academic Building No. 6 (present CAP allotment letter, seat acceptance form, SC center acknowledgement; "
    "reserved category students collect the scholarship form). 2. Document verification (rooms 6501CR/6502CR): printed admission form, "
    "originals, two self-attested photocopy sets. 3. Fee payment and admission acceptance (6510CR, Accounts Section). "
    "4. Online seat confirmation on the DTE portal (6504LA). 5. ERP entry (6505LA). 6. Submission of original documents with one "
    "self-attested photocopy set (lobby near 6504LA). 7. ID card generation (6509CR). 8. Uniform measurement (6515CR).")

RAG_DATA.mkdir(parents=True, exist_ok=True)
with (RAG_DATA / "verified_admissions.jsonl").open("w", encoding="utf-8") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")

conn = sqlite3.connect(DB)
names = [c[1] for c in conn.execute("PRAGMA table_info(documents)").fetchall()]
assert len(names) == 7 and names[0] == "id" and names[2] == "title" and names[3] == "source_type" and names[5] == "text", names
try: conn.execute("DELETE FROM documents_fts WHERE id LIKE 'verified_admissions:%'")
except sqlite3.OperationalError: pass
conn.execute("DELETE FROM documents WHERE id LIKE 'verified_admissions:%'")
for i, r in enumerate(rows):
    did = f"verified_admissions:{i}"
    conn.execute("INSERT INTO documents VALUES (?,?,?,?,?,?,?)", (did, r["url"], r["title"], "verified_pdf", i, r["text"], r["verified_on"]))
    conn.execute("INSERT INTO documents_fts(text, id) VALUES (?, ?)", (r["text"], did))
conn.commit(); conn.close()
print(len(rows), "admission fact chunks added; seat totals check out")
