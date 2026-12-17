import json
from rag_search import search

BT = "B.Tech"
Q = []
def q(question, title_has, fact): Q.append((question, title_has, fact))

for label, words, total in [
    ("OPEN", ["CAP round: OPEN"], "(194746)"), ("SC/ST", ["SC/ST"], "(1746)"),
    ("DT-VJ/NT/SBC", ["DT-VJ"], "(26913)"), ("OBC/EWS/EBC/SEBC", ["OBC/EWS/EBC/SEBC with"], "(110830)"),
    ("TFWS", ["TFWS"], "(26913)"), ("J&K Migrant", ["J&K"], "(26246)"), ("PMSSS", ["PMSSS"], "(2246)"),
    ("Girls", ["Girls"], "(26913)"), ("OPEN (OMS) outside Maharashtra", ["OMS"], "(195246)")]:
    q(f"What is the total fee at admission for a {label} category B.Tech student?", [BT] + words, total)
for label, words, total in [
    ("OPEN", ["CAP round: OPEN"], "(125779)"), ("SC/ST", ["SC/ST"], "(1279)"),
    ("OBC/EWS", ["OBC/EWS/EBC/SEBC with"], "(71649)"), ("TFWS", ["TFWS"], "(17518)"),
    ("OPEN (OMS) outside Maharashtra", ["OMS"], "(126279)")]:
    q(f"How much are the first year MCA fees for the {label} category?", ["MCA"] + words, total)
q("What are the B.Tech exam fees per semester?", ["Examination fees", BT], "Rs 1750 per semester")
q("How much are the M.Tech examination fees per semester?", ["Examination fees", "M.Tech"], "Rs 2500 per semester")
q("What is the MCA exam fee per semester?", ["Examination fees", "MCA"], "Rs 2200 per semester")
q("How much is the backlog exam fee for B.Tech?", ["backlog"], "B.Tech Rs 450")
q("What is the fee for a transcript?", ["miscellaneous"], "Rs 220")
q("How much does a duplicate hall ticket cost?", ["miscellaneous"], "Rs 100")
q("What is the fee for a passing certificate?", ["miscellaneous"], "Rs 150")
for name, n in [("Civil Engineering", 60), ("Computer Engineering", 240), ("Information Technology", 120),
                ("Electronics and Telecommunication Engineering", 180), ("Mechanical Engineering", 180),
                ("Computer Engineering (Regional Language)", 60), ("Civil Engineering (Regional Language)", 30)]:
    q(f"How many seats are there in {name}?", ["seat matrix", name], f"Sanctioned intake (total seats): {n}")
q("How many total B.Tech seats does PCCoE have?", ["total seats"], "sanctioned intake 1050")
q("How many CAP seats are there in Information Technology?", ["seat matrix", "Information Technology"], "CAP seats: 96")
q("What is the boys hostel capacity for first year?", ["hostel"], "Boys hostel capacity: 300")
q("How many girls can stay in the hostel in first year?", ["hostel"], "Girls hostel capacity: 150")
q("What is the girls hostel contact number?", ["hostel"], "020-2760 0146")
q("What documents do I need for admission?", ["documents required"], "ERP Admission Form")
q("Do I need a non-creamy layer certificate?", ["documents required"], "Non-Creamy Layer Certificate")
q("Where is ID card generation done at admission?", ["steps"], "6509CR")
q("Where do I pay the fees during admission?", ["steps"], "6510CR")
q("Which M.Tech programmes does PCCoE offer?", ["M.Tech"], "Artificial Intelligence and Data Science")
q("What is the intake for M.Tech programmes?", ["M.Tech"], "18 seats")
q("How do I pay the college fees?", ["payment notes"], "learner.pceterp.in")
q("Is caution money charged at admission?", [], "Rs 25,000")
q("What does the star mean in the fee table?", ["asterisk"], "MAHADBT")
q("Who do I contact about scholarships?", [], "9890236693")

OUT = ["What is the capital of France?", "Who is the prime minister of Japan?", "What is the weather in Pune today?",
       "Tell me a joke", "How do I cook biryani?", "What is the price of Bitcoin?"]

h1 = h3 = 0
fails = []
for question, title_has, fact in Q:
    res = search(question, limit=3)
    ok = [fact in r["text"] and all(w.lower() in r["title"].lower() for w in title_has) for r in res]
    h1 += bool(ok and ok[0]); h3 += any(ok)
    if not (ok and ok[0]):
        fails.append({"question": question, "expected_fact": fact, "top3": [r["title"][:80] for r in res]})
oos_fail = [x for x in OUT if search(x, limit=3) != []]
oos_pass = len(OUT) - len(oos_fail)

print(f"In-scope questions : {len(Q)}")
print(f"Correct at rank 1  : {h1}/{len(Q)} = {h1/len(Q):.0%}")
print(f"Correct in top 3   : {h3}/{len(Q)} = {h3/len(Q):.0%}")
print(f"Out-of-scope refused: {oos_pass}/{len(OUT)} = {oos_pass/len(OUT):.0%}")
for f in fails: print("\nMISS:", f["question"], "\n  expected:", f["expected_fact"], "\n  got:", f["top3"])
for x in oos_fail: print("\nSHOULD HAVE REFUSED:", x)
json.dump({"in_scope": len(Q), "rank1": h1, "top3": h3, "oos": len(OUT), "oos_refused": oos_pass,
           "misses": fails, "oos_failed": oos_fail}, open("eval_results.json", "w"), indent=1)
