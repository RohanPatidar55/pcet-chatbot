import json
import os
from pathlib import Path

RAG_DATA = Path(os.environ.get("RAG_DATA", Path(__file__).resolve().parent / "data"))

def inr(n):
    s = str(n)
    if len(s) <= 3: return s
    last3, rest, groups = s[-3:], s[:-3], []
    while len(rest) > 2:
        groups.insert(0, rest[-2:]); rest = rest[:-2]
    if rest: groups.insert(0, rest)
    return ",".join(groups + [last3])

def fmt(v):
    if v == "*": return "* (reimbursed by government freeship/scholarship)"
    if v is None: return "no amount listed (blank in the table)"
    return "Rs " + inr(v)

STAR = ("A '*' means the fee is reimbursed from State/Central Government as a freeship/scholarship. "
        "The student must apply on the MAHADBT portal in the stipulated time; otherwise the student pays the full fees "
        "applicable to OPEN category students.")
CAUTION = "A caution money deposit of Rs 25,000 is collected separately after confirmation of admission."

rows = []
def add(title, src, text, page=1):
    rows.append({"title": title, "source_file": src, "url": "", "page": page, "chunk": len(rows) + 1,
                 "text": text, "verified_by_hand": True, "verified_on": "2026-11-29"})

cats = ["OPEN", "SC/ST", "DT-VJ/NT/SBC with valid NCL (annual income below 8 lakh)",
        "OBC/EWS/EBC/SEBC with valid certificates (annual income below 8 lakh)", "TFWS",
        "J&K Migrant/NUET", "PMSSS", "Girls EBC/OBC/EWS/SEBC (annual income below 8 lakh)",
        "OPEN (OMS) - outside Maharashtra state student"]
tu = [167833, "*", "*", 83917, None, 24000, "*", "*", 167833]
dv = [25167, "*", 25167, 25167, 25167, None, "*", 25167, 25167]
un = [395] * 9
el = [650, 650, 650, 650, 650, 1150, 1150, 650, 1150]
ins = [701] * 9
tot = [194746, 1746, 26913, 110830, 26913, 26246, 2246, 26913, 195246]
for i, c in enumerate(cats):
    s = sum(x for x in (tu[i], dv[i], un[i], el[i], ins[i]) if isinstance(x, int))
    assert s == tot[i], (c, s, tot[i])
    star = STAR + " " if "*" in (tu[i], dv[i]) else ""
    add("First Year B.Tech Engineering fees A.Y. 2026-27, CAP round: " + c, "First-Year-ENGG-CAP-AY-2026-27.pdf",
        f"First Year B.Tech Engineering fee structure, A.Y. 2026-27, CAP round, admission category {c}. "
        f"Tuition fees: {fmt(tu[i])}. Development fees: {fmt(dv[i])}. University fees: Rs {un[i]}. "
        f"Eligibility fees: Rs {el[i]}. Amartya Shiksha Yojana insurance: Rs {ins[i]}. "
        f"Total fees payable at the time of admission: Rs {inr(tot[i])} ({tot[i]}). {star}{CAUTION}")

NOTES = ("Notes on the fee structure: College fees are paid online at learner.pceterp.in. Examination fees are charged "
         "separately as per norms at exam form filling. The fee structure applies to newly admitted students for A.Y. 2026-27 "
         "and may change as per Fees Regulatory Authority guidelines. " + STAR +
         " If the Government does not reimburse the fees, the student must pay the difference within three weeks of "
         "receiving the information from the MAHADBT portal. Students should contact the scholarship section (9890236693) "
         "about scholarships and deadlines. PWD students pay the full fees at admission and then apply on the MAHADBT portal "
         "for reimbursement. " + CAUTION)
add("First Year B.Tech Engineering fees A.Y. 2026-27: payment notes", "First-Year-ENGG-CAP-AY-2026-27.pdf", NOTES)

