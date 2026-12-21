import json, os, sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAG_DATA = Path(os.environ.get("RAG_DATA", BASE_DIR / "data"))
DB = os.environ.get("RAG_DB", str(BASE_DIR.parent / "data" / "rag.sqlite3"))
DATA = str(RAG_DATA)
BROCHURE = "https://www.pccoepune.com/pdf/pcet-brochure-2026.pdf"
recs = []

def inr(n):
    s = str(n)
    if len(s) <= 3: return s
    last3, rest, groups = s[-3:], s[:-3], []
    while len(rest) > 2:
        groups.insert(0, rest[-2:]); rest = rest[:-2]
    if rest: groups.insert(0, rest)
    return ",".join(groups + [last3])

def rs(n): return f"Rs {inr(n)} ({n})"

def fmt(v):
    if v == "*": return "* (reimbursed by government freeship/scholarship)"
    if v is None: return "no amount listed (blank in the table)"
    return "Rs " + inr(v)

def add(title, text, source, url=""):
    recs.append({"title": title, "source_file": source, "url": url, "page": 1, "chunk": len(recs) + 1,
                 "text": text, "verified_by_hand": True, "verified_on": "2026-11-29"})

STAR = ("A '*' (asterisk or star) means the fee is reimbursed from State/Central Government as a freeship/scholarship; the student "
        "must apply on the MAHADBT portal in the stipulated time, otherwise the student pays the full fees applicable to OPEN category students.")
CAUTION = "A caution money deposit of Rs 25,000 is collected separately after confirmation of admission."

# ---------------- Institute Level (IL) admission fees, A.Y. 2026-27 ----------------
il_names = ["Mechanical Engineering", "Electronics and Telecommunication Engineering", "Computer Engineering", "Information Technology",
            "Civil Engineering", "Computer Science and Engineering (Artificial Intelligence and Machine Learning)",
            "Computer Engineering (Regional Language)", "Electronics Engineering (VLSI Design and Technology)",
            "Civil Engineering (Regional Language)", "MCA"]
il_tu = [335666, 335666, 503499, 503499, 335666, 503499, 503499, 335666, 335666, 216522]
il_df = [50334, 50334, 75501, 75501, 50334, 75501, 75501, 50334, 50334, 32478]
il_mult = [2, 2, 3, 3, 2, 3, 3, 2, 2, 2]
il_ins = [701] * 9 + [234]
il_mh = [387746, 387746, 580746, 580746, 387746, 580746, 580746, 387746, 387746, 250279]
il_ot = [388246, 388246, 581246, 581246, 388246, 581246, 581246, 388246, 388246, 250779]
for i, n in enumerate(il_names):
    assert il_tu[i] + il_df[i] + 395 + 650 + il_ins[i] == il_mh[i], n
    assert il_mh[i] + 500 == il_ot[i], n
    prog = "First Year MCA" if n == "MCA" else "First Year B.Tech"
    add(f"Institute Level admission fees A.Y. 2026-27: {n}",
        f"Institute Level (IL) admission fee structure for {prog}, A.Y. 2026-27, programme {n}. The fee is {il_mult[i]} times the approved "
        f"tuition and development fees (TF and DF). Tuition fees: Rs {inr(il_tu[i])}. Development fees: Rs {inr(il_df[i])}. University fees: Rs 395. "
        f"Eligibility fee: Rs 650 for Maharashtra state students (Rs 1,150 for other state students). National insurance fee "
        f"(Amartya Shiksha Yojana and student accident insurance): Rs {il_ins[i]}. Total fees for Maharashtra state students: {rs(il_mh[i])}. "
        f"Total fees for other state students: {rs(il_ot[i])}. {CAUTION} Pay fees online at learner.pceterp.in. Examination fees apply as per "
        f"norms at exam form filling. Per FRA Notice No. 1058/2025 dated 31/07/2025.", "First-Year-IL-AY-2026-27.pdf")

