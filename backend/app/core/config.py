import os
from pathlib import Path
from dotenv import load_dotenv

# Xác định thư mục gốc của backend (backend/)
BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")

LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL", "")
LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD", "")
AI_API_KEY = os.getenv("AI_API_KEY", "")

STATE_FILE = str(BASE_DIR / os.getenv("STATE_FILE", "linkedin_state.json"))
CREDENTIALS_FILE = str(BASE_DIR / os.getenv("CREDENTIALS_FILE", "credentials.json"))
SHEET_NAME = os.getenv("SHEET_NAME", "LinkedIn_Outreach_Leads")

DRY_RUN = os.getenv("DRY_RUN", "True").strip().lower() in ("true", "1", "yes")

# Đường dẫn file log và runtime config
LOG_FILE = str(BASE_DIR / "bot_logs.txt")
RUNTIME_CONFIG_FILE = str(BASE_DIR / "runtime_config.json")

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"