from fastapi import APIRouter, Depends
from app.core.database import get_db
from app.core.dependencies import require_active_session
from app.model.estoque_model import Almoxarifado, LocalizacaoEstoque, ProdutoEstoque, SaldoEstoque
from app.schema.estoque_schema import AlmoxarifadoInput, LocalizacaoInput, LocalizacaoEdicao, ProdutoEstoqueInput, LimitesInput, PosicaoInput
from app.service.estoque_service import EstoqueService as Service

router = APIRouter(prefix="/estoque", tags=["Estoque"])


@router.get("/opcoes")
def options(db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.options(db, actor)


@router.get("/almoxarifados")
def warehouses(db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.list(db, actor, Almoxarifado)


@router.post("/almoxarifados", status_code=201)
def create_warehouse(data: AlmoxarifadoInput, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.save_warehouse(db, actor, data)


@router.put("/almoxarifados/{id}")
def edit_warehouse(id: int, data: AlmoxarifadoInput, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.save_warehouse(db, actor, data, id)


@router.delete("/almoxarifados/{id}", status_code=204)
def delete_warehouse(id: int, db=Depends(get_db), actor=Depends(require_active_session)):
    Service.remove(db, actor, Almoxarifado, id)


@router.get("/localizacoes")
def locations(almoxarifado_id: int | None = None, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.list(db, actor, LocalizacaoEstoque, almoxarifado_id=almoxarifado_id)


@router.post("/localizacoes", status_code=201)
def create_location(data: LocalizacaoInput, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.save_location(db, actor, data)


@router.put("/localizacoes/{id}")
def edit_location(id: int, data: LocalizacaoEdicao, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.save_location(db, actor, data, id)


@router.delete("/localizacoes/{id}", status_code=204)
def delete_location(id: int, db=Depends(get_db), actor=Depends(require_active_session)):
    Service.remove(db, actor, LocalizacaoEstoque, id)


@router.get("/parametros")
def configs(almoxarifado_id: int | None = None, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.list(db, actor, ProdutoEstoque, almoxarifado_id=almoxarifado_id)


@router.post("/parametros", status_code=201)
def create_config(data: ProdutoEstoqueInput, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.save_config(db, actor, data)


@router.put("/parametros/{id}")
def edit_config(id: int, data: LimitesInput, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.save_config(db, actor, data, id)


@router.delete("/parametros/{id}", status_code=204)
def delete_config(id: int, db=Depends(get_db), actor=Depends(require_active_session)):
    Service.remove(db, actor, ProdutoEstoque, id)


@router.get("/parametros/{id}/posicoes")
def positions(id: int, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.positions(db, actor, id)


@router.post("/posicoes", status_code=201)
def create_position(data: PosicaoInput, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.add_position(db, actor, data)


@router.delete("/posicoes/{id}", status_code=204)
def delete_position(id: int, db=Depends(get_db), actor=Depends(require_active_session)):
    Service.remove(db, actor, SaldoEstoque, id)


@router.get("/saldos")
def balances(almoxarifado_id: int | None = None, db=Depends(get_db), actor=Depends(require_active_session)):
    return Service.balances(db, actor, almoxarifado_id)
