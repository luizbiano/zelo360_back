from decimal import Decimal
from pydantic import BaseModel, Field
class ItemInput(BaseModel):
    cadastro_id:int
    quantidade:Decimal=Field(gt=0,max_digits=10,decimal_places=3)
    preco_unitario:Decimal|None=Field(default=None,ge=0,max_digits=12,decimal_places=2)
    desconto:Decimal=Field(default=0,ge=0,le=100,decimal_places=2)
class OrcamentoInput(BaseModel):
    itens:list[ItemInput]=Field(min_length=1,max_length=200)
    desconto_global:Decimal=Field(default=0,ge=0,le=100,decimal_places=2)

from typing import Literal
class DecisaoInput(BaseModel):
    status:Literal["ENVIADO","APROVADO","REJEITADO"]
    observacao:str|None=Field(default=None,max_length=2000)
