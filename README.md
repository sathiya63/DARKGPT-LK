# DARKGPT-LK

A dark-themed Sinhala/English AI learning assistant focused on technology, programming, and **defensive, authorized cybersecurity education**.

## Features
- Responsive chat interface for desktop and mobile browsers.
- Sinhala/English interface toggle.
- Google Gemini API called only from the Flask server.
- Beginner-friendly learning prompts.
- Safety instructions for lawful cybersecurity learning.
- No code execution, scanning, or access to external systems.
- Lightweight SQLite feedback storage.

## Run locally
1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`
4. Set the environment variable `GEMINI_API_KEY` using your private Google AI Studio key.
5. Optional: set `GEMINI_MODEL` (default: `gemini-2.5-flash`).
6. Start: `python app.py`
7. Open `http://127.0.0.1:5000`.

## Deploy
Deploy as a Python web service with the start command `gunicorn app:app`. Configure `GEMINI_API_KEY` and optionally `GEMINI_MODEL` in the hosting provider's **server-side environment/secrets** settings.

## Important API-key security
- Do not paste your API key into chat, source files, frontend JavaScript, or GitHub.
- Do not commit your real `.env` file.
- If a key is accidentally exposed, revoke it and create a replacement in Google AI Studio.
- Keep this repository private if you do not want the source code to be public.

## Android
The site is responsive and can be wrapped in an Android WebView after deployment. The APK is not included in this repository yet; a live deployed HTTPS URL is required before packaging a production WebView app.

## Responsible use
Use security knowledge only on devices, networks, and accounts you own or have explicit permission to test. This project is a learning assistant, not a hacking tool.
