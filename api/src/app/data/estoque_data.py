from sqlalchemy import select
from app.model.estoque_model import Almoxarifado, LocalizacaoEstoque, ProdutoEstoque, SaldoEstoque
from app.model.cadastro_model import Cadastro


class EstoqueData:
    @staticmethod
    def query(model):
        return select(model).where(model.fl_delete == "0")

    @staticmethod
    def get(db, model, id, lock=False):
        q = EstoqueData.query(model).where(model.id == id)
        return db.scalar(q.with_for_update().execution_options(populate_existing=True) if lock else q)

    @staticmethod
    def list(db, model, **filters):
        q = EstoqueData.query(model)
        for field, value in filters.items():
            if value is not None:
                q = q.where(getattr(model, field) == value)
        return db.scalars(q.order_by(model.id)).all()

    @staticmethod
    def product(db, id, lock=False):
        q = EstoqueData.query(Cadastro).where(Cadastro.id == id, Cadastro.categoria == "produtos")
        return db.scalar(q.with_for_update().execution_options(populate_existing=True) if lock else q)

    @staticmethod
    def products(db):
        return db.scalars(EstoqueData.query(Cadastro).where(Cadastro.categoria == "produtos").order_by(Cadastro.nome,Cadastro.id)).all()

    @staticmethod
    def existing(db, model, **filters):
        q = select(model)
        for field, value in filters.items():
            q = q.where(getattr(model, field) == value)
        return db.scalar(q.with_for_update().execution_options(populate_existing=True))

    @staticmethod
    def has(db, model, **filters):
        q = EstoqueData.query(model)
        for field, value in filters.items():
            q = q.where(getattr(model, field) == value)
        return db.scalar(q.limit(1)) is not None
