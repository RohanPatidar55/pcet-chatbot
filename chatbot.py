"""
PCET Bot – AI-powered chatbot module using Google Gemini API.
Replaces the old ChatterBot-based system with a modern AI approach.
Falls back to a comprehensive knowledge base when API is unavailable.
"""

import json
import os
import time
from html import escape

import rag_search

from google import genai
from google.genai import types

# ---------------------------------------------------------------------------
# PCET College knowledge base – loaded from external JSON file
# ---------------------------------------------------------------------------
_KB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge_base.json")

try:
    with open(_KB_PATH, "r", encoding="utf-8") as _f:
        PCET_KNOWLEDGE = json.load(_f)
except FileNotFoundError:
    print(f"[PCET Bot] Warning: {_KB_PATH} not found – using empty knowledge base")
    PCET_KNOWLEDGE = {}

# College context fed to the AI model
SYSTEM_PROMPT = """You are PCET BOT, a friendly and helpful AI assistant for Pimpri Chinchwad College of Engineering (PCCoE), 
managed by the Pimpri Chinchwad Education Trust (PCET), Pune, India.

Your responsibilities:
- Answer questions about the college, courses, admissions, placements, events, faculty, examinations, etc.
- Be polite, concise, and helpful.
- If the user types a number like 1, 1.1, 1.1.1 etc., treat it as a menu selection for the college enquiry system.
- Use emojis occasionally to be friendly.
- If you don't know an answer, suggest visiting https://www.pccoepune.com/ for more details.

Key college information:
- Full name: Pimpri Chinchwad College of Engineering (PCCoE)
- Trust: Pimpri Chinchwad Education Trust (PCET)
- Location: Near Akurdi Railway Station, Pune, Maharashtra, India
- Website: https://www.pccoepune.com/
- Programs: B.E., B.Tech., M.E., M.Tech., MCA, MBA, Ph.D.
- Departments: Computer Engineering, IT, Electronics, Mechanical, Civil, etc.
- Placement cell: https://www.pccoepune.com/iii-home.php
- Student portal: https://learner.pceterp.in/
- Email: pccoeadmin@gmail.com
"""


# ---------------------------------------------------------------------------
# Gemini AI model (lazy-initialised) – using the new google.genai SDK
# ---------------------------------------------------------------------------
_client = None
_chat_sessions = {}       # session_id -> chat object
_chat_contexts = {}       # session_id -> RAG system prompt used by the chat
_session_timestamps = {}  # session_id -> last-access epoch
_SESSION_TTL = 1800       # 30 minutes


def _cleanup_sessions():
    """Remove chat sessions older than _SESSION_TTL seconds."""
    now = time.time()
    expired = [sid for sid, ts in _session_timestamps.items()
               if now - ts > _SESSION_TTL]
    for sid in expired:
        _chat_sessions.pop(sid, None)
        _chat_contexts.pop(sid, None)
        _session_timestamps.pop(sid, None)
    if expired:
        print(f"[PCET Bot] Cleaned up {len(expired)} expired chat session(s)")


def _get_client():
    """Lazily initialise the Gemini client."""
    global _client
    if _client is not None:
        return _client

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None  # will fall back to knowledge base

    try:
        _client = genai.Client(api_key=api_key)
        return _client
    except Exception as exc:
        print(f"[PCET Bot] Gemini init error: {exc}")
        return None


def retrieve_college_context(query: str, limit: int = 5):
    """Thin wrapper around the single tested RAG search implementation."""
    results = rag_search.search(query, limit=limit)
    for row in results:
        source = row.get("source") or ""
        if source.startswith("http://") or source.startswith("https://"):
            row["source"] = source
        else:
            row["source"] = ""
    return results


def _parse_used_sources(reply_text: str, retrieved: list):
    import re

    match = re.search(r"(?:\n|^)USED:\s*([0-9]+(?:\s*,\s*[0-9]+)*)\s*$", reply_text.strip(), re.IGNORECASE)
    if not match:
        return reply_text.strip(), retrieved[:1]

    reply = reply_text[:match.start()].rstrip()
    indexes = [int(number.strip()) for number in match.group(1).split(",")]
    used_sources = []
    for index in indexes:
        if 1 <= index <= len(retrieved) and retrieved[index - 1] not in used_sources:
            used_sources.append(retrieved[index - 1])

    if not used_sources:
        return reply, retrieved[:1]
    return reply, used_sources


