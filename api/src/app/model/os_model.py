from datetime import datetime
from sqlalchemy import String, ForeignKey, ForeignKeyConstraint, UniqueConstraint, CheckConstraint, DateTime, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.model.base_model import AuditModel

class ClienteEndereco(AuditModel, Base):
    __tablename__ = "cliente_endereco"
    __table_args__ = (UniqueConstraint("id", "cliente_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("cadastro.id"), index=True)
    nome: Mapped[str] = mapped_column(String(100))
    endereco: Mapped[str] = mapped_column(String(300))

class OSSequencia(Base):
    __tablename__ = "os_sequencia"
    ano: Mapped[int] = mapped_column(primary_key=True)
    ultimo: Mapped[int] = mapped_column()

class OrdemServico(AuditModel, Base):
    __tablename__ = "ordem_servico"
    __table_args__ = (
        ForeignKeyConstraint(["endereco_id", "cliente_id"], ["cliente_endereco.id", "cliente_endereco.cliente_id"]),
        CheckConstraint("prioridade IN ('BAIXA','NORMAL','ALTA','URGENTE')"),
        CheckConstraint("status IN ('ABERTA','EM_AVALIACAO','AGUARDANDO_APROVACAO','APROVADA','EM_EXECUCAO','CONCLUIDA','ENCERRADA','CANCELADA')"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[str] = mapped_column(String(24), unique=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("cadastro.id"), index=True)
    endereco_id: Mapped[int] = mapped_column()
    endereco_execucao: Mapped[str] = mapped_column(String(300))
    responsavel_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"))
    descricao: Mapped[str] = mapped_column(Text)
    prioridade: Mapped[str] = mapped_column(String(12), default="NORMAL")
    status: Mapped[str] = mapped_column(String(30), default="ABERTA", index=True)
    exige_orcamento: Mapped[bool] = mapped_column(default=True)
    prazo_previsto: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

class OSExecutor(AuditModel, Base):
    __tablename__ = "os_executor"
    os_id: Mapped[int] = mapped_column(ForeignKey("ordem_servico.id"), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"), primary_key=True)

class OSHistorico(Base):
    __tablename__ = "os_historico"
    id: Mapped[int] = mapped_column(primary_key=True)
    os_id: Mapped[int] = mapped_column(ForeignKey("ordem_servico.id"), index=True)
    status_anterior: Mapped[str | None] = mapped_column(String(30))
    status_novo: Mapped[str] = mapped_column(String(30))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    ocorrido_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    observacao: Mapped[str | None] = mapped_column(Text)

class OSAlteracao(Base):
    __tablename__="os_alteracao"
    id: Mapped[int]=mapped_column(primary_key=True)
    os_id: Mapped[int]=mapped_column(ForeignKey("ordem_servico.id"),index=True)
    usuario_id: Mapped[int]=mapped_column(ForeignKey("usuario.id"))
    usuario_nome: Mapped[str]=mapped_column(String(200))
    ocorrido_em: Mapped[datetime]=mapped_column(DateTime(timezone=True))
    campo: Mapped[str]=mapped_column(String(60))
    anterior: Mapped[dict]=mapped_column(JSON)
    novo: Mapped[dict]=mapped_column(JSON)
