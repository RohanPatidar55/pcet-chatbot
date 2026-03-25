"""
PCET Bot – AI-powered chatbot module using Google Gemini API.
Replaces the old ChatterBot-based system with a modern AI approach.
Falls back to a comprehensive knowledge base when API is unavailable.
"""

import json
import os
import time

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
_session_timestamps = {}  # session_id -> last-access epoch
_SESSION_TTL = 1800       # 30 minutes


def _cleanup_sessions():
    """Remove chat sessions older than _SESSION_TTL seconds."""
    now = time.time()
    expired = [sid for sid, ts in _session_timestamps.items()
               if now - ts > _SESSION_TTL]
    for sid in expired:
        _chat_sessions.pop(sid, None)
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


def get_response(user_message: str, session_id: str = "default") -> str:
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
        return PCET_KNOWLEDGE[key]

    # --- 2. Gemini AI ---------------------------------------------------
    client = _get_client()
    if client is not None:
        try:
            # Maintain a per-session chat for context
            if session_id not in _chat_sessions:
                _chat_sessions[session_id] = client.chats.create(
                    model="gemini-2.0-flash-lite",
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                    ),
                )

            # Track session timestamp for TTL cleanup
            _session_timestamps[session_id] = time.time()

            chat = _chat_sessions[session_id]
            response = chat.send_message(text)
            return response.text
        except Exception as exc:
            print(f"[PCET Bot] Gemini error: {exc}")
            # fall through to fallback


    # --- 3. Fallback ----------------------------------------------------
    return (
        "I'm not sure about that. 🤔 Here are some things I can help with:<br><br>"
        "Type a number to explore:<br>"
        "1. Student's Section Enquiry<br>"
        "2. Faculty Section Enquiry<br>"
        "3. Parent's Section Enquiry<br>"
        "4. Visitor's Section Enquiry<br><br>"
        'Or visit <a href="https://www.pccoepune.com/" target="_blank">pccoepune.com</a> for more info.'
    )
