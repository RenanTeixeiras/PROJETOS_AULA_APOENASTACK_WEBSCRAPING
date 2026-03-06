from dataclasses import dataclass

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException

from .base_page import BasePage


@dataclass(frozen=True)
class ListingDTO:
    url: str
    title: str
    price: str
    location: str
    image_url: str


class OlxResultsPage(BasePage):
    BASE = "https://www.olx.com.br/brasil"

    # ===== BUSCA (via UI) =====
    # Ajuste na aula com DevTools se necessário.
    SEARCH_INPUT_CSS = (
        By.CSS_SELECTOR,
        "input[type='search'], input[name='q'], input[placeholder*='procura' i], input[placeholder*='buscar' i]",
    )
    SEARCH_INPUT_XPATH = (
        By.XPATH,
        "//input[@type='search' or @name='q' "
        "or contains(translate(@placeholder,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'procura') "
        "or contains(translate(@placeholder,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'buscar')]",
    )

    # ===== LISTAGEM (corrigido para pegar links reais de anúncios) =====
    # Pelo seu DevTools, o link do anúncio é: <a class="olx-adcard__link" href="...">
    # Então vamos mirar nele diretamente (bem menos falso-positivo).
    AD_LINKS = (By.CSS_SELECTOR, "section.olx-adcard a.olx-adcard__link")

    # (Opcional) Se você quiser buscar detalhes dentro do card,
    # o melhor é usar o SECTION como "container" e procurar dentro dele.
    CARD_SECTION = (By.CSS_SELECTOR, "section.olx-adcard")
    TITLE_IN_CARD = (By.CSS_SELECTOR, "h2, h3")          # placeholder (ajuste se quiser)
    PRICE_IN_CARD = (By.CSS_SELECTOR, "p.olx-adcard__old-price, p.olx-adcard__price") # placeholder (didático XPath)
    LOCATION_IN_CARD = (By.CSS_SELECTOR, "span")         # placeholder (ajuste se quiser)
    IMG_IN_CARD = (By.CSS_SELECTOR, "img")               # lazy-load geralmente aqui

    # Paginação / próximo (se existir)
    NEXT_BTN = (By.XPATH, "//a[contains(.,'Próxima') or contains(.,'Próxima')]")

    def open_home(self) -> None:
        self.open(self.BASE)

    def search(self, term: str) -> None:
        """
        Executa a busca na OLX via UI (barra de pesquisa).
        Isso garante que o termo do CLI realmente será aplicado.
        """
        try:
            inp = self.wait.until(EC.visibility_of_element_located(self.SEARCH_INPUT_CSS))
        except Exception:
            inp = self.wait.until(EC.visibility_of_element_located(self.SEARCH_INPUT_XPATH))

        inp.clear()
        inp.send_keys(term)
        inp.send_keys(Keys.ENTER)

        # Aguarda resultados
        self.wait_results_ready()

    def wait_results_ready(self) -> None:
        # Espera aparecer ao menos um link real de anúncio
        self.wait.until(EC.presence_of_all_elements_located(self.AD_LINKS))

    def read_listing_urls(self, limit: int | None = None) -> list[str]:
        """
        Retorna as URLs dos anúncios da página (sem depender de título/preço/etc).
        """
        self.wait_results_ready()
        anchors = self.driver.find_elements(*self.AD_LINKS)

        urls: list[str] = []
        for a in anchors:
            href = (a.get_attribute("href") or "").strip()
            if href:
                urls.append(href)

        # Remove duplicatas mantendo ordem
        seen = set()
        unique_urls: list[str] = []
        for u in urls:
            if u not in seen:
                seen.add(u)
                unique_urls.append(u)

        return unique_urls[:limit] if limit else unique_urls

    def read_listings(self, limit: int = 30) -> list[ListingDTO]:
        """
        Mantém a assinatura original, mas agora usando links reais de anúncio.
        Observação: título/preço/local/imagem continuam placeholders e podem
        precisar de ajuste fino no DevTools para ficar 100%.
        """
        self.wait_results_ready()
        anchors = self.driver.find_elements(*self.AD_LINKS)

        out: list[ListingDTO] = []
        for a in anchors[:limit]:
            url = (a.get_attribute("href") or "").strip()
            if not url:
                continue

            # Como 'a.olx-adcard__link' é um link, nem sempre os dados estão DENTRO dele.
            # Então tentamos subir para o container do card (section.olx-adcard).
            card = None
            try:
                card = a.find_element(By.XPATH, "ancestor::section[contains(@class,'olx-adcard')]")
            except Exception:
                card = a  # fallback

            # Título
            title = ""
            try:
                title = card.find_element(*self.TITLE_IN_CARD).text.strip()
            except Exception:
                pass

            # Preço (XPath didático: contém 'R$')
            price = ""
            try:
                price = card.find_element(*self.PRICE_IN_CARD).text.strip()
            except Exception:
                pass

            # Local (placeholder)
            location = ""
            try:
                location = card.find_element(*self.LOCATION_IN_CARD).text.strip()
            except Exception:
                pass

            # Imagem (lazy-load): src pode vir vazio e preencher após scroll
            image_url = ""
            try:
                img = card.find_element(*self.IMG_IN_CARD)
                image_url = (img.get_attribute("src") or "").strip()
                if not image_url:
                    image_url = (img.get_attribute("data-src") or "").strip()
                if not image_url:
                    image_url = (img.get_attribute("data-original") or "").strip()
            except Exception:
                pass

            out.append(
                ListingDTO(
                    url=url,
                    title=title,
                    price=price,
                    location=location,
                    image_url=image_url,
                )
            )

        return out

    def has_next(self) -> bool:
        return len(self.driver.find_elements(*self.NEXT_BTN)) > 0

    def go_next(self) -> None:
        """
        Clique robusto no botão 'Próxima', evitando:
        - elemento fora da viewport
        - header/overlay interceptando clique
        - DOM mudando após lazy-load
        """
        # 1) garante que o botão existe
        el = self.wait.until(EC.presence_of_element_located(self.NEXT_BTN))

        # 2) traz pra viewport (centraliza para evitar header fixo)
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
            el,
        )
        self.human_pause()

        # 3) espera ficar clicável
        el = self.wait.until(EC.element_to_be_clickable(self.NEXT_BTN))

        # 4) clique com fallback
        try:
            el.click()
        except ElementClickInterceptedException:
            self.driver.execute_script("arguments[0].click();", el)

        # 5) espera a página “virar”
        self.wait.until(EC.staleness_of(el))

        # 6) e espera resultados de novo
        self.wait_results_ready()