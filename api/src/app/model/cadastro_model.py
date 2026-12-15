from sqlalchemy import String, ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from decimal import Decimal
from app.core.database import Base
from app.model.base_model import AuditModel
class Cadastro(AuditModel, Base):
    __tablename__="cadastro"
    id: Mapped[int]=mapped_column(primary_key=True)
    categoria: Mapped[str]=mapped_column(String(30),index=True)
    nome: Mapped[str]=mapped_column(String(200))
    documento: Mapped[str | None]=mapped_column(String(30))
    email: Mapped[str | None]=mapped_column(String(254))
    telefone: Mapped[str | None]=mapped_column(String(40))
    endereco: Mapped[str | None]=mapped_column(String(300))
    unidade: Mapped[str | None]=mapped_column(String(20))
    preco: Mapped[Decimal | None]=mapped_column(Numeric(14,2))
    pai_id: Mapped[int | None]=mapped_column(ForeignKey("cadastro.id"))
