from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.model.base_model import AuditModel
class Perfil(AuditModel, Base):
    __tablename__ = "perfil"
    id: Mapped[str] = mapped_column(String(30), primary_key=True)
    descricao: Mapped[str]
class Usuario(AuditModel, Base):
    __tablename__ = "usuario"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    senha: Mapped[str]
    perfil_id: Mapped[str] = mapped_column(ForeignKey("perfil.id"))
    alterar_senha: Mapped[bool] = mapped_column(default=True)
    token_version: Mapped[int] = mapped_column(default=0)
