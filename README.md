# PCET Bot — PCCoE RAG Assistant

PCET Bot is a Flask chatbot project for questions about Pimpri Chinchwad College of Engineering (PCCoE). It combines the existing chat UI with local retrieval over crawled pages, PDF text, and manually verified records. The project is unofficial and is not affiliated with or endorsed by PCCoE or PCET.

## Features

| Feature | Description |
|---|---|
| Gemini answers | Uses the Google Gemini API through `google-genai`; the model is configurable with `GEMINI_MODEL` (default: `gemini-3.5-flash-lite`). |
| Knowledge base | Includes 68 top-level keys in `knowledge_base.json` for predefined responses. |
| Chat interface | Flask-backed chat UI with a typing indicator and source links. |
| Accounts | Registration, login, and password reset use Werkzeug password hashing. |
| CSRF protection | Flask-WTF protects the app's HTML forms. |
| Suggestion box | Signed-in users can submit suggestions through the app. |

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Generative AI | Google Gemini API (`google-genai`); model selected with `GEMINI_MODEL` |
| Retrieval | SQLite FTS5 with keyword matching and relevance scoring in `rag_search.py` |
| Frontend | HTML, CSS, Bootstrap, jQuery |
| Authentication and forms | SQLite, Werkzeug password hashing, Flask-WTF CSRF, MarkupSafe |
| Knowledge sources | `knowledge_base.json`, crawled page JSON, PDF chunks, and verified JSONL records |

## Project Structure

```text
PCET Bot/
├── app.py
├── chatbot.py
├── rag_search.py
├── eval_retrieval.py
├── knowledge_base.json       # 68 top-level keys
├── requirements.txt
├── .env.example
├── data/                     # local inputs/index; not tracked in the repository
├── rag/
│   ├── build_index.py
│   ├── crawl_pccoe.py
│   ├── ingest_pdfs.py
│   └── verified-record and import scripts
├── static/
└── templates/
```

## Architecture

1. `rag/crawl_pccoe.py` collects public PCCoE pages and linked PDFs into `RAG_DATA`.
2. `rag/ingest_pdfs.py` extracts text from local PDFs into `pdf_chunks.jsonl`. The verified-record scripts create JSONL records for information that needs more precise wording or figures.
3. `rag/build_index.py` rebuilds the SQLite `documents` table and FTS5 index from page JSON, PDF chunks, and verified JSONL files. It excludes pages whose title starts with `PCCOE Internal Complaint` and prefers verified records over PDF chunks with matching titles.
4. `rag_search.py` searches the local index using keyword/FTS retrieval with relevance scoring. `chatbot.py` sends retrieved context to Gemini and the app returns the sources used.

The `data/` directory, source corpus, and SQLite index are not tracked in this repository. Prepare the input files and build the local SQLite index with `rag/build_index.py` before running the RAG chatbot.

## Configuration

Install dependencies and create a local environment file:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set real values for `GEMINI_API_KEY`, `GEMINI_MODEL`, and `FLASK_SECRET_KEY` in your local `.env`. Do not commit that file. `RAG_DATA` and `RAG_DB` are optional path overrides; their defaults are `rag/data` and `data/rag.sqlite3`.

## Rebuilding the index

Put the following inputs under `RAG_DATA`:

- `pages/*.json`
- `pdf_chunks.jsonl`
- `verified_fees.jsonl`
- `verified_admissions.jsonl`
- `verified_more.jsonl`

Then rebuild the database:

```bash
RAG_DATA=rag/data RAG_DB=data/rag.sqlite3 python rag/build_index.py
```

The command prints the number of indexed records for each `source_type`. Set `RAG_DB` to a different file to build or test an index without replacing the app's database.

To collect or prepare inputs, run `rag/crawl_pccoe.py`, `rag/ingest_pdfs.py`, and the verified-record scripts with `RAG_DATA` set to the data directory. Crawling and PDF extraction require their external Python packages and downloaded documents.

## Running the app

After installing dependencies, setting `FLASK_SECRET_KEY`, and building the RAG index, start Flask from the repository root:

```bash
python app.py
```

Open `http://127.0.0.1:5000/register` to create an account, then log in at `http://127.0.0.1:5000/`. The app raises an error and does not start if `FLASK_SECRET_KEY` is missing.

## Retrieval evaluation

Run the repository's retrieval evaluation against the selected database:

```bash
RAG_DB=data/rag.sqlite3 python eval_retrieval.py
```

The evaluation uses the repository's included query set. Results measure that set only; the queries have been tuned during development and are not an independent benchmark.

## Data quality

Scanned PDF OCR text is indexed separately from verified records and is not treated as verified. The scripts `build_verified_fees.py` and `add_more_verified.py` assert fee arithmetic before writing their records; `add_admissions_facts.py` asserts its seat totals. Placement records distinguish PCCoE, PCET trust-wide, and PCU figures and include years; plan targets are identified separately from results.

## Limits and data notes

- Retrieval is keyword/FTS-based, not semantic/vector search. Relevant wording that does not overlap the query may be missed, and keyword overlap can return irrelevant material.
- The evaluation set is small and tuned; its results do not establish general answer quality.
- The intended corpus comes from public material on [pccoepune.com](https://www.pccoepune.com/), including college pages and documents. Website content can change, and an indexed copy may be stale.
- Gemini answers depend on retrieved context and can still be incomplete or incorrect. Verify consequential admissions, fee, and date information on the official website.
- This is an unofficial project, not an official PCCoE or PCET service.
