from sqlalchemy import text as sql_text

from .driver_factory import create_driver
from .db import engine, SessionLocal
from .models import Base
from .services.quotes_scraper_service import QuotesScraperService

def ensure_db_ready() -> None:
    # Cria tabelas (simples para demo)
    Base.metadata.create_all(bind=engine)

    # Ping simples
    with engine.connect() as conn:
        conn.execute(sql_text("SELECT 1"))

def main():
    ensure_db_ready()

    driver = create_driver()
    db = SessionLocal()

    try:
        service = QuotesScraperService(driver=driver, db=db)
        result = service.run(max_pages=None)  # coloque 2 para demo rápida
        print("Resultado:", result)
    finally:
        db.close()
        driver.quit()

if __name__ == "__main__":
    main()