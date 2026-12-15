from fastapi import APIRouter, Depends
from app.core.database import get_db
from app.core.dependencies import current_user
from app.schema.auth_schema import Login, AlterarSenha
from app.service.auth_service import AuthService
router=APIRouter(prefix="/auth",tags=["Auth"])
@router.post("/login")
def login(dados:Login,db=Depends(get_db)): return AuthService.login(db,dados)
@router.get("/me")
def me(u=Depends(current_user)): return {"id":u.id,"nome":u.nome,"email":u.email,"perfil":u.perfil_id,"alterar_senha":u.alterar_senha}
@router.post("/alterar-senha",status_code=204)
def change(dados:AlterarSenha,u=Depends(current_user),db=Depends(get_db)): AuthService.change(db,u,dados)

from pydantic import BaseModel,Field
from fastapi import BackgroundTasks
from app.service.recovery_service import RecoveryService
from app.core.database import get_db
class RecoveryRequest(BaseModel):
    email:str=Field(max_length=254)
class RecoveryConfirm(BaseModel):
    token:str=Field(min_length=20,max_length=128)
    senha:str=Field(min_length=12,max_length=128)
def recover_background(email):
    session=get_db()
    db=next(session)
    try: RecoveryService.request(db,email)
    finally: session.close()
@router.post("/recuperar")
def recover(dados:RecoveryRequest,tasks:BackgroundTasks):
    tasks.add_task(recover_background,dados.email)
    return {"message":"Se a conta existir, enviaremos instruções."}
@router.post("/recuperar/confirmar",status_code=204)
def confirm(dados:RecoveryConfirm,db=Depends(get_db)):
    RecoveryService.confirm(db,dados.token,dados.senha)
