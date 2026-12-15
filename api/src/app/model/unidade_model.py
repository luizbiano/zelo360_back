from sqlalchemy import String
from sqlalchemy.orm import Mapped,mapped_column
from app.core.database import Base
from app.model.base_model import AuditModel
class Unidade(AuditModel,Base):
    __tablename__="unidade_medida"
    sigla: Mapped[str]=mapped_column(String(20),primary_key=True)
    descricao: Mapped[str]=mapped_column(String(200))
