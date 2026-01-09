from playwright.sync_api import Page

class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def navegar(self, url: str):
        """Navega para uma URL com tratamento básico de erro"""
        try:
            print(f"Navegando para: {url}")
            self.page.goto(url, timeout=30000)
        except Exception as e:
            print(f"Erro ao navegar para {url}: {e}")
            raise

    def preencher(self, selector: str, texto: str):
        """Espera o elemento e preenche o texto"""
        self.page.wait_for_selector(selector)
        self.page.fill(selector, texto)

    def clicar(self, selector: str):
        """Espera o elemento e clica"""
        self.page.wait_for_selector(selector)
        self.page.click(selector)

    def obter_texto(self, selector: str) -> str:
        """Retorna o texto de um elemento"""
        self.page.wait_for_selector(selector)
        return self.page.text_content(selector)