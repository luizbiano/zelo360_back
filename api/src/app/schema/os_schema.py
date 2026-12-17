from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, AwareDatetime, ConfigDict

class EnderecoInput(BaseModel):
    nome: str = Field(min_length=1,max_length=100)
    endereco: str = Field(min_length=1,max_length=300)

class OSInput(BaseModel):
    cliente_id: int
    endereco_id: int
    responsavel_id: int | None = None
    executores: list[int] = Field(default_factory=list,max_length=100)
    descricao: str = Field(min_length=1,max_length=10000)
    prioridade: Literal["BAIXA","NORMAL","ALTA","URGENTE"] = "NORMAL"
    exige_orcamento: bool = True
    prazo_previsto: AwareDatetime | None = None

class TransicaoInput(BaseModel):
    status: Literal["EM_AVALIACAO","CANCELADA","APROVADA","EM_EXECUCAO"]
    observacao: str | None = Field(default=None,max_length=4000)
