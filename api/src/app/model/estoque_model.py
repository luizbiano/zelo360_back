from decimal import Decimal
from sqlalchemy import CheckConstraint, ForeignKey, ForeignKeyConstraint, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.model.base_model import AuditModel


class Almoxarifado(AuditModel, Base):
    __tablename__ = "almoxarifado"
    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(30), unique=True)
    nome: Mapped[str] = mapped_column(String(120))
    endereco: Mapped[str | None] = mapped_column(String(300))


class LocalizacaoEstoque(AuditModel, Base):
    __tablename__ = "estoque_localizacao"
    __table_args__ = (UniqueConstraint("almoxarifado_id", "codigo"), UniqueConstraint("id", "almoxarifado_id"))
    id: Mapped[int] = mapped_column(primary_key=True)
    almoxarifado_id: Mapped[int] = mapped_column(ForeignKey("almoxarifado.id"), index=True)
    codigo: Mapped[str] = mapped_column(String(40))
    descricao: Mapped[str] = mapped_column(String(120))


class ProdutoEstoque(AuditModel, Base):
    __tablename__ = "estoque_produto"
    __table_args__ = (
        UniqueConstraint("produto_id", "almoxarifado_id"),
        UniqueConstraint("id", "almoxarifado_id"),
        CheckConstraint("minimo >= 0 AND (maximo IS NULL OR maximo >= minimo)", name="ck_estoque_limites"),
        CheckConstraint("custo_medio >= 0", name="ck_estoque_custo"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    produto_id: Mapped[int] = mapped_column(ForeignKey("cadastro.id"), index=True)
    almoxarifado_id: Mapped[int] = mapped_column(ForeignKey("almoxarifado.id"), index=True)
    minimo: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0)
    maximo: Mapped[Decimal | None] = mapped_column(Numeric(15, 3))
    custo_medio: Mapped[Decimal] = mapped_column(Numeric(18, 6), default=0)


class SaldoEstoque(AuditModel, Base):
    __tablename__ = "estoque_saldo"
    __table_args__ = (
        ForeignKeyConstraint(["produto_estoque_id", "almoxarifado_id"], ["estoque_produto.id", "estoque_produto.almoxarifado_id"]),
        ForeignKeyConstraint(["localizacao_id", "almoxarifado_id"], ["estoque_localizacao.id", "estoque_localizacao.almoxarifado_id"]),
        UniqueConstraint("produto_estoque_id", "localizacao_id"),
        CheckConstraint("fisico >= 0 AND reservado >= 0 AND reservado <= fisico", name="ck_estoque_saldo"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    produto_estoque_id: Mapped[int] = mapped_column(index=True)
    almoxarifado_id: Mapped[int] = mapped_column()
    localizacao_id: Mapped[int] = mapped_column(index=True)
    fisico: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0)
    reservado: Mapped[Decimal] = mapped_column(Numeric(15, 3), default=0)

    @property
    def disponivel(self) -> Decimal:
        return self.fisico - self.reservado
