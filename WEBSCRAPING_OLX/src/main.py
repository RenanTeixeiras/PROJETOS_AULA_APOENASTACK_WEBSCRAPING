from sqlalchemy import text as sql_text

from .driver_factory import create_driver
from .db import engine, SessionLocal
from .models import Base
from .services.olx_scraper_service import OlxScraperService

def ensure_db_ready() -> None:
    Base.metadata.create_all(bind=engine)
    with engine.connect() as conn:
        conn.execute(sql_text("SELECT 1"))

def ask(prompt: str, default: str = "") -> str:
    raw = input(f"{prompt} [{default}]: ").strip()
    return raw if raw else default

def main():
    ensure_db_ready()

    term = ask("Termo de busca", "iphone 13")
    category = ask("Categoria (texto livre só para registrar)", "celulares")
    max_pages = int(ask("Quantas páginas", "1"))
    per_page_limit = int(ask("Limite de anúncios por página", "30"))
    scroll_steps = int(ask("Quantos scrolls por página (lazy-load)", "3"))

    driver = create_driver()
    db = SessionLocal()
    try:
        service = OlxScraperService(driver=driver, db=db)
        result = service.run(
            term=term,
            category=category,
            max_pages=max_pages,
            per_page_limit=per_page_limit,
            scroll_steps=scroll_steps,
        )
        print("Resultado:", result)
    finally:
        db.close()
        driver.quit()

if __name__ == "__main__":
    main()