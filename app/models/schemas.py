from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from app.utils.validators import detectar_tipo_pessoa


class LinhaPlanilha(BaseModel):
    creci: str
    cpf_cnpj_bruto: str = Field(alias="cpf_cnpj")  # Aceita coluna 'cpf_cnpj' da planilha

    # Campos calculados (não vêm da planilha, nós preenchemos)
    cpf_cnpj_limpo: Optional[str] = None
    tipo_detectado: Optional[str] = None  # PF ou PJ

    @field_validator('cpf_cnpj_bruto')
    def validar_doc(cls, v):
        return str(v).strip()


class ResultadoProcessamento(BaseModel):
    creci: str
    tipo: str
    anos_coletados: List[int] = []
    status_geral: str  # "Concluido", "Erro", "Parcial"
    detalhes: str