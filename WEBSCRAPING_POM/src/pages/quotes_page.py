from dataclasses import dataclass
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from .base_page import BasePage

@dataclass(frozen=True)
class QuoteDTO:
    text: str
    author: str
    tags: list[str]

class QuotesPage(BasePage):
    URL = "https://quotes.toscrape.com/js/"

    # Locators
    QUOTE_BLOCKS = (By.CSS_SELECTOR, ".quote")
    QUOTE_TEXT = (By.CSS_SELECTOR, ".text")
    QUOTE_AUTHOR = (By.CSS_SELECTOR, ".author")
    QUOTE_TAGS = (By.CSS_SELECTOR, ".tags .tag")

    NEXT_BTN = (By.CSS_SELECTOR, "li.next > a")

    def open_home(self) -> None:
        self.open(self.URL)
        self.wait.until(EC.presence_of_all_elements_located(self.QUOTE_BLOCKS))

    def read_quotes_on_page(self) -> list[QuoteDTO]:
        self.wait.until(EC.presence_of_all_elements_located(self.QUOTE_BLOCKS))
        blocks = self.driver.find_elements(*self.QUOTE_BLOCKS)

        out: list[QuoteDTO] = []
        for b in blocks:
            text = b.find_element(*self.QUOTE_TEXT).text.strip()
            author = b.find_element(*self.QUOTE_AUTHOR).text.strip()
            tags = [t.text.strip() for t in b.find_elements(*self.QUOTE_TAGS)]
            out.append(QuoteDTO(text=text, author=author, tags=tags))
        return out

    def has_next(self) -> bool:
        return len(self.driver.find_elements(*self.NEXT_BTN)) > 0

    def go_next(self) -> None:
        # Espera o botão estar clicável e clica
        self.wait.until(EC.element_to_be_clickable(self.NEXT_BTN)).click()
        # Espera pelo conteúdo da próxima página (presença de quotes)
        self.wait.until(EC.presence_of_all_elements_located(self.QUOTE_BLOCKS))