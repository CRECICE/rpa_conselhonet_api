from playwright.sync_api import sync_playwright, Browser


class BrowserManager:
    def __init__(self):
        self._playwright = sync_playwright().start()

    def get_browser(self) -> Browser:
        # Removido o argumento 'args' que causava erro no Firefox
        return self._playwright.firefox.launch(
            headless=False,  # Janela visível
            slow_mo=1000  # Câmera lenta
        )

    def close(self):
        self._playwright.stop()