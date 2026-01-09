import pandas as pd
from io import BytesIO
from typing import List
from app.models.schemas import LinhaPlanilha


def ler_planilha_upload(conteudo_arquivo: bytes) -> List[LinhaPlanilha]:
    """
    Lê o conteúdo binário de um arquivo Excel/CSV e converte para modelos Pydantic.
    """
    try:
        # Tenta ler como Excel
        df = pd.read_excel(BytesIO(conteudo_arquivo))
    except Exception:
        # Se falhar, tenta como CSV
        try:
            df = pd.read_csv(BytesIO(conteudo_arquivo))
        except Exception as e:
            raise ValueError(f"Formato de arquivo não suportado. Use .xlsx ou .csv. Erro: {e}")

    # Normaliza nomes das colunas (para minúsculo e sem espaços extras)
    df.columns = [c.lower().strip() for c in df.columns]

    # Validação básica de colunas
    colunas_necessarias = ['creci', 'cpf_cnpj']
    if not all(col in df.columns for col in colunas_necessarias):
        raise ValueError(f"A planilha precisa ter as colunas: {colunas_necessarias}")

    lista_dados = []

    # Itera e converte para o nosso Schema
    for _, row in df.iterrows():
        # Trata valores nulos/NaN
        if pd.isna(row['creci']) or pd.isna(row['cpf_cnpj']):
            continue

        try:
            item = LinhaPlanilha(
                creci=str(row['creci']),
                cpf_cnpj=str(row['cpf_cnpj'])
            )
            lista_dados.append(item)
        except Exception as e:
            print(f"Erro ao processar linha {row}: {e}")
            # Podemos optar por pular a linha ou parar tudo. Aqui vamos pular.
            continue

    return lista_dados