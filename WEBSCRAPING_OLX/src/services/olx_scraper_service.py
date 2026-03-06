from selenium.webdriver.remote.webdriver import WebDriver
from sqlalchemy.orm import Session

from ..pages.olx_results_page import OlxResultsPage
from ..repositories.listing_repository import ListingRepository


class OlxScraperService:
    def __init__(self, driver: WebDriver, db: Session):
        self.driver = driver
        self.db = db
        self.page = OlxResultsPage(driver)
        self.repo = ListingRepository(db)

    def run(
        self,
        term: str,
        category: str = "",
        max_pages: int = 1,
        per_page_limit: int = 30,
        scroll_steps: int = 3,
    ) -> dict:
        # 1) abre a home
        self.page.open_home()
        self.page.human_pause()

        # 2) executa a busca com o termo informado no CLI
        self.page.search(term)
        self.page.human_pause()

        # 3) Se você quiser “cliques em categorias”:
        #    aqui é onde você implementa clicar no menu/categoria (page object).
        #    Eu deixei o parâmetro category para você usar na UI/locators.
        #    Ex.: self.page.select_category(category)

        inserted = 0
        skipped = 0
        pages = 0

        for _ in range(max_pages):
            pages += 1

            # 4) scroll para disparar lazy-load + carregar mais cards
            for _ in range(scroll_steps):
                self.page.scroll_to_bottom()
                self.page.human_pause()

            # 5) extrai
            listings = self.page.read_listings(limit=per_page_limit)

            # 6) salva
            for it in listings:
                ok = self.repo.insert_ignore(
                    {
                        "url": it.url,
                        "title": it.title,
                        "price": it.price,
                        "location": it.location,
                        "image_url": it.image_url,
                        "search_term": term,
                        "category": category,
                    }
                )
                inserted += 1 if ok else 0
                skipped += 0 if ok else 1

            # 7) paginação (garante que está no fim antes de clicar)
            if self.page.has_next():
                self.page.scroll_to_bottom()
                self.page.human_pause()
                self.page.go_next()
                self.page.human_pause()
            else:
                break

        return {
            "term": term,
            "category": category,
            "pages": pages,
            "inserted": inserted,
            "skipped": skipped,
        }