from sqlalchemy import select
from app.model.orcamento_model import Orcamento
from app.model.cadastro_model import Cadastro
class OrcamentoData:
    @staticmethod
    def versions(db,os_id):
        return db.scalars(select(Orcamento).where(Orcamento.os_id==os_id,Orcamento.fl_delete=="0").order_by(Orcamento.versao.desc())).all()
    @staticmethod
    def catalog(db):
        return db.scalars(select(Cadastro).where(Cadastro.categoria.in_(["servicos","produtos"]),Cadastro.fl_delete=="0").order_by(Cadastro.nome)).all()