# ---------------- Hostel fee 2026-27 (listed with the IL fee structure) ----------------
hostel = [("Boys hostel, New Building", 110000, 55000, 165000), ("Girls hostel", 100000, 55000, 155000),
          ("Nirman Group hostel, Ravet", 90000, 55000, 145000), ("Hostel Building, Ravet", 85000, 55000, 140000)]
for n, f, m, t in hostel: assert f + m == t, n
add("PCCoE hostel fee A.Y. 2026-27: boys, girls and Ravet hostels",
    "Hostel fee for A.Y. 2026-27 as printed in the PCCoE fee structure document. " +
    "; ".join(f"{n}: hostel fee {rs(f)} plus mess fee {rs(m)}, total {rs(t)}" for n, f, m, t in hostel) +
    ". Hostel fees can be paid online at learner.pceterp.in, or by demand draft in favour of 'Pimpri Chinchwad College of Engg. (Hostel)' "
    "payable at Pune. Hostel and mess are optional facilities. This replaces the older estimate in the 2025-26 Mandatory Disclosure "
    "(boys Rs 1,50,000 and girls Rs 1,40,000 for lodging plus boarding).", "First-Year-IL-AY-2026-27.pdf")

# ---------------- Direct Second Year engineering fees ----------------
dcats = ["OPEN", "SC/ST", "DT-VJ/NT/SBC with valid NCL (annual income below 8 lakh)",
         "OBC/EWS/EBC/SEBC with valid certificates (annual income below 8 lakh)",
         "Girls EBC/OBC/EWS/SEBC (annual income below 8 lakh)", "OPEN (OMS) - outside Maharashtra state student"]
d_tu = [153044, "*", "*", 76522, "*", 153044]
d_df = [22956, "*", 22956, 22956, 22956, 22956]
d_el = [650, 650, 650, 650, 650, 1150]
d_tot = [177499, 1499, 24455, 100977, 24455, 177999]
for i, c in enumerate(dcats):
    s = sum(x for x in (d_tu[i], d_df[i], 395, d_el[i], 454) if isinstance(x, int))
    assert s == d_tot[i], c
    star = STAR + " " if "*" in (d_tu[i], d_df[i]) else ""
    add(f"Direct Second Year Engineering fees A.Y. 2026-27, CAP round: {c}",
        f"Direct Second Year Engineering (admission directly to second year) fee structure, A.Y. 2026-27, CAP round, admission category {c}. "
        f"Tuition fees: {fmt(d_tu[i])}. Development fees: {fmt(d_df[i])}. University fees: Rs 395. Eligibility fees: Rs {d_el[i]}. "
        f"Amartya Shiksha Yojana insurance: Rs 454. Total fees payable at the time of admission: {rs(d_tot[i])}. {star}"
        f"Pay fees online at learner.pceterp.in.", "Direct-Second-Year-ENGG-CAP-AY-2026-27.pdf")

# ---------------- First Year M.Tech CAP fees ----------------
mcats = ["OPEN", "SC/ST (annual income below 2.5 lakh)", "DT-VJ/NT/SBC with valid NCL (annual income below 2.5 lakh)",
         "OBC with valid certificates (annual income below 2.5 lakh)", "Girls OBC (annual income below 2.5 lakh)",
         "OPEN (OMS) - outside Maharashtra state student"]
m_tu = [89228, "*", "*", 44614, "*", 89228]
m_df = [13384, "*", 13384, 13384, 13384, 13384]
m_el = [650, 650, 650, 650, 650, 1150]
m_tot = [103891, 1279, 14663, 59277, 14663, 104391]
MSTAR = ("A '*' (asterisk or star) means the fee is reimbursed from the State scholarship; the student must apply on the MAHADBT portal "
         "in the stipulated time, otherwise the student pays the full fees applicable to OPEN category students.")
