from fastapi import APIRouter, Depends, Query
from app.core.database import get_db
from app.core.dependencies import require_active_session
from app.core.permissions import check
from app.data.os_data import OSData
from app.service.os_service import OSService, required, view, endereco_view, painel, aging
from app.schema.os_schema import OSInput, EnderecoInput, TransicaoInput

router=APIRouter(tags=["Ordens de serviço"])
@router.get("/clientes/{cliente}/enderecos")
def enderecos(cliente:int,db=Depends(get_db),actor=Depends(require_active_session)):
    check(db,actor,"clientes","consultar")
    required(OSData.cliente(db,cliente))
    return [endereco_view(e) for e in OSData.enderecos(db,cliente)]
@router.post("/clientes/{cliente}/enderecos",status_code=201)
def criar_endereco(cliente:int,dados:EnderecoInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return OSService.save_endereco(db,actor,cliente,dados)
@router.put("/clientes/{cliente}/enderecos/{id}")
def editar_endereco(cliente:int,id:int,dados:EnderecoInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return OSService.save_endereco(db,actor,cliente,dados,id)
@router.get("/ordens-servico/profissionais")
def profissionais(db=Depends(get_db),actor=Depends(require_active_session)):
    check(db,actor,"ordens_servico","consultar")
    return [{"id":u.id,"nome":u.nome,"perfil":u.perfil_id} for u in OSData.usuarios(db)]
@router.get("/ordens-servico")
def listar(search:str="",status:str="",offset:int=Query(0,ge=0),limit:int=Query(50,ge=1,le=100),db=Depends(get_db),actor=Depends(require_active_session)):
    check(db,actor,"ordens_servico","consultar")
    rows,total=OSData.page(db,search,status,offset,limit)
    return {"data":[view(db,r) for r in rows],"total":total}
@router.get("/ordens-servico/painel")
def painel_os(search:str="",status:str="",prioridade:str="",responsavel_id:int|None=None,atrasadas:bool=False,db=Depends(get_db),actor=Depends(require_active_session)):
    check(db,actor,"ordens_servico","consultar")
    return painel(db,search,status,prioridade,responsavel_id,atrasadas)
@router.get("/ordens-servico/{id}")
def consultar(id:int,db=Depends(get_db),actor=Depends(require_active_session)):
    check(db,actor,"ordens_servico","consultar")
    row=required(OSData.get(db,id))
    result=view(db,row,True)
    from datetime import datetime,timezone
    result.update(aging(row,OSData.historico(db,id),datetime.now(timezone.utc)))
    return result
@router.post("/ordens-servico",status_code=201)
def criar(dados:OSInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return OSService.save(db,actor,dados)
@router.put("/ordens-servico/{id}")
def editar(id:int,dados:OSInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return OSService.save(db,actor,dados,id)
@router.post("/ordens-servico/{id}/transicao")
def transicao(id:int,dados:TransicaoInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return OSService.transition(db,actor,id,dados)
