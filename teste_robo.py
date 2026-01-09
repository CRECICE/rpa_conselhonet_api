from app.scrapers.browser_manager import BrowserManager
from app.scrapers.pages.cobranca_page import CobrancaPage
import time


def rodar_teste():
    # 1. Configuração
    manager = BrowserManager()
    browser = manager.get_browser()

    # Cria contexto e página
    context = browser.new_context(viewport={'width': 1280, 'height': 720})
    page = context.new_page()

    bot = CobrancaPage(page)

    print("=== INICIANDO TESTE VISUAL ===")

    try:
        # 2. Teste de Login (Com suas credenciais)
        bot.realizar_login("AARON.GIBRAN", "aaron123")
        print("✅ Login submetido. Aguardando menu...")

        # 3. Navegação até a Consultoria
        bot.navegar_para_consulta()
        print("✅ Navegação concluída. Estamos na tela de busca.")

        # 4. Teste de Busca (MUDE O CRECI AQUI PARA UM REAL)
        # Se não souber um CPF, pode deixar vazio ""
        creci_teste = "12500"

        resultado = bot.buscar_e_validar(
            creci=creci_teste,
            cpf_cnpj="",
            assunto_filtro="ANUIDADE 2025"
        )

        print("\n=== RESULTADO DO ROBÔ ===")
        print(resultado)

    except Exception as e:
        print(f"❌ Erro durante o teste: {e}")
        # Tira um print da tela se der erro pra ajudar a debugar
        page.screenshot(path="erro_teste.png")

    finally:
        print("\nTeste finalizado. O navegador ficará aberto por 30 segundos para você olhar.")
        time.sleep(30)  # Tempo para você inspecionar a tela antes de fechar
        context.close()
        manager.close()


if __name__ == "__main__":
    rodar_teste()