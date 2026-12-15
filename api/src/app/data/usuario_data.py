from sqlalchemy import select
from app.model.usuario_model import Usuario
class UsuarioData:
    @staticmethod
    def by_email(db,email):
        return db.scalar(select(Usuario).where(Usuario.email==email.strip().lower(),Usuario.fl_delete=="0"))
    @staticmethod
    def by_id(db,id):
        return db.scalar(select(Usuario).where(Usuario.id==id,Usuario.fl_delete=="0"))
