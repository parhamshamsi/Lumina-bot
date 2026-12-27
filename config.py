import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    if os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as _env_file:
            for _line in _env_file:
                _line = _line.strip()
                if not _line or _line.startswith("#") or "=" not in _line:
                    continue
                _key, _val = _line.split("=", 1)
                os.environ.setdefault(_key.strip(), _val.strip().strip('"').strip("'"))


def _parse_positive_int(value, default):
    try:
        parsed = int((value or "").strip())
        return parsed if parsed > 0 else default
    except ValueError:
        return default


TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
DATABASE_PATH = os.getenv("DATABASE_PATH", "lumina_database.db").strip() or "lumina_database.db"
BOT_THREADED = os.getenv("BOT_THREADED", "false").strip().lower() == "true"
WEB_SEARCH_MAX_RESULTS = _parse_positive_int(os.getenv("WEB_SEARCH_MAX_RESULTS"), 5)

# Optional, provider-agnostic LLM settings.
# Leave blank to run fully in local deterministic mode, or configure any
# chat-completions-compatible HTTP endpoint of your choice.
LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "").strip().rstrip("/")
LLM_MODEL = os.getenv("LLM_MODEL", "").strip()
LLM_TIMEOUT_SECONDS = _parse_positive_int(os.getenv("LLM_TIMEOUT_SECONDS"), 30)


def is_llm_configured():
    return bool(LLM_BASE_URL and LLM_MODEL)


def validate_config():
    if not TELEGRAM_BOT_TOKEN:
        raise RuntimeError(
            "Missing required environment variable: TELEGRAM_BOT_TOKEN. "
            "Copy .env.example to .env and fill in your bot token."
        )
