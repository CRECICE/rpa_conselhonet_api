from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from app.utils.file_handler import ler_planilha_upload
from app.services import orchestrator
from typing import List

router = APIRouter()


@router.post("/processar-cobrancas", status_code=202)
async def processar_cobrancas(
        background_tasks: BackgroundTasks,
        arquivo: UploadFile = File(...)
):
    """
    Recebe uma planilha (.xlsx ou .csv), valida e inicia o processamento em background.
    """
    if not arquivo.filename.endswith(('.xlsx', '.csv')):
        raise HTTPException(status_code=400, detail="Arquivo deve ser .xlsx ou .csv")

    try:
        # Lê o conteúdo do arquivo
        conteudo = await arquivo.read()

        # Converte para objetos Python
        dados_processados = ler_planilha_upload(conteudo)

        if not dados_processados:
            raise HTTPException(status_code=400, detail="Planilha vazia ou sem dados válidos.")

        # Inicia o RPA (Aqui podemos usar BackgroundTasks para não travar a resposta)
        # Se quiser ver o resultado na hora para teste, retire o background_tasks e retorne o resultado direto

        # Opção 1 (Produção): Background
        background_tasks.add_task(orchestrator.iniciar_processamento, dados_processados)

        return {
            "mensagem": "Arquivo recebido com sucesso. O processamento iniciou em background.",
            "total_linhas_validas": len(dados_processados),
            "arquivo": arquivo.filename
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")