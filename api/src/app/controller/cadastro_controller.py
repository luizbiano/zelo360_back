from fastapi import APIRouter,Depends,Query,HTTPException
from app.core.database import get_db
from app.core.dependencies import require_active_session
from app.data.cadastro_data import CadastroData
from app.service.cadastro_service import CadastroService,authorize
from app.data.unidade_data import UnidadeData
from app.core.permissions import check
from app.schema.cadastro_schema import CadastroInput,CadastroResponse
router=APIRouter(prefix="/cadastros",tags=["Cadastros"])
@router.get("/unidades")
def unidades(db=Depends(get_db),actor=Depends(require_active_session)):
    return [u.sigla for u in UnidadeData.list(db)]
@router.get("/{categoria}/page")
def page(categoria:str,search:str="",offset:int=Query(0,ge=0),limit:int=Query(50,ge=1,le=100),db=Depends(get_db),actor=Depends(require_active_session)):
    check(db,actor,categoria,'consultar')
    rows,total=CadastroData.page(db,categoria,search,offset,limit)
    return {"data":[CadastroResponse.model_validate(r) for r in rows],"total":total,"offset":offset,"limit":limit}
@router.post("/{categoria}",response_model=CadastroResponse,status_code=201)
def create(categoria:str,dados:CadastroInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return CadastroService.save(db,actor,categoria,dados)
@router.put("/{categoria}/{id}",response_model=CadastroResponse)
def update(categoria:str,id:int,dados:CadastroInput,db=Depends(get_db),actor=Depends(require_active_session)):
    return CadastroService.save(db,actor,categoria,dados,id)
@router.delete("/{categoria}/{id}",status_code=204)
def delete(categoria:str,id:int,db=Depends(get_db),actor=Depends(require_active_session)):
    CadastroService.delete(db,actor,categoria,id)
