"""
PCET Bot – Flask backend.
Uses SQLite for user authentication (no MySQL dependency).
Provides /chat JSON endpoint and /get legacy endpoint for the chatbot.
"""

from dotenv import load_dotenv
load_dotenv()  # Load .env file (must be before any os.environ calls)

from flask import Flask, render_template, request, session, redirect, flash, jsonify
from flask_wtf.csrf import CSRFProtect
from markupsafe import Markup
from werkzeug.security import generate_password_hash, check_password_hash
import os
import sqlite3

from chatbot import get_response  # AI-powered chatbot

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = Flask(__name__)
_secret = os.environ.get("FLASK_SECRET_KEY")
if not _secret:
    raise RuntimeError("FLASK_SECRET_KEY is not set. Copy .env.example to .env and set a random value.")
app.secret_key = _secret
app.static_folder = "static"

# CSRF protection for all POST forms
csrf = CSRFProtect(app)

# ---------------------------------------------------------------------------
# SQLite database helpers (replaces MySQL)
# ---------------------------------------------------------------------------
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")


def get_db():
    """Return a connection to the SQLite users database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist yet."""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS suggestion (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            message TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


init_db()

# ---------------------------------------------------------------------------
# Routes – Pages
# ---------------------------------------------------------------------------

@app.route("/")
def login():
    """Show the login page."""
    return render_template("login.html")


@app.route("/index")
def home():
    """Show the chatbot page (requires login)."""
    if "id" in session:
        return render_template("index.html")
    return redirect("/")


@app.route("/register")
def register_page():
    """Show the registration page."""
    return render_template("register.html")


@app.route("/forgot")
def forgot():
    """Show the forgot-password page."""
    return render_template("forgot.html")


# ---------------------------------------------------------------------------
# Routes – Auth
# ---------------------------------------------------------------------------

@app.route("/login_validation", methods=["POST"])
def login_validation():
    """Authenticate user credentials with hashed password verification."""
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()

    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,),
    ).fetchone()

    if user:
        stored_password = user["password"]
        # Check hashed password
        if check_password_hash(stored_password, password):
            conn.close()
            session["id"] = user["id"]
            flash("You were successfully logged in")
            return redirect("/index")
        # Auto-migrate legacy plaintext passwords to hashed
        elif stored_password == password:
            hashed = generate_password_hash(password)
            conn.execute(
                "UPDATE users SET password = ? WHERE email = ?",
                (hashed, email),
            )
            conn.commit()
            conn.close()
            session["id"] = user["id"]
            flash("You were successfully logged in")
            return redirect("/index")

    conn.close()
    flash("Invalid credentials !!!")
    return redirect("/")


@app.route("/add_user", methods=["POST"])
def add_user():
    """Register a new user account."""
    name = request.form.get("name", "").strip()
    email = request.form.get("uemail", "").strip()
    password = request.form.get("upassword", "").strip()

    conn = get_db()
    try:
        hashed_password = generate_password_hash(password)
        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed_password),
        )
        conn.commit()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        flash("You have successfully registered!")
        session["id"] = user["id"]
        return redirect("/index")
    except sqlite3.IntegrityError:
        conn.close()
        flash("An account with this email already exists!")
        return redirect("/register")


@app.route("/forgot_password", methods=["POST"])
def forgot_password():
    """Reset user password (hashed)."""
    email = request.form.get("email", "").strip()
    new_password = request.form.get("new_password", "").strip()

    if not new_password or len(new_password) < 6:
        flash("Password must be at least 6 characters long.")
        return redirect("/forgot")

    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE email = ?", (email,)
    ).fetchone()

    if user:
        conn.execute(
            "UPDATE users SET password = ? WHERE email = ?",
            (generate_password_hash(new_password), email),
        )
        conn.commit()
        conn.close()
        flash("Password updated successfully! Please log in.")
        return redirect("/")
    else:
        conn.close()
        flash("No account found with this email address.")
        return redirect("/forgot")


@app.route("/suggestion", methods=["POST"])
def suggestion():
    """Submit a suggestion."""
    email = request.form.get("uemail", "").strip()
    message = request.form.get("message", "").strip()

    conn = get_db()
    conn.execute(
        "INSERT INTO suggestion (email, message) VALUES (?, ?)",
        (email, message),
    )
    conn.commit()
    conn.close()

    flash("Your suggestion has been sent successfully!")
    return redirect("/index")


@app.route("/logout")
def logout():
    """Log the user out."""
    session.pop("id", None)
    return redirect("/")


# ---------------------------------------------------------------------------
# Routes – Chatbot API
# ---------------------------------------------------------------------------

@app.route("/get")
def get_bot_response():
    """Legacy GET endpoint (used by the existing frontend JS)."""
    if "id" not in session:
        return "Unauthorized", 401
    user_text = request.args.get("msg", "")
    sid = str(session.get("id", "anon"))
    reply, _sources = get_response(user_text, session_id=sid)
    return reply


@app.route("/chat", methods=["POST"])
@csrf.exempt
def chat_api():
    """
    New JSON chat endpoint.
    Request:  { "message": "Hello" }
    Response: { "reply": "Hi there! ..." }
    """
    if "id" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()
    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    sid = str(session.get("id", "anon"))
    reply, sources = get_response(user_message, session_id=sid)
    return jsonify({
        "reply": reply,
        "sources": [
            {
                "title": item["title"],
                "url": item["source"],
                "source_type": item["source_type"],
                "relevance": item["relevance"],
            }
            for item in sources
        ],
    })


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("\n🤖 PCET Bot is starting...")
    print("   Open http://127.0.0.1:5000 in your browser\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
