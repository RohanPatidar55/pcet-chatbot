"""
Polite crawler for the public PCCoE website -> clean text + PDFs for a RAG knowledge base.

Install:  pip install requests beautifulsoup4
Run:      python crawl_pccoe.py            (first try MAX_PAGES = 15)

Output:
  data/pages/*.json   one file per page: {url, title, text, crawled_at}
  data/pdfs/*.pdf     PDFs found on the site (brochure, fee structure, mandatory disclosure, ...)
"""
import json
import hashlib
import os
import time
from collections import Counter, deque
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlparse, urldefrag
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

BASE = "https://www.pccoepune.com/"
HOSTS = {"www.pccoepune.com", "pccoepune.com"}
MAX_PAGES = 60          # raise to ~300 once the small test looks right
DELAY_SECONDS = 1.5     # be gentle with the college server
USER_AGENT = "PCETBot-student-RAG-project (contact: your-email@example.com)"

# Pages worth starting from (all linked on the homepage / admissions page)
START_URLS = [
    BASE + p for p in [
        "admission-home.php", "fee-structure.php", "cut-off.php", "mca-home.php", "me-home.php",
        "phd-home.php", "institute-level-admissions.php", "scholarship-details.php",
        "iii-home.php", "pccoe-departments.php", "academic-calendar.php", "library.php",
        "rules-and-regulations.php", "facilities.php", "examinations-cell-home.php",
        "pccoe-collegiate-clubs.php", "best-engineering-college-in-akurdi.php",
        "contact-us.php", "nirf.php", "pdf/pcet-brochure-2026.pdf", "pdf/mandatory-disclosure.pdf",
    ]
]

# Skip login portals, galleries, social media, and people-heavy pages we don't need
SKIP_WORDS = ("login", "erp", "gallery", "popup-gallery", "newswire", "media.php",
              "pccoe-reviews", "friends-cubicle", "samvaad", "mailto:", "tel:")

BASE_DIR = Path(__file__).resolve().parent
OUT = Path(os.environ.get("RAG_DATA", BASE_DIR / "data"))
(OUT / "pages").mkdir(parents=True, exist_ok=True)
(OUT / "pdfs").mkdir(parents=True, exist_ok=True)

session = requests.Session()
session.headers["User-Agent"] = USER_AGENT

robots = RobotFileParser()
robots.set_url(BASE + "robots.txt")
try:
    robots.read()
except Exception:
    pass  # if robots.txt is unreachable, we still follow the delay and skip rules


def allowed(url):
    p = urlparse(url)
    if p.netloc not in HOSTS or any(w in url.lower() for w in SKIP_WORDS):
        return False
    if p.path.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif", ".zip", ".mp4")):
        return False
    try:
        return robots.can_fetch(USER_AGENT, url)
    except Exception:
        return True


def clean_text(soup):
    for tr in soup.find_all("tr"):
        cells = [" ".join(c.get_text(" ").split()) for c in tr.find_all(["td", "th"])]
        tr.replace_with(soup.new_string(" | ".join(c for c in cells if c) + "\n"))
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "iframe", "form"]):
        tag.decompose()
    lines = [" ".join(line.split()) for line in soup.get_text("\n").splitlines()]
    return [l for l in lines if len(l) > 2]


def main():
    queue, seen, saved = deque(START_URLS), set(), []
    while queue and len(saved) < MAX_PAGES:
        url = urldefrag(queue.popleft())[0].replace("http://", "https://")
        if url in seen or not allowed(url):
            continue
        seen.add(url)
        try:
            r = session.get(url, timeout=20)
            r.raise_for_status()
        except Exception as e:
            print("skip", url, e)
            continue
        time.sleep(DELAY_SECONDS)

        name = hashlib.md5(url.encode()).hexdigest()[:10]
        if "pdf" in r.headers.get("content-type", "") or url.lower().endswith(".pdf"):
            (OUT / "pdfs" / f"{Path(urlparse(url).path).stem[:40]}_{name}.pdf").write_bytes(r.content)
            print("pdf ", url)
            saved.append(url)
            continue

        soup = BeautifulSoup(r.text, "html.parser")
        for a in soup.find_all("a", href=True):
            queue.append(urljoin(url, a["href"]))
        title = soup.title.get_text(strip=True) if soup.title else url
        lines = clean_text(soup)
        (OUT / "pages" / f"{name}.json").write_text(
            json.dumps({"url": url, "title": title, "lines": lines,
                        "crawled_at": str(date.today())}, ensure_ascii=False, indent=1),
            encoding="utf-8")
        print("page", url)
        saved.append(url)

    # Remove boilerplate lines (menus, footers) that repeat on most pages
    files = list((OUT / "pages").glob("*.json"))
    docs = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    counts = Counter(l for d in docs for l in set(d["lines"]))
    for f, d in zip(files, docs):
        d["text"] = "\n".join(l for l in d.pop("lines") if counts[l] <= max(2, len(docs) * 0.4))
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"done: {len(saved)} items saved under {OUT}/")


if __name__ == "__main__":
    main()