mc = ["OPEN", "SC/ST", "DT-VJ/NT/SBC with valid NCL (annual income below 8 lakh)",
      "OBC/EWS/EBC/SEBC with valid certificates (annual income below 8 lakh)", "TFWS",
      "Girls EBC/OBC/EWS/SEBC (annual income below 8 lakh)", "OPEN (OMS) - outside Maharashtra state student"]
mtu = [108261, "*", "*", 54131, None, "*", 108261]
mdv = [16239, "*", 16239, 16239, 16239, 16239, 16239]
mel = [650, 650, 650, 650, 650, 650, 1150]
mtot = [125779, 1279, 17518, 71649, 17518, 17518, 126279]
for i, c in enumerate(mc):
    s = sum(x for x in (mtu[i], mdv[i], 395, mel[i], 234) if isinstance(x, int))
    assert s == mtot[i], (c, s, mtot[i])
    star = STAR + " " if "*" in (mtu[i], mdv[i]) else ""
    add("First Year MCA fees A.Y. 2026-27, CAP round: " + c, "First-Year-MCA-CAP-AY-2026-27.pdf",
        f"First Year MCA fee structure, A.Y. 2026-27, CAP round, admission category {c}. "
        f"Tuition fees: {fmt(mtu[i])}. Development fees: {fmt(mdv[i])}. University fees: Rs 395. "
        f"Eligibility fees: Rs {mel[i]}. Amartya Shiksha Yojana insurance: Rs 234. "
        f"Total fees payable at the time of admission: Rs {inr(mtot[i])} ({mtot[i]}). {star}{CAUTION}")
add("First Year MCA fees A.Y. 2026-27: payment notes", "First-Year-MCA-CAP-AY-2026-27.pdf", NOTES)

SRC = "Examination-Fees-Autonomoy-26-27.pdf"
head = ("Proposed examination fees under autonomy for A.Y. 2026-27 (Ref. PCCoE/Exam/2025-26/836, dated 22/4/2026). "
        "The document proposes not to increase the exam fees and miscellaneous fees for A.Y. 2026-27. ")
prog = {"B.Tech": (60, 990, 550, 150, 1750, 3500), "M.Tech": (100, 1650, 600, 150, 2500, 5000),
        "MCA": (100, 1320, 630, 150, 2200, 4400), "B.Voc": (60, 990, 450, 150, 1650, 3300)}
for p, (a, b, c, d, t, y) in prog.items():
    assert a + b + c + d == t and 2 * t == y, p
    add(f"Examination fees A.Y. 2026-27 (proposed): {p}", SRC,
        head + f"{p} examination fees per semester: exam form and processing fee Rs {a}; exam fee Rs {b}; CAP fee Rs {c}; "
        f"statement of marks/grades Rs {d}; total Rs {t} per semester. Semester I Rs {t}, Semester II Rs {t}, "
        f"total examination fees for the academic year Rs {y}.")
add("Examination fees A.Y. 2026-27 (proposed): honors/minor, backlog and re-exam", SRC,
    head + "Exam fees for Honor/Minor courses (Semesters I, II and III), B.Tech: Rs 450 per course. For Semester IV: Rs 450 per "
    "course plus Rs 150 for statement of grades. Re-SA / Backlog / Summer examination fee per course: B.Tech Rs 450, "
    "M.Tech Rs 550, MCA Rs 550, B.Voc Rs 330.")
add("Examination fees A.Y. 2026-27 (proposed): miscellaneous fees", SRC,
    head + "Miscellaneous fees: passing certificate (final year B.Tech, M.Tech, MCA and B.Voc students) Rs 150; transcript "
    "single copy Rs 220; transcript extra copy Rs 100 per extra copy; duplicate mark sheet (lost, replacement or correction) "
    "Rs 275; duplicate hall ticket Rs 100.")

RAG_DATA.mkdir(parents=True, exist_ok=True)
with (RAG_DATA / "verified_fees.jsonl").open("w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), "chunks written to", RAG_DATA / "verified_fees.jsonl", "; all totals check out")