for i, c in enumerate(mcats):
    s = sum(x for x in (m_tu[i], m_df[i], 395, m_el[i], 234) if isinstance(x, int))
    assert s == m_tot[i], c
    star = MSTAR + " " if "*" in (m_tu[i], m_df[i]) else ""
    add(f"First Year M.Tech fees A.Y. 2026-27, CAP round: {c}",
        f"First Year M.Tech fee structure, A.Y. 2026-27, CAP round, admission category {c}. Tuition fees: {fmt(m_tu[i])}. "
        f"Development fees: {fmt(m_df[i])}. University fees: Rs 395. Eligibility fees: Rs {m_el[i]}. Amartya Shiksha Yojana insurance: Rs 234. "
        f"Total fees payable at the time of admission: {rs(m_tot[i])}. {star}{CAUTION}", "First-Year-MTech-CAP-AY-2026-27.pdf")

# ---------------- CIWGC/OCI/PIO/FNS, NRI, SAARC ----------------
assert 195246 == 167833 + 25167 + 395 + 1150 + 701 and 193335 == 167833 + 25167 + 335
assert 195246 + 3 * 193335 == 775251
add("CIWGC/OCI/PIO/FNS student fees A.Y. 2026-27: four-year fee details",
    "Fee details for CIWGC, OCI, PIO and FNS (foreign national) students, A.Y. 2026-27. First year (FE): tuition Rs 1,67,833, development Rs 25,167, "
    "university fee Rs 395, eligibility fee Rs 1,150, National Insurance Rs 701, fees to be paid Rs 1,95,246 (195246). Second, third and final "
    "year (SE, TE, BE): tuition Rs 1,67,833 and development Rs 25,167 each year, university fee Rs 335, eligibility and insurance nil, fees to be "
    "paid Rs 1,93,335 (193335) each year. Total for four years: tuition Rs 6,71,332, development Rs 1,00,668, university fee Rs 1,400, eligibility "
    "Rs 1,150, insurance Rs 701; total amount Rs 7,75,251 (775251).", "First-Year-CIWGC-OCI-PIO-FNS-AY-2026-27.pdf")
assert 581246 == 503499 + 75501 + 395 + 1150 + 701 and 579335 == 503499 + 75501 + 335
assert 581246 + 3 * 579335 == 2319251
add("NRI student fees A.Y. 2026-27: four-year fee details",
    "Fee details for NRI students, A.Y. 2026-27 (as per FRA Notice No. 1058/2025 dated 31/07/2025). First year (FE): tuition Rs 5,03,499, "
    "development Rs 75,501, university fee Rs 395, eligibility fee Rs 1,150, National Insurance Rs 701, fees to be paid Rs 5,81,246 (581246). "
    "Second, third and final year (SE, TE, BE): tuition Rs 5,03,499 and development Rs 75,501 each year, university fee Rs 335, eligibility and "
    "insurance nil, fees to be paid Rs 5,79,335 (579335) each year. Total for four years: tuition Rs 20,13,996, development Rs 3,02,004, "
    "university fee Rs 1,400, eligibility Rs 1,150, insurance Rs 701; total amount Rs 23,19,251 (2319251).", "First-Year-NRI-AY-2026-27.pdf")
saarc_notes = ("Notes: B.Tech students of PCCoE opting for hostel in A.Y. 2026-27 pay the prescribed hostel fees; the same rates apply to SAARC "
               "students for four years. Examination fee, SPPU university fee, national insurance and SPPU eligibility fee are extra and paid "
               "separately as per Savitribai Phule Pune University norms. A one-time CET cell Maharashtra registration fee is additional (it was "
               "USD 1,200 in 2025; the 2026 amount was yet to be announced). A UGC equivalence fee of about Rs 5,000 is borne by the student separately.")
