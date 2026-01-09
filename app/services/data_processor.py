from app.models.schemas import LinhaPlanilha
from app.utils.validators import limpar_documento, detectar_tipo_pessoa


def preparar_dados_para_robo(linha: LinhaPlanilha) -> LinhaPlanilha:
    """
    Enriquece o objeto com as regras de negócio:
    1. Limpa o CPF/CNPJ
    2. Define se é PF ou PJ
    """
    doc_limpo = limpar_documento(linha.cpf_cnpj_bruto)
    tipo = detectar_tipo_pessoa(doc_limpo)

    linha.cpf_cnpj_limpo = doc_limpo
    linha.tipo_detectado = tipo

    return linha