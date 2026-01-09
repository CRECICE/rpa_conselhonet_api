from concurrent.futures import ThreadPoolExecutor
from typing import List
from app.models.schemas import LinhaPlanilha, ResultadoProcessamento
from app.services.data_processor import preparar_dados_para_robo
from app.scrapers.browser_manager import BrowserManager
from app.scrapers.pages.cobranca_page import CobrancaPage

# Configuração
MAX_WORKERS = 5


def processar_item(browser_instance, item_bruto: LinhaPlanilha) -> ResultadoProcessamento:
    # 1. Aplica regras de negócio (PF/PJ)
    item_processado = preparar_dados_para_robo(item_bruto)

    if item_processado.tipo_detectado == "INVALIDO":
        return ResultadoProcessamento(
            creci=item_processado.creci,
            tipo="INVALIDO",
            status_geral="Erro",
            detalhes="CPF/CNPJ com formato invalido"
        )

    # 2. Inicia o Contexto do Browser para esta thread
    context = browser_instance.new_context()
    page = context.new_page()
    bot = CobrancaPage(page)

    try:
        # 3. Chama o novo método que varre os anos (buscar_e_validar)
        resultado_anos = bot.buscar_e_validar(
            item_processado.creci,
            item_processado.tipo_detectado
        )

        # Consolida resultados: Verifica se algum ano foi baixado com sucesso
        anos_sucesso = [ano for ano, res in resultado_anos.items() if res.get('status') == 'Baixado']

        return ResultadoProcessamento(
            creci=item_processado.creci,
            tipo=item_processado.tipo_detectado,
            anos_coletados=anos_sucesso,
            status_geral="Concluido",
            detalhes=str(resultado_anos)
        )

    except Exception as e:
        return ResultadoProcessamento(
            creci=item_processado.creci,
            tipo=item_processado.tipo_detectado or "Desconhecido",
            status_geral="Erro Fatal",
            detalhes=str(e)
        )
    finally:
        context.close()


def iniciar_processamento(lista_dados: List[LinhaPlanilha]):
    manager = BrowserManager()
    browser = manager.get_browser()
    resultados = []

    print(f"Iniciando processamento de {len(lista_dados)} itens com {MAX_WORKERS} threads...")

    try:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            # Envia o objeto 'browser' compartilhado e os itens para as threads
            futures = [
                executor.submit(processar_item, browser, item)
                for item in lista_dados
            ]

            # Coleta resultados conforme ficam prontos
            for future in futures:
                resultados.append(future.result())
    finally:
        manager.close()
        print("Navegador fechado.")

    return resultados