assert 125000 + 3 * 100000 == 425000 and 425000 + 347000 == 772000 and 4 * 90000 == 360000 and 360000 + 412000 == 772000
add("SAARC student fees A.Y. 2026-27: Computer Engineering, Information Technology, CSE (AI&ML)",
    "SAARC student fee structure for A.Y. 2026-27 after calculating scholarship, for Computer Engineering, Information Technology and Computer "
    "Science and Engineering (CSE and AIML): first year Rs 1,25,000, second, third and fourth year Rs 1,00,000 each; total college fees for four "
    "years Rs 4,25,000 (425000). FRA fees for four years 2026-27: Rs 7,72,000 (772000). PCET scholarship: Rs 3,47,000 (347000). " + saarc_notes,
    "First-Year-SAARC-AY-2026-27.pdf")
add("SAARC student fees A.Y. 2026-27: Mechanical, Civil, Electronics and Telecommunication",
    "SAARC student fee structure for A.Y. 2026-27 after calculating scholarship, for Mechanical Engineering, Civil Engineering and Electronics "
    "and Telecommunication Engineering: Rs 90,000 each year for all four years; total college fees for four years Rs 3,60,000 (360000). FRA fees "
    "for four years 2026-27: Rs 7,72,000 (772000). PCET scholarship: Rs 4,12,000 (412000). " + saarc_notes, "First-Year-SAARC-AY-2026-27.pdf")

# ---------------- FRA rules students ask about ----------------
FRA = "Notice-ENGG-MTech-MCA.pdf"
add("FRA norms 2026-27: caution money limit and refund",
    "Maharashtra Fees Regulating Authority (FRA) norms for A.Y. 2026-27 (dated 18 September 2025): caution money for B.Engg., M.Engg. and MCA "
    "courses is capped at Rs 25,000. It may be collected only after the student's admission is finalised, with reasonable time to deposit it. "
    "Caution money is refundable: after adjusting any legally recoverable amount, it must be refunded within ninety (90) days of completing the "
    "course, without the student having to apply for it. It is kept in a separate bank account.", FRA)
add("FRA norms 2026-27: hostel and mess are optional",
    "Maharashtra FRA norms for A.Y. 2026-27: hostel and mess are optional facilities, so no student can be compelled to pay hostel, mess or "
    "related fees and deposits at the time of taking admission. Students must get reasonable time after admission to pay hostel and mess fees if "
    "they opt for them, and hostel rent, mess charges and deposits must be reasonable. No student can be made to pay anything other than the "
    "fees approved by the Authority (such as caution money) at the time of admission.", FRA)
add("FRA Notice 1058/2025: maximum fees for institutional/management and NRI quota",
    "FRA Notice No. 1058/2025 dated 31/07/2025 sets the maximum fees colleges can charge in Higher and Technical courses (undergraduate and "
    "postgraduate): institutional/management seat up to 3 times the regular fees, NRI seat up to 5 times the regular fees, against-NRI seat up to "
    "3 times the regular fees. No institution may collect more than one year's fee from a candidate in an academic year. Complaints about "
    "excess fees can be lodged at www.mahafra.org or fragrievance@gmail.com.", "Notice-IL-and-NRI.pdf")

# ---------------- Placements: keep PCCoE, PCET and PCU figures separate ----------------
SDP = "PCCOE-SDP-Executive-Summary.pdf"
add("PCCoE placement percentage and median salary by year (Strategic Development Plan, Feb 2025)",
    "PCCoE-specific placement data from the PCCoE Strategic Development Plan Executive Summary (February 2025). Placement percentage: 2021-22 "
    "59.1%, 2022-23 66.5%, 2023-24 54.1%, 2024-25 41.3% (average over the last four years about 55%). Median salary in lakh per annum: 2021-22 5.5, "
    "2022-23 5.75, 2023-24 4.8, 2024-25 4.5. The plan's TARGETS (not achieved results): placement percentage 55.0% (2025-26), 60.5% (2026-27), "
    "66.6% (2027-28), 73.2% (2028-29), 80.5% (2029-30); median salary 5.50, 6.05, 6.66, 7.32 and 8.05 lakh per annum for the same years. "
    "The document is dated February 2025, so the 2024-25 figures may not cover the full placement season.", SDP)
