import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

def _get_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "t", "yes", "y", "on"}

@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://olx_user:olx_pass@localhost:5432/olx_db",
    )
    headless: bool = _get_bool("HEADLESS", False)
    browser: str = os.getenv("BROWSER", "chrome").strip().lower()
    page_load_timeout: int = int(os.getenv("PAGE_LOAD_TIMEOUT", "30"))
    wait_timeout: int = int(os.getenv("WAIT_TIMEOUT", "20"))
    action_min_delay: float = float(os.getenv("ACTION_MIN_DELAY", "0.8"))
    action_max_delay: float = float(os.getenv("ACTION_MAX_DELAY", "1.8"))

settings = Settings()