import time
import re
import os
import logging

# --- SILENCIADOR DE ERROS DE CSS ---
logging.getLogger("xhtml2pdf").setLevel(logging.CRITICAL)
# -----------------------------------

from playwright.sync_api import Page, Frame, expect
from .base_page import BasePage
from app.utils.validators import detectar_tipo_pessoa

try:
    from xhtml2pdf import pisa

    TEM_LIB_PDF = True
except ImportError:
    TEM_LIB_PDF = False
    print("⚠️ AVISO: Biblioteca 'xhtml2pdf' não instalada. PDFs não serão gerados (apenas HTML).")


class CobrancaPage(BasePage):
    # --- 1. LOGIN ---
    INPUT_USER_ID = '//*[@id="f_0f99a383-8a42-41c3-b682-e9919f41e64c"]'
    INPUT_PASS_ID = '//*[@id="f_fb781d16-5185-40f0-bdc5-7efe8e71b96b"]'
    INPUT_USER_GENERIC = "//form//input[@type='text']"
    INPUT_PASS_GENERIC = "//form//input[@type='password']"
    BTN_ENTRAR = "//html/body/div[1]/div/div[1]/main/div/div/form/div[2]/button/span[2]"

    # --- 2. MENU ---
    MENU_FINANCEIRO = "//html/body/table/tbody/tr[5]/td/table/tbody/tr/td/div/div/ul/li[4]"
    SUBMENU_CADASTRO = "//html/body/table/tbody/tr[5]/td/table/tbody/tr/td/div/div/ul/li[4]/ul/li[2]"
    OPCAO_CONSULTORIA = "//html/body/table/tbody/tr[8]/td/div/table/tbody/tr[4]/td/div/table[1]/tbody/tr[2]/td/div/table/tbody/tr[4]/td[2]/a"

    # --- 3. BUSCA ---
    INPUT_INSCRICAO = '//*[@id="intCodigoCadastro"]'
    INPUT_CPF_CNPJ = '//*[@id="strCPF_CNPJ"]'
    BTN_PESQUISAR = '//*[@id="BTBuscar"]'

    # --- 4. RESULTADOS E VALIDAÇÃO ---
    TABELA_RESULTADOS = "//table[@id='resultadoPesquisa']"
    CELULA_VALIDACAO_DETALHE = "//html/body/table/tbody/tr[8]/td/div/table[2]/tbody/tr[5]/td[1]"
    BTN_VISUALIZAR = "//html/body/table/tbody/tr[8]/td/div/table[2]/tbody/tr[6]/td/table/tbody/tr[3]/td[7]/div/a"

    def realizar_login(self, usuario, senha):
        print(" -> Realizando Login...")
        self.navegar("https://www.crecice.conselho.net.br/login.php")
        try:
            self.preencher(self.INPUT_USER_ID, usuario)
            self.preencher(self.INPUT_PASS_ID, senha)
        except:
            print(" -> IDs mudaram. Usando genéricos...")
            self.preencher(self.INPUT_USER_GENERIC, usuario)
            self.preencher(self.INPUT_PASS_GENERIC, senha)
        self.clicar(self.BTN_ENTRAR)
        self.page.wait_for_selector(self.MENU_FINANCEIRO)

    def navegar_para_consulta(self):
        print(" -> Navegando pelo Menu...")
        self.clicar(self.MENU_FINANCEIRO)
        self.page.hover(self.MENU_FINANCEIRO)
        self.clicar(self.SUBMENU_CADASTRO)
        self.clicar(self.OPCAO_CONSULTORIA)

    def buscar_e_validar(self, creci: str, cpf_cnpj: str, assunto_filtro: str = "Cobrança"):
        print(f" -> Pesquisando CRECI: {creci}")

        self.page.fill(self.INPUT_INSCRICAO, "")
        self.preencher(self.INPUT_INSCRICAO, creci)
        if cpf_cnpj:
            self.page.fill(self.INPUT_CPF_CNPJ, "")
            self.preencher(self.INPUT_CPF_CNPJ, cpf_cnpj)

        self.clicar(self.BTN_PESQUISAR)
        time.sleep(2)

        print(" -> Analisando tabela de resultados...")
        try:
            self.page.wait_for_selector(self.TABELA_RESULTADOS, timeout=5000)
        except:
            return {"status": "Nao Encontrado", "detalhes": "Nenhum resultado retornado na busca"}

        linhas = self.page.locator(f"{self.TABELA_RESULTADOS}//tr[not(contains(., 'Tipo:'))]")
        count = linhas.count()
        print(f" -> Encontradas {count} linhas de resultado.")

        encontrou_match = False
        tipo_esperado = detectar_tipo_pessoa(cpf_cnpj) if cpf_cnpj else "PF"

        for i in range(count):
            linha = linhas.nth(i)
            try:
                celula_tipo = linha.locator("td").nth(1)
                celula_creci = linha.locator("td").nth(2)

                texto_tipo = celula_tipo.inner_text().strip().upper()
                texto_creci = celula_creci.inner_text().strip()

                print(f"    Line {i}: Tipo='{texto_tipo}' | CRECI='{texto_creci}'")

                creci_limpo_tela = texto_creci.replace(".", "").replace("-", "")
                creci_alvo_limpo = creci.replace(".", "").replace("-", "")
                match_creci = creci_alvo_limpo == creci_limpo_tela
                match_tipo = (tipo_esperado == texto_tipo) if cpf_cnpj else True

                if match_creci and match_tipo:
                    print(f" -> [MATCH] Registro encontrado! Clicando em VER...")
                    botao_ver = linha.locator("a", has_text="VER")
                    self.page.on("dialog", lambda dialog: dialog.accept())
                    botao_ver.click()
                    encontrou_match = True
                    break
            except Exception as e:
                print(f"    Erro ao ler linha {i}: {e}")
                continue

        if not encontrou_match:
            return {"status": "Nao Encontrado", "detalhes": f"CRECI {creci} não achado na tabela."}

        status_inscricao = "DESCONHECIDO"
        try:
            self.page.wait_for_selector(self.CELULA_VALIDACAO_DETALHE, timeout=5000)
            texto_detalhe = self.obter_texto(self.CELULA_VALIDACAO_DETALHE).upper()
            if "PRINCIPAL" in texto_detalhe:
                status_inscricao = "PRINCIPAL"
            elif "SECUNDÁRIO" in texto_detalhe or "SECUNDARIO" in texto_detalhe:
                status_inscricao = "SECUNDARIO"
            print(f" -> Status identificado: {status_inscricao}")
        except:
            print(" -> Aviso: Não foi possível ler o status.")

        print(" -> Localizando aba de E-mails...")
        seletor_texto = "//a[contains(text(), 'E-MAILS')]"
        try:
            self.page.wait_for_selector(seletor_texto, timeout=5000)
            self.clicar(seletor_texto)
            print(" -> [SUCESSO] Aba clicada.")
        except:
            try:
                self.page.eval_on_selector(seletor_texto, "e => e.click()")
            except:
                return {"status": "Erro", "detalhes": "Aba E-mails não clicável"}

        # Espera o carregamento da lista inicial
        time.sleep(3)

        frame_emails = None
        for frame in self.page.frames:
            if "email" in frame.url or "ver_emails" in frame.url:
                frame_emails = frame
                print(f" -> [SUCESSO] Iframe localizado: {frame.url}")
                break

        if not frame_emails:
            if len(self.page.frames) > 1:
                frame_emails = self.page.frames[-1]
            else:
                return {"status": "Erro", "detalhes": "Iframe de emails não encontrado"}

        msg_download = self.extrair_emails_no_frame(frame_emails, creci, cpf_cnpj, assunto_filtro, status_inscricao)

        return {
            "status": "Concluido",
            "tipo": tipo_esperado,
            "inscricao": status_inscricao,
            "detalhes": msg_download
        }

    def extrair_emails_no_frame(self, frame: Frame, creci, cpf_cnpj, assunto_filtro, status_inscricao):
        """
        Versão Otimizada: Usa esperas inteligentes (Smart Waits) em vez de sleep.
        """
        print(f" -> Analisando conteúdo dentro do Iframe...")

        diretorio_base = os.getcwd()
        pasta_storage = os.path.join(diretorio_base, "storage")
        if not os.path.exists(pasta_storage): os.makedirs(pasta_storage)

        seletor_linhas = "//tr[.//img[contains(@src, 'ico_see.gif')]]"

        # Tenta rolar para carregar
        try:
            frame.locator("body").press("End")
            time.sleep(1)  # Pequeno sleep só para o scroll terminar a animação
        except:
            pass

        total = frame.locator(seletor_linhas).count()
        print(f" -> Total de emails no frame: {total}")

        if total == 0: return "Nenhum documento encontrado."

        downloads = []
        assunto_lower = assunto_filtro.lower().strip()
        tipo_str = detectar_tipo_pessoa(cpf_cnpj) if cpf_cnpj else "PF"

        for i in range(total):
            linha = frame.locator(seletor_linhas).nth(i)

            try:
                assunto_atual = linha.locator("td").nth(2).inner_text().strip()

                if assunto_lower in assunto_atual.lower():
                    print(f" -> [MATCH] Linha {i}: {assunto_atual}")

                    botao = linha.locator("img[src*='ico_see.gif']")
                    botao.scroll_into_view_if_needed()

                    # Clica para abrir a carta
                    botao.click()

                    # === ESPERA INTELIGENTE (SUBSTITUI O SLEEP FIXO) ===
                    print("    -> Aguardando renderização do conteúdo...")

                    try:
                        # 1. Espera a REDE ficar quieta (terminou de baixar html/imagens)
                        # Isso é muito mais rápido que esperar 3s se a net for boa, e espera mais se for ruim.
                        frame.wait_for_load_state("networkidle", timeout=8000)

                        # 2. Espera um elemento chave aparecer
                        # "VOLTAR" geralmente só aparece na tela de detalhe.
                        frame.wait_for_selector("//a[.//span[contains(text(), 'VOLTAR')]]", state="visible",
                                                timeout=5000)
                    except Exception as e_wait:
                        print(f"    -> Aviso de espera: {e_wait} (Tentando salvar mesmo assim)")

                    # Pequeno buffer de segurança para renderização de fontes
                    time.sleep(0.5)

                    # --- GERAÇÃO DO ARQUIVO ---
                    safe_assunto = re.sub(r'[^a-zA-Z0-9]', '_', assunto_atual[:30])
                    timestamp = int(time.time())
                    nome_base = f"{creci}_{tipo_str}_{status_inscricao}_{safe_assunto}_{timestamp}"
                    caminho_pdf = os.path.join(pasta_storage, f"{nome_base}.pdf")
                    caminho_html = os.path.join(pasta_storage, f"{nome_base}.html")

                    # Captura o HTML
                    html_content = frame.content()

                    # Verificação de Segurança: HTML Vazio?
                    if len(html_content) < 500:  # Se tiver menos de 500 caracteres, provavelmente está branco
                        print("    -> ⚠️ ALERTA: HTML parece vazio. Aguardando mais 2s...")
                        time.sleep(2)
                        html_content = frame.content()

                    if TEM_LIB_PDF:
                        try:
                            with open(caminho_pdf, "wb") as pdf_file:
                                pisa.CreatePDF(html_content, dest=pdf_file)
                            print(f"    -> ✅ PDF Gerado: {nome_base}.pdf")
                            downloads.append(caminho_pdf)
                        except Exception as epdf:
                            print(f"    -> ❌ Erro PDF: {epdf}")
                    else:
                        with open(caminho_html, "w", encoding="utf-8") as f:
                            f.write(html_content)

                    # --- VOLTAR ---
                    btn_voltar_smart = "//a[.//span[contains(text(), 'VOLTAR')]]"
                    btn_voltar_xpath = "/html/body/table/tbody/tr[2]/td/div/a[1]"

                    try:
                        if frame.locator(btn_voltar_smart).is_visible():
                            frame.locator(btn_voltar_smart).click()
                        else:
                            frame.locator(btn_voltar_xpath).click()

                        # Espera a lista recarregar antes de ir pro próximo
                        frame.wait_for_load_state("domcontentloaded")
                    except:
                        frame.evaluate("history.back()")
                        time.sleep(1)  # Backup do backup

            except Exception as e:
                print(f"    -> Erro linha {i}: {e}")
                continue

        if not downloads: return "Nenhum documento encontrado."
        return f"Sucesso! {len(downloads)} arquivos gerados."