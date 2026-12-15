from sqlalchemy import select,func
from app.model.cadastro_model import Cadastro
class CadastroData:
    @staticmethod
    def query(categoria):
        return select(Cadastro).where(Cadastro.categoria==categoria,Cadastro.fl_delete=="0")
    @staticmethod
    def get(db,categoria,id):
        return db.scalar(CadastroData.query(categoria).where(Cadastro.id==id))
    @staticmethod
    def page(db,categoria,search,offset,limit):
        q=CadastroData.query(categoria).where(Cadastro.nome.ilike("%"+search+"%"))
        return db.scalars(q.order_by(Cadastro.nome,Cadastro.id).offset(offset).limit(limit)).all(),db.scalar(select(func.count()).select_from(q.subquery()))