def get_response(user_message: str, session_id: str = "default"):
    """
    Return a chatbot response for *user_message*.

    1. If the message matches a knowledge-base key → return the canned response.
    2. Else, try Gemini AI for a smart answer.
    3. If Gemini is unavailable, return a helpful fallback.
    """
    # Periodic cleanup of expired sessions
    _cleanup_sessions()

    text = user_message.strip()
    key = text.lower()

    # --- 1. Knowledge-base exact match ----------------------------------
    if key in PCET_KNOWLEDGE:
        return PCET_KNOWLEDGE[key], []

    # --- 2. Gemini AI with RAG context ---------------------------------
    retrieved = retrieve_college_context(text, limit=3)
    if retrieved and retrieved[0].get("source_type") == "verified_pdf":
        retrieved = [item for item in retrieved if item.get("source_type") == "verified_pdf"][:2]
    if not retrieved:
        return (
            "I don't have that information. Please check the official PCCoE website (pccoepune.com) or contact the admission office.",
            [],
        )

    rag_system_prompt = SYSTEM_PROMPT
    if retrieved:
        context = "\n\n".join(
            f"[{index + 1}] {'Best match' if index == 0 else 'Other match'}: {item['title']} ({item['source']})\n{item['text']}"
            for index, item in enumerate(retrieved)
        )
        rag_system_prompt = (
            SYSTEM_PROMPT
            + "\n\nYou are the PCCoE admissions assistant. Answer ONLY from the retrieved context below; do not use outside knowledge about the college. For placement, package, salary and ranking questions, always say which institution and year a figure belongs to: PCCoE, PCET (all trust institutes together), or PCU (a separate university). Never present PCET-wide or PCU figures as PCCoE's. Targets and plans are not results. An internship stipend is not a placement package. For 'placement percentage' questions, give the PCCoE figures first, with the year, then mention the PCET-wide figure as a separate line if it is in the context. If the context does not contain the answer (for example a fee amount that is not listed), say it is not listed and point to pccoepune.com. If the question does not say which category, programme or branch and the context covers several, ask which one instead of guessing. Never mix figures from different categories. For fees and dates, add one line: 'Please confirm on the official website.' Keep answers short and quote exact figures. If the question names a programme or category that matches the Best match record's title, answer for that record, quoting its figures, and add at most one short line about a related variant (for example a Regional Language branch). Ask a clarifying question ONLY when no single record fits, for example a fee question that names no category. Never ask a question and then answer anyway. Do not describe a category with words that are not in the context. Use only figures that appear in the context. If a figure comes from a document for a different academic year than 2026-27, say which year it is for. If the context has no figure for what was asked, say it is not listed. Source titles and URLs are shown by the UI from the sources list, so do not type URLs yourself. End your reply with a final line exactly like 'USED: 1' or 'USED: 1,2' listing only the context numbers you actually used. Do not greet the user in answers to questions, do not use emojis, and do not add 'visit the website' lines; the single line 'Please confirm on the official website.' is enough for fees, dates and placement figures.\n\n"
              f"RETRIEVED CONTEXT:\n{context}"
        )

    client = _get_client()
    if client is not None:
        try:
            # Maintain a per-session chat for context
            if (session_id not in _chat_sessions
                    or _chat_contexts.get(session_id) != rag_system_prompt):
                _chat_sessions[session_id] = client.chats.create(
                    model=os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite"),
                    config=types.GenerateContentConfig(
                        system_instruction=rag_system_prompt,
                    ),
                )
                _chat_contexts[session_id] = rag_system_prompt

            # Track session timestamp for TTL cleanup
            _session_timestamps[session_id] = time.time()

            chat = _chat_sessions[session_id]
            response = chat.send_message(text)
            reply_text, used_sources = _parse_used_sources(response.text, retrieved)
            return reply_text, used_sources
        except Exception as exc:
            print(f"[PCET Bot] Gemini error: {exc}")
            # fall through to fallback


    # --- 3. Retrieved RAG fallback --------------------------------------
    if retrieved:
        excerpt = "<br><br>".join(
            f"<strong>{escape(item['title'])}</strong><br>{escape(item['text'][:900])}"
            for item in retrieved[:3]
        )
        return (
            "I found relevant PCCOE information. Please verify the linked source before acting:<br><br>"
            + excerpt,
            retrieved,
        )

    # --- 4. Generic fallback --------------------------------------------
    return (
        "I'm not sure about that. 🤔 Here are some things I can help with:<br><br>"
        "Type a number to explore:<br>"
        "1. Student's Section Enquiry<br>"
        "2. Faculty Section Enquiry<br>"
        "3. Parent's Section Enquiry<br>"
        "4. Visitor's Section Enquiry<br><br>"
        'Or visit <a href="https://www.pccoepune.com/" target="_blank">pccoepune.com</a> for more info.',
        [],
    )