add("PCCoE Platinum Placement Project (PPP)",
    "The Platinum Placement Project (PPP) was launched at PCCoE in 2022-23. Bright and interested students from second, third and final year are "
    "picked through a screening test and trained for product companies offering packages of Rs 10 lakh or more, to raise the median salary. "
    "Targets in the Strategic Development Plan (Feb 2025): students expected to be placed above Rs 10 lakh: 32 (2025-26), 60 (2026-27), 75 (2027-28), "
    "90 (2028-29), 105 (2029-30); planned PPP spending Rs 6, 7, 8, 9 and 10 lakh in those years.", SDP)
rec_a = [("UBER", "61"), ("Data Insights", "36"), ("ZF India", "32"), ("Amazon", "28"), ("Directi", "26"), ("Konica (Japan)", "20"),
         ("Daifuku Co Ltd (Japan)", "18"), ("Techfirm (Japan)", "17"), ("Veritas", "12.5"), ("HSBC", "12"), ("EQ Technologic", "11.6"),
         ("Adobe", "11"), ("Flipkart", "11"), ("Credit Suisse", "11"), ("Vmware", "10"), ("LTI", "10"), ("Quantiphi", "9.5"),
         ("Symantec", "9.0"), ("Persistent", "8.4"), ("SAP Lab", "8.25"), ("Pubmatic", "8.0"), ("AFour Technologies", "8.0"),
         ("Samsung R&D", "7.5"), ("Capgemini", "7.5"), ("Dassault", "7.5"), ("Josh Software", "7.0"), ("Bombardier", "7.0"), ("TIAA", "7.0"),
         ("Accenture", "6.5"), ("Informatica", "6.0"), ("MediaOcean", "6.0"), ("TetraPak", "6.0"), ("Thought Work", "5.8"), ("Tibco", "5.5"),
         ("Cummins", "5.5"), ("Godrej & Boyce", "5.5"), ("Value Labs", "5.3"), ("KSB Pumps", "4.75"), ("Sagitec", "4.5"),
         ("Uno Minda", "4.5"), ("SKF", "4.5"), ("Sungard", "4.5")]
add("PCCoE major recruiters and package per company (PCET brochure 2026)",
    "Major recruiters of PCCoE with the package listed per company, in lakh rupees per year (PCET brochure 2026, PCCoE page). These are listed "
    "per-company packages, not averages. The highest listed is UBER at 61 lakh per year. " +
    "; ".join(f"{c} {p} lakh" for c, p in rec_a) + ". Google is not in this PCCoE recruiter list.", "pcet-brochure-2026.pdf", BROCHURE)
assert 251 + 298 + 911 + 296 == 1756
add("PCET placement highlights (all PCET institutes together, not PCCoE alone)",
    "These figures are for PCET (Pimpri Chinchwad Education Trust) institutes together, from the PCET brochure 2026, and are NOT PCCoE-only. "
    "PCET total offers for the 2025 batch: 1,756 job offers for 1,596 students. Offers in academic year 2024-25: above 7 lakh per annum 251; "
    "5 to 7 lakh 298; 3.5 to 5 lakh 911; below 3.5 lakh 296. 2,000+ placement offers per year, 500+ drives every year, 35,100+ job offers across "
    "India, 547 students placed at Capgemini. PCET says total placement percentage remains between 70 and 80 percent, of which 50 to 55 percent get "
    "placed in IT product or core companies. Highest salary offered to a PCET student: CTC 61 lakh per annum. 2026 current final-year batch: 1,550+ "
    "job offers so far (ongoing). International placement packages of 20 lakh and 17 lakh in Japan.", "pcet-brochure-2026.pdf", BROCHURE)
add("Pimpri Chinchwad University (PCU) placement highlights (a different institution from PCCoE)",
    "Pimpri Chinchwad University (PCU) is a separate state-private university of PCET, not PCCoE. PCU placement highlights in the PCET brochure "
    "2026: 350+ exclusive job offers for PCU students and a 65.60% placement ratio for the ongoing cycle.", "pcet-brochure-2026.pdf", BROCHURE)
