from sqlalchemy import select
from app.model.usuario_model import Usuario,Perfil
class AdminData:
    @staticmethod
    def users(db,search=""):
        return db.scalars(select(Usuario).where(Usuario.fl_delete=="0",(Usuario.nome.ilike("%"+search+"%")|Usuario.email.ilike("%"+search+"%"))).order_by(Usuario.nome)).all()
    @staticmethod
    def profiles(db):
        return db.scalars(select(Perfil).where(Perfil.fl_delete=="0").order_by(Perfil.descricao)).all()
    @staticmethod
    def user(db,id):
        return db.get(Usuario,id,with_for_update=True)
    @staticmethod
    def profile(db,id):
        return db.get(Perfil,id,with_for_update=True)
