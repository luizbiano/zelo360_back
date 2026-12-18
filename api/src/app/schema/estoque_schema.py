from decimal import Decimal
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Texto30 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=30)]
Texto40 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]
Texto120 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Quantidade = Annotated[Decimal, Field(ge=0, max_digits=15, decimal_places=3)]
Id = Annotated[int, Field(gt=0)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AlmoxarifadoInput(Input):
    codigo: Texto30
    nome: Texto120
    endereco: str | None = Field(default=None, max_length=300)


class LocalizacaoEdicao(Input):
    codigo: Texto40
    descricao: Texto120


class LocalizacaoInput(LocalizacaoEdicao):
    almoxarifado_id: Id


class LimitesInput(Input):
    minimo: Quantidade = Decimal("0")
    maximo: Quantidade | None = None

    @model_validator(mode="after")
    def validar_limites(self):
        if self.maximo is not None and self.maximo < self.minimo:
            raise ValueError("Estoque máximo deve ser maior ou igual ao mínimo")
        return self


class ProdutoEstoqueInput(LimitesInput):
    produto_id: Id
    almoxarifado_id: Id


class PosicaoInput(Input):
    produto_estoque_id: Id
    localizacao_id: Id
