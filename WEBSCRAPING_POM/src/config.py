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
        "postgresql+psycopg2://quotes_user:quotes_pass@localhost:5432/quotes_db",
    )
    headless: bool = _get_bool("HEADLESS", False)
    browser: str = os.getenv("BROWSER", "chrome").strip().lower()
    page_load_timeout: int = int(os.getenv("PAGE_LOAD_TIMEOUT", "30"))
    wait_timeout: int = int(os.getenv("WAIT_TIMEOUT", "20"))

settings = Settings()