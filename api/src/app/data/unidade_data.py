from sqlalchemy import select
from app.model.unidade_model import Unidade
class UnidadeData:
    @staticmethod
    def list(db,search=""):
        return db.scalars(select(Unidade).where(Unidade.fl_delete=="0", (Unidade.sigla.ilike("%"+search+"%") | Unidade.descricao.ilike("%"+search+"%"))).order_by(Unidade.sigla)).all()
    @staticmethod
    def get(db,sigla):
        return db.get(Unidade,sigla,with_for_update=True)
