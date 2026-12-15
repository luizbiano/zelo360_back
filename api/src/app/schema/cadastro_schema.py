from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
class CadastroInput(BaseModel):
    nome: str=Field(min_length=1,max_length=200)
    documento: str | None=Field(default=None,max_length=30)
    email: str | None=Field(default=None,max_length=254)
    telefone: str | None=Field(default=None,max_length=40)
    endereco: str | None=Field(default=None,max_length=300)
    unidade: str | None=Field(default=None,max_length=20)
    preco: Decimal | None=Field(default=None,ge=0,max_digits=14,decimal_places=2)
    pai_id: int | None=None
class CadastroResponse(CadastroInput):
    model_config=ConfigDict(from_attributes=True)
    id: int
    categoria: str
