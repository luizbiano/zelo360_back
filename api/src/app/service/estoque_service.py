from datetime import datetime, timezone
from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from app.core.permissions import check, matrix
from app.data.estoque_data import EstoqueData as Data
from app.model.estoque_model import Almoxarifado, LocalizacaoEstoque, ProdutoEstoque, SaldoEstoque

MODULES = {
    Almoxarifado: "almoxarifados",
    LocalizacaoEstoque: "estoque_localizacoes",
    ProdutoEstoque: "estoque_parametros",
    SaldoEstoque: "estoque_saldos",
}


def required(row):
    if row is None:
        raise HTTPException(404, "Registro ativo não encontrado")
    return row


def normalize_code(value, limit):
    code = value.strip().upper()
    if not code or len(code) > limit:
        raise HTTPException(422, "Código inválido")
    return code


def audit(row, actor):
    if not row.usr_inclusao:
        row.usr_inclusao = actor.email
    row.usr_modificacao = actor.email


def save(db, row):
    db.add(row)
    try:
        db.commit()
        db.refresh(row)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Registro duplicado ou vínculo inválido")
    return row


def deactivate(db, row, actor):
    row.fl_delete = "1"
    row.dt_delete = datetime.now(timezone.utc)
    row.usr_delete = actor.email
    audit(row, actor)
    save(db, row)


def activate(row):
    row.fl_delete = "0"
    row.dt_delete = None
    row.usr_delete = None


def view(row, *fields):
    return {key: getattr(row,key) for key in ("id", *fields, "usr_inclusao", "usr_modificacao", "dt_inclusao", "dt_modificacao")}


def warehouse_view(row):
    return view(row, "codigo","nome","endereco")


def location_view(row):
    return view(row, "almoxarifado_id","codigo","descricao")


def config_view(row):
    return {**view(row, "produto_id","almoxarifado_id"),
            "minimo": str(row.minimo), "maximo": str(row.maximo) if row.maximo is not None else None}


def position_view(row):
    return view(row, "produto_estoque_id","almoxarifado_id","localizacao_id")


def balance_view(row):
    return {**position_view(row), "fisico": str(row.fisico), "reservado": str(row.reservado),
            "disponivel": str(row.disponivel)}


