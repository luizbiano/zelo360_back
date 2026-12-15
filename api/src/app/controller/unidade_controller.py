from fastapi import APIRouter,Depends
from app.core.database import get_db
from app.core.dependencies import require_active_session
from app.data.unidade_data import UnidadeData
from app.core.permissions import matrix
from app.service.unidade_service import UnidadeService
from app.schema.unidade_schema import UnidadeInput,UnidadeResponse
router=APIRouter(prefix="/unidades",tags=["Unidades de medida"])
@router.get("/",response_model=list[UnidadeResponse])
def list_units(search:str="",db=Depends(get_db),actor=Depends(require_active_session)):
    from fastapi import HTTPException
    perms=matrix(db,actor.perfil_id)
    if not any('consultar' in perms.get(m,[]) for m in ['unidades','servicos','produtos']): raise HTTPException(403,'Permissão insuficiente')
    return UnidadeData.list(db,search)
@router.post("/",response_model=UnidadeResponse,status_code=201)
def create(dados:UnidadeInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return UnidadeService.save(db,actor,dados)
@router.put("/{sigla}",response_model=UnidadeResponse)
def update(sigla:str,dados:UnidadeInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return UnidadeService.save(db,actor,dados,sigla)
@router.delete("/{sigla}",status_code=204)
def delete(sigla:str,db=Depends(get_db),actor=Depends(require_active_session)):
    UnidadeService.delete(db,actor,sigla)
