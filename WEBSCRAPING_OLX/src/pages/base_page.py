import random
import time
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from ..config import settings

class BasePage:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, settings.wait_timeout)

    def open(self, url: str) -> None:
        self.driver.get(url)

    def human_pause(self) -> None:
        time.sleep(random.uniform(settings.action_min_delay, settings.action_max_delay))

    def scroll_to_bottom(self) -> None:
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")