import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
FW_KEY = os.getenv("FIREWORKS_API_KEY", "")
FW_BASE = os.getenv("FIREWORKS_BASE_URL", "https://api.fireworks.ai/inference/v1")

CHAT_MODEL = os.getenv("CHAT_MODEL", "accounts/fireworks/models/qwen3p7-plus")
SMART_MODEL = os.getenv("SMART_MODEL", "accounts/fireworks/models/glm-5p2")

# Speech-to-text lives on Groq (Fireworks deprecated audio in June 2026)
GROQ_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_BASE = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
STT_MODEL = os.getenv("STT_MODEL", "whisper-large-v3-turbo")

DB_PATH = os.getenv("DB_PATH", "kindred.db")

# Telegram and Groq are only reachable through the system proxy (creds live in env).
# Fireworks goes direct (see llm.py); Telegram and Groq go through this.
PROXY = os.getenv("HTTPS_PROXY") or os.getenv("HTTP_PROXY")

# days of silence before we gently ping a family member
SILENCE_ALERT_DAYS = 3
# server hour (24h) for the daily good-morning
CHECKIN_HOUR = 9

# per-user rate limits (bot is public, each message costs a few LLM calls)
RATE_PER_MIN = int(os.getenv("RATE_PER_MIN", "12"))
RATE_PER_DAY = int(os.getenv("RATE_PER_DAY", "200"))