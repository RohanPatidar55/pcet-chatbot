<p align="center">
  <img src="static/images/icon.png" alt="PCET Bot Logo" width="120">
</p>

<h1 align="center">🎓 PCET Bot — AI College Assistant</h1>

<p align="center">
  <strong>An AI-powered chatbot for Pimpri Chinchwad College of Engineering (PCCoE)</strong><br>
  Built with Flask, Google Gemini AI, and a rich knowledge base
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/Gemini-AI_Powered-4285F4?logo=google&logoColor=white" alt="Gemini">
  <img src="https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License">
</p>

---

## ✨ Overview

**PCET Bot** is an intelligent college assistant chatbot designed for students, faculty, parents, and visitors of **PCCoE (Pimpri Chinchwad College of Engineering)**, managed by the **Pimpri Chinchwad Education Trust (PCET)**, Pune, India.

It combines a **structured knowledge base** (menu-driven navigation) with the power of **Google Gemini AI** to answer free-form questions about admissions, placements, events, syllabus, and more — delivering instant, accurate responses around the clock.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🤖 **AI-Powered Responses** | Uses Google Gemini 2.0 Flash Lite for intelligent, context-aware answers |
| 📚 **Knowledge Base** | 60+ pre-built responses covering student, faculty, parent & visitor queries |
| 💬 **Real-Time Chat UI** | Modern chat interface with typing indicators and smooth animations |
| 🔐 **User Authentication** | Secure login, registration & password reset with hashed passwords |
| 🛡️ **CSRF Protection** | All forms protected against Cross-Site Request Forgery attacks |
| 📝 **Suggestion Box** | Built-in feedback system for users to submit suggestions |
| 🔄 **Session Management** | Per-user AI chat sessions with automatic 30-min TTL cleanup |
| 📱 **Responsive Design** | Works seamlessly on desktop, tablet, and mobile devices |

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.10+, Flask 3.x |
| **AI Engine** | Google Gemini API (`google-genai` SDK) |
| **Database** | SQLite (zero-config, serverless) |
| **Frontend** | HTML5, CSS3, Bootstrap 4, jQuery |
| **Security** | Werkzeug password hashing, Flask-WTF CSRF, `MarkupSafe` |
| **Knowledge Base** | JSON-based (`knowledge_base.json`) |

---

## 📂 Project Structure

```
PCET Bot/
├── app.py                  # Flask application — routes, auth, API endpoints
├── chatbot.py              # AI chatbot module (Gemini + knowledge base)
├── knowledge_base.json     # Structured Q&A data (menu-driven navigation)
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not committed)
├── .gitignore              # Git ignore rules
│
├── static/
│   ├── assets/             # Bootstrap CSS/JS, fonts, login form styles
│   ├── images/             # Logo and favicon
│   └── styles/
│       └── style.css       # Custom chat UI styles
│
└── templates/
    ├── index.html           # Main chat interface (post-login)
    ├── login.html           # Login page
    ├── register.html        # Registration page
    └── forgot.html          # Password reset page
```

---

## ⚡ Quick Start

### Prerequisites

- **Python 3.10+** installed
- A **Google Gemini API key** ([Get one free](https://aistudio.google.com/apikey))

### 1. Clone the Repository

```bash
git clone https://github.com/RohanPatidar55/pcet-chatbot.git
cd pcet-chatbot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your-google-gemini-api-key-here
FLASK_SECRET_KEY=your-random-secret-key-here
```

> 💡 **Tip:** Generate a strong secret key with:
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

### 5. Run the Application

```bash
python app.py
```

The app will start at **http://127.0.0.1:5000/** — open it in your browser!

---

## 🔑 API Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/` | Login page | Public |
| `GET` | `/register` | Registration page | Public |
| `POST` | `/login_validation` | Validate login credentials | Public |
| `POST` | `/add_user` | Register a new user | Public |
| `GET` | `/forgot` | Password reset page | Public |
| `POST` | `/forgot_password` | Process password reset | Public |
| `GET` | `/index` | Main chat page | 🔒 Login |
| `GET` | `/get?msg=<text>` | Legacy chat endpoint (returns plain text) | 🔒 Login |
| `POST` | `/chat` | JSON chat API `{"message": "..."}` → `{"reply": "..."}` | 🔒 Login |
| `POST` | `/suggestion` | Submit a suggestion | 🔒 Login |
| `GET` | `/logout` | End user session | 🔒 Login |

---

## 🧠 How It Works

```
User Message
     │
     ▼
┌─────────────────┐
│  Knowledge Base  │──── Exact match? ──→ Return canned response
│  (60+ entries)   │
└─────────────────┘
     │ No match
     ▼
┌─────────────────┐
│  Google Gemini   │──── AI available? ──→ Generate smart response
│  (2.0 Flash)     │
└─────────────────┘
     │ API unavailable
     ▼
┌─────────────────┐
│   Fallback       │──── Return menu with college section options
└─────────────────┘
```

1. **Knowledge Base Match** — The user's message is checked against `knowledge_base.json` for exact key matches (menu numbers like `1`, `1.1`, `1.1.1`, or greetings like `hi`, `hello`).
2. **Gemini AI** — If no exact match, the message is sent to Google Gemini with full college context via a system prompt, maintaining per-session chat history.
3. **Graceful Fallback** — If the API is unavailable or errors out, a helpful menu is shown directing users to explore college sections.

---

## 🛡️ Security Features

- ✅ **Password Hashing** — `werkzeug.security` (PBKDF2 + salt)
- ✅ **CSRF Protection** — Flask-WTF `CSRFProtect` on all POST forms
- ✅ **XSS Prevention** — `MarkupSafe` escapes user input in templates
- ✅ **Session-Based Auth** — Server-side session with `app.secret_key`
- ✅ **Environment Variables** — Secrets stored in `.env` (never committed)
- ✅ **Input Validation** — Client-side + server-side validation on forms

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork** this repository
2. **Create** a feature branch: `git checkout -b feature/amazing-feature`
3. **Commit** your changes: `git commit -m 'Add amazing feature'`
4. **Push** to the branch: `git push origin feature/amazing-feature`
5. **Open** a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Rohan Patidar**
- GitHub: [@RohanPatidar55](https://github.com/RohanPatidar55)

---

<p align="center">
  Made with ❤️ for <strong>PCCoE — Pimpri Chinchwad College of Engineering</strong>
</p>
