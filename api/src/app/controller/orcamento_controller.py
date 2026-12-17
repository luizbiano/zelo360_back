from fastapi import APIRouter,Depends
from app.core.database import get_db
from app.core.dependencies import require_active_session
from app.core.permissions import check
from app.data.orcamento_data import OrcamentoData
from app.service.orcamento_service import OrcamentoService
from app.schema.orcamento_schema import OrcamentoInput
router=APIRouter(tags=["Orçamentos"])
@router.get("/orcamentos/catalogo")
def catalogo(db=Depends(get_db),actor=Depends(require_active_session)):
    check(db,actor,"orcamentos","consultar")
    return [{"id":c.id,"nome":c.nome,"tipo":c.categoria,"unidade":c.unidade,"preco":c.preco} for c in OrcamentoData.catalog(db)]
@router.get("/ordens-servico/{os_id}/orcamentos")
def listar(os_id:int,db=Depends(get_db),actor=Depends(require_active_session)):
    return OrcamentoService.list(db,actor,os_id)
@router.post("/ordens-servico/{os_id}/orcamentos",status_code=201)
def criar(os_id:int,dados:OrcamentoInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return OrcamentoService.create(db,actor,os_id,dados)

from app.schema.orcamento_schema import DecisaoInput
from app.service.orcamento_comercial import OrcamentoComercial
@router.post("/ordens-servico/{os_id}/orcamentos/{budget_id}/transicao")
def transicao(os_id:int,budget_id:int,dados:DecisaoInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return OrcamentoComercial.transition(db,actor,os_id,budget_id,dados)
@router.get("/ordens-servico/{os_id}/orcamentos/{budget_id}/historico")
def historico(os_id:int,budget_id:int,db=Depends(get_db),actor=Depends(require_active_session)):
    return OrcamentoComercial.history(db,actor,os_id,budget_id)
