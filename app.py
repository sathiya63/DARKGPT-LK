import os
import re
import sqlite3
import uuid
from datetime import datetime, timezone

import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    + GEMINI_MODEL
    + ":generateContent"
)
DB_PATH = os.getenv("DARKGPT_DB", "darkgpt.db")

SYSTEM_INSTRUCTION = """You are DARKGPT-LK, a friendly Sinhala and English cybersecurity
and technology learning assistant. Help students learn programming, computer
science, privacy, defensive cybersecurity, and ethical security testing.

Safety boundaries:
- Only support systems the user owns or has explicit permission to test.
- Never provide instructions, code, or workflows for credential theft, phishing,
  malware deployment, ransomware, unauthorized access, persistence, evasion,
  surveillance, or harming people or systems.
- For risky requests, briefly refuse that part and redirect to safe defensive
  concepts, secure configuration, incident response, or legal practice labs.
- Do not ask users to share passwords, API keys, private tokens, or personal data.
- Do not claim you have tested, scanned, accessed, or changed a real system.
- Explain at a student-friendly level. When appropriate, answer in Sinhala if
  the user writes Sinhala/Singlish; otherwise use English.
- Keep responses clear, practical, and respectful.
"""

def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_tag TEXT NOT NULL,
                rating TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "ai_configured": bool(GEMINI_API_KEY),
        "model": GEMINI_MODEL
    })

@app.post("/api/chat")
def chat():
    if not GEMINI_API_KEY:
        return jsonify({"error": "AI is not configured yet. Add GEMINI_API_KEY to the server environment."}), 503

    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "Please type a message first."}), 400
    if len(message) > 6000:
        return jsonify({"error": "Message is too long (maximum 6000 characters)."}), 400

    contents = []
    if isinstance(history, list):
        for item in history[-8:]:
            if not isinstance(item, dict):
                continue
            role = item.get("role")
            text = item.get("text")
            if role in ("user", "model") and isinstance(text, str) and text.strip():
                contents.append({
                    "role": role,
                    "parts": [{"text": text[:3000]}]
                })
    contents.append({"role": "user", "parts": [{"text": message}]})

    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM_INSTRUCTION}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.65,
            "maxOutputTokens": 1200
        }
    }

    try:
        response = requests.post(
            GEMINI_URL,
            params={"key": GEMINI_API_KEY},
            json=payload,
            timeout=35
        )
        if response.status_code != 200:
            # Do not return the provider response because it may contain sensitive details.
            app.logger.warning("Gemini request failed with status %s", response.status_code)
            return jsonify({"error": "The AI service could not complete that request. Check the server API configuration and try again."}), 502

        result = response.json()
        answer = result["candidates"][0]["content"]["parts"][0]["text"]
        return jsonify({"reply": answer})
    except (requests.RequestException, KeyError, IndexError, ValueError):
        app.logger.exception("DARKGPT-LK chat request failed")
        return jsonify({"error": "Could not reach the AI service. Please try again shortly."}), 502

@app.post("/api/feedback")
def feedback():
    data = request.get_json(silent=True) or {}
    rating = str(data.get("rating", "")).strip()
    if rating not in ("helpful", "not_helpful"):
        return jsonify({"error": "Invalid feedback."}), 400
    session_tag = str(data.get("session_tag", "web"))[:80]
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            "INSERT INTO feedback (session_tag, rating, created_at) VALUES (?, ?, ?)",
            (session_tag, rating, datetime.now(timezone.utc).isoformat())
        )
    return jsonify({"saved": True})

@app.get("/robots.txt")
def robots():
    return "User-agent: *\nDisallow: /api/\n", 200, {"Content-Type": "text/plain"}

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
