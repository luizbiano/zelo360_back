from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import DateTime, func
from datetime import datetime
class AuditModel:
    dt_inclusao: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    dt_modificacao: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    usr_inclusao: Mapped[str]
    usr_modificacao: Mapped[str]
    fl_delete: Mapped[str] = mapped_column(default="0")
    dt_delete: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    usr_delete: Mapped[str | None]
