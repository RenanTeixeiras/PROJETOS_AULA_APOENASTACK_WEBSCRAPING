from selenium.webdriver.remote.webdriver import WebDriver
from sqlalchemy.orm import Session

from ..pages.quotes_page import QuotesPage
from ..repositories.quote_repository import QuoteRepository

class QuotesScraperService:
    def __init__(self, driver: WebDriver, db: Session):
        self.driver = driver
        self.db = db
        self.page = QuotesPage(driver)
        self.repo = QuoteRepository(db)

    def run(self, max_pages: int | None = None) -> dict:
        self.page.open_home()

        inserted = 0
        skipped = 0
        pages = 0

        while True:
            pages += 1
            quotes = self.page.read_quotes_on_page()

            for q in quotes:
                tags_str = ", ".join(q.tags)
                ok = self.repo.upsert_quote(q.text, q.author, tags_str)
                if ok:
                    inserted += 1
                else:
                    skipped += 1

            if max_pages is not None and pages >= max_pages:
                break

            if self.page.has_next():
                self.page.go_next()
            else:
                break

        return {
            "pages": pages,
            "inserted": inserted,
            "skipped": skipped,
        }