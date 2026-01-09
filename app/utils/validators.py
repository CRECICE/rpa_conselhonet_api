import re


def limpar_documento(doc: str) -> str:
    """Remove tudo que não for número."""
    if not doc:
        return ""
    return re.sub(r'\D', '', str(doc))


def detectar_tipo_pessoa(documento: str) -> str:
    """
    Retorna 'PF' para 11 dígitos, 'PJ' para 14 dígitos,
    ou 'INVALIDO' para outros.
    """
    clean_doc = limpar_documento(documento)

    if len(clean_doc) == 11:
        return "PF"
    elif len(clean_doc) == 14:
        return "PJ"
    else:
        return "INVALIDO"