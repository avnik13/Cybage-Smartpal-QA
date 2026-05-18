from .base_page import BasePage


class ExamplePage(BasePage):
    URL = "https://example.com"

    def goto(self):
        self.page.goto(self.URL)