class EstoqueService:
    @staticmethod
    def options(db, actor):
        permissions = matrix(db, actor.perfil_id)
        if not any("consultar" in permissions.get(m, []) for m in MODULES.values()):
            raise HTTPException(403, "Permissão insuficiente")
        return {
            "almoxarifados": [{"id": r.id, "codigo": r.codigo, "nome": r.nome} for r in Data.list(db, Almoxarifado)],
            "localizacoes": [{"id": r.id, "almoxarifado_id": r.almoxarifado_id, "codigo": r.codigo, "descricao": r.descricao} for r in Data.list(db, LocalizacaoEstoque)],
            "produtos": [{"id": r.id, "nome": r.nome, "unidade": r.unidade} for r in Data.products(db)],
        }

    @staticmethod
    def list(db, actor, model, **filters):
        check(db, actor, MODULES[model], "consultar")
        serializer = {Almoxarifado: warehouse_view, LocalizacaoEstoque: location_view, ProdutoEstoque: config_view}[model]
        return [serializer(r) for r in Data.list(db, model, **filters)]

    @staticmethod
    def save_warehouse(db, actor, data, id=None):
        check(db, actor, "almoxarifados", "incluir" if id is None else "editar")
        row = Almoxarifado() if id is None else required(Data.get(db, Almoxarifado, id, True))
        row.codigo = normalize_code(data.codigo, 30)
        row.nome = data.nome
        row.endereco = (data.endereco.strip() or None) if data.endereco else None
        audit(row, actor)
        return warehouse_view(save(db, row))

    @staticmethod
    def save_location(db, actor, data, id=None):
        check(db, actor, "estoque_localizacoes", "incluir" if id is None else "editar")
        warehouse_id = data.almoxarifado_id if id is None else required(Data.get(db, LocalizacaoEstoque, id)).almoxarifado_id
        required(Data.get(db, Almoxarifado, warehouse_id, True))
        row = LocalizacaoEstoque(almoxarifado_id=warehouse_id) if id is None else required(Data.get(db, LocalizacaoEstoque, id, True))
        row.codigo = normalize_code(data.codigo, 40)
        row.descricao = data.descricao
        audit(row, actor)
        return location_view(save(db, row))

    @staticmethod
    def save_config(db, actor, data, id=None):
        check(db, actor, "estoque_parametros", "incluir" if id is None else "editar")
        if id is None:
            required(Data.product(db, data.produto_id, True))
            required(Data.get(db, Almoxarifado, data.almoxarifado_id, True))
            row = Data.existing(db, ProdutoEstoque, produto_id=data.produto_id, almoxarifado_id=data.almoxarifado_id)
            if row and row.fl_delete == "0":
                raise HTTPException(409, "Produto já parametrizado neste almoxarifado")
            if row is None:
                row = ProdutoEstoque(produto_id=data.produto_id, almoxarifado_id=data.almoxarifado_id, custo_medio=Decimal("0"))
            else:
                activate(row)
        else:
            old = required(Data.get(db, ProdutoEstoque, id))
            required(Data.get(db, Almoxarifado, old.almoxarifado_id, True))
            row = required(Data.get(db, ProdutoEstoque, id, True))
        row.minimo, row.maximo = data.minimo, data.maximo
        audit(row, actor)
        return config_view(save(db, row))

    @staticmethod
    def positions(db, actor, config_id):
        check(db, actor, "estoque_parametros", "consultar")
        required(Data.get(db, ProdutoEstoque, config_id))
        return [position_view(r) for r in Data.list(db, SaldoEstoque, produto_estoque_id=config_id)]

    @staticmethod
    def add_position(db, actor, data):
        check(db, actor, "estoque_parametros", "editar")
        config = required(Data.get(db, ProdutoEstoque, data.produto_estoque_id))
        required(Data.get(db, Almoxarifado, config.almoxarifado_id, True))
        config = required(Data.get(db, ProdutoEstoque, config.id, True))
        location = required(Data.get(db, LocalizacaoEstoque, data.localizacao_id, True))
        if location.almoxarifado_id != config.almoxarifado_id:
            raise HTTPException(422, "Localização pertence a outro almoxarifado")
        row = Data.existing(db, SaldoEstoque, produto_estoque_id=config.id, localizacao_id=location.id)
        if row and row.fl_delete == "0":
            raise HTTPException(409, "Localização já vinculada ao produto")
        if row is None:
            row = SaldoEstoque(produto_estoque_id=config.id, almoxarifado_id=config.almoxarifado_id, localizacao_id=location.id, fisico=Decimal("0"), reservado=Decimal("0"))
        else:
            activate(row)
        audit(row, actor)
        return position_view(save(db, row))

    @staticmethod
    def remove(db, actor, model, id):
        # Posições são vínculos cadastrais; não é uma operação de movimentação.
        check(db, actor, "estoque_parametros" if model is SaldoEstoque else MODULES[model], "excluir")
        row = required(Data.get(db, model, id))
        warehouse_id = row.id if model is Almoxarifado else row.almoxarifado_id
        required(Data.get(db, Almoxarifado, warehouse_id, True))
        row = required(Data.get(db, model, id, True))
        linked = (
            model is Almoxarifado and (Data.has(db, LocalizacaoEstoque, almoxarifado_id=id) or Data.has(db, ProdutoEstoque, almoxarifado_id=id))
            or model is LocalizacaoEstoque and Data.has(db, SaldoEstoque, localizacao_id=id)
            or model is ProdutoEstoque and Data.has(db, SaldoEstoque, produto_estoque_id=id)
            or model is SaldoEstoque and (row.fisico != 0 or row.reservado != 0)
        )
        if linked:
            raise HTTPException(409, "Existem vínculos ativos ou saldo nesta posição")
        deactivate(db, row, actor)

    @staticmethod
    def balances(db, actor, warehouse_id=None):
        check(db, actor, "estoque_saldos", "consultar")
        configs = Data.list(db, ProdutoEstoque, almoxarifado_id=warehouse_id)
        positions = Data.list(db, SaldoEstoque, almoxarifado_id=warehouse_id)
        grouped = {}
        for position in positions:
            grouped.setdefault(position.produto_estoque_id, []).append(position)
        result = []
        for config in configs:
            rows = grouped.get(config.id, [])
            physical = sum((r.fisico for r in rows), Decimal("0"))
            reserved = sum((r.reservado for r in rows), Decimal("0"))
            result.append({**config_view(config), "custo_medio": str(config.custo_medio),
                           "fisico": str(physical), "reservado": str(reserved), "disponivel": str(physical-reserved),
                           "posicoes": [balance_view(r) for r in rows]})
        return result
