from decimal import Decimal
from sqlalchemy import String, Numeric, ForeignKey, UniqueConstraint, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.model.base_model import AuditModel

class Orcamento(AuditModel,Base):
    __tablename__="orcamento"
    __table_args__=(UniqueConstraint("os_id","versao"),)
    id: Mapped[int]=mapped_column(primary_key=True)
    os_id: Mapped[int]=mapped_column(ForeignKey("ordem_servico.id"),index=True)
    versao: Mapped[int]
    status: Mapped[str]=mapped_column(String(20),default="RASCUNHO")
    itens: Mapped[list]=mapped_column(JSON)
    desconto_global: Mapped[Decimal]=mapped_column(Numeric(5,2))
    subtotal: Mapped[Decimal]=mapped_column(Numeric(18,2))
    total: Mapped[Decimal]=mapped_column(Numeric(18,2))