add("PCET major internships and monthly stipends (internship stipends, not placement packages)",
    "Some of PCET's major internships and their stipend per month, from the PCET brochure 2026 (these are internship stipends, not placement "
    "packages, and are listed for PCET students generally, not PCCoE alone): Microsoft Rs 1,25,000 per month; Google Rs 1,20,000 per month; "
    "Adobe Rs 1,00,000 per month; LinkedIn Rs 1,00,000 per month; Morgan Stanley Rs 87,000 per month; Amazon Rs 80,000 per month; Barclays "
    "Rs 75,000 per month.", "pcet-brochure-2026.pdf", BROCHURE)
add("PCCoE rankings and accreditation (PCET brochure 2026)",
    "PCCoE is an autonomous institute permanently affiliated to Savitribai Phule Pune University, with NAAC A grade, NBA accreditation and ISO "
    "21001:2018 certification by TUV SUD (DTE code 6175). All-India rankings listed in the brochure: Times Engineering 2025: 14, 2024: 15, 2023: 16, "
    "2022: 12. India Today 2025: 58, 2024: 69, 2023: 77, 2022: 113. The Week 2025: 68, 2024: 67, 2023: 71, 2022: 69. NIRF 2025: 201-300, 2022: "
    "251-300, 2021: 251-300, 2020: 197. Outlook 2025: 37, 2024: 41, 2023: 44, 2022: 45. Dataquest T-School 2025: 29, 2023: 60.",
    "pcet-brochure-2026.pdf", BROCHURE)

# ---------------- write to DB (and data files) ----------------
conn = sqlite3.connect(DB)
names = [c[1] for c in conn.execute("PRAGMA table_info(documents)").fetchall()]
assert len(names) == 7 and names[0] == "id" and names[2] == "title" and names[3] == "source_type" and names[5] == "text", names
def fts_del(where, args=()):
    try: conn.execute(f"DELETE FROM documents_fts WHERE id IN (SELECT id FROM documents WHERE {where})", args)
    except sqlite3.OperationalError: pass
for where in ("id LIKE 'verified_more:%'", "id = 'verified_hostel:0'"):
    fts_del(where); conn.execute(f"DELETE FROM documents WHERE {where}")
OLD = "The admissions page does not state the hostel fee amount."
NEW = "The hostel fee for 2026-27 is listed in a separate hostel fee record."
row = conn.execute("SELECT text FROM documents WHERE id = 'verified_admissions:11'").fetchone()
if row and OLD in row[0]:
    t = row[0].replace(OLD, NEW)
    conn.execute("UPDATE documents SET text = ? WHERE id = 'verified_admissions:11'", (t,))
    try: conn.execute("DELETE FROM documents_fts WHERE id = 'verified_admissions:11'")
    except sqlite3.OperationalError: pass
    conn.execute("INSERT INTO documents_fts(text, id) VALUES (?, 'verified_admissions:11')", (t,))
for i, r in enumerate(recs):
    did = f"verified_more:{i}"
    conn.execute("INSERT INTO documents VALUES (?,?,?,?,?,?,?)", (did, r["url"], r["title"], "verified_pdf", i, r["text"], r["verified_on"]))
    conn.execute("INSERT INTO documents_fts(text, id) VALUES (?, ?)", (r["text"], did))
conn.commit(); conn.close()
if DATA:
    with open(os.path.join(DATA, "verified_more.jsonl"), "w", encoding="utf-8") as f:
        for r in recs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    p = os.path.join(DATA, "verified_admissions.jsonl")
    if os.path.exists(p):
        out = []
        for l in open(p, encoding="utf-8"):
            if '"PCCoE hostel fee: estimated' in l: continue
            out.append(l.replace(OLD, NEW))
        open(p, "w", encoding="utf-8").writelines(out)
print(len(recs), "records added to", DB, "- all fee totals check out")
