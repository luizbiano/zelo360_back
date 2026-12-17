from decimal import Decimal
from datetime import datetime
from sqlalchemy import String, Numeric, ForeignKey, UniqueConstraint, JSON, CheckConstraint, Index, DateTime, Text, text, func
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.model.base_model import AuditModel

class Orcamento(AuditModel,Base):
    __tablename__="orcamento"
    __table_args__=(UniqueConstraint("os_id","versao"),
        CheckConstraint("status IN ('RASCUNHO','ENVIADO','APROVADO','REJEITADO','SUBSTITUIDO','CANCELADO')",name="ck_orcamento_status"),
        Index("uq_orcamento_aprovado_os","os_id",unique=True,postgresql_where=text("status = 'APROVADO' AND fl_delete = '0'")),
        Index("uq_orcamento_enviado_os","os_id",unique=True,postgresql_where=text("status = 'ENVIADO' AND fl_delete = '0'")))
    id: Mapped[int]=mapped_column(primary_key=True)
    os_id: Mapped[int]=mapped_column(ForeignKey("ordem_servico.id"),index=True)
    versao: Mapped[int]
    status: Mapped[str]=mapped_column(String(20),default="RASCUNHO")
    itens: Mapped[list]=mapped_column(JSON)
    desconto_global: Mapped[Decimal]=mapped_column(Numeric(5,2))
    subtotal: Mapped[Decimal]=mapped_column(Numeric(18,2))
    total: Mapped[Decimal]=mapped_column(Numeric(18,2))

class OrcamentoHistorico(Base):
    __tablename__="orcamento_historico"
    id: Mapped[int]=mapped_column(primary_key=True)
    orcamento_id: Mapped[int]=mapped_column(ForeignKey("orcamento.id"),index=True)
    usuario_id: Mapped[int]=mapped_column(ForeignKey("usuario.id"))
    usuario_nome: Mapped[str]=mapped_column(String(200))
    status_anterior: Mapped[str]=mapped_column(String(20))
    status_novo: Mapped[str]=mapped_column(String(20))
    ocorrido_em: Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
    observacao: Mapped[str|None]=mapped_column(Text)
