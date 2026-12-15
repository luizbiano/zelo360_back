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
from fastapi import BackgroundTasks,Request,HTTPException
from sqlalchemy import text
from app.core.security import secret
import hmac,hashlib
def recovery_limit(db,request):
    ip=request.client.host if request.client else 'unknown'
    key=hmac.new(secret().encode(),ip.encode(),hashlib.sha256).hexdigest()
    db.execute(text('SELECT pg_advisory_xact_lock(hashtext(:key))'),{'key':key})
    db.execute(text("DELETE FROM recovery_attempt WHERE criado_em < now() - interval '1 hour'"))
    count=db.scalar(text('SELECT count(*) FROM recovery_attempt WHERE origem=:key'),{'key':key})
    if count>=10: db.rollback();raise HTTPException(429,'Muitas solicitações. Tente novamente mais tarde.')
    db.execute(text('INSERT INTO recovery_attempt(origem) VALUES (:key)'),{'key':key});db.commit()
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
def recover(dados:RecoveryRequest,tasks:BackgroundTasks,request:Request,db=Depends(get_db)):
    recovery_limit(db,request)
    tasks.add_task(recover_background,dados.email)
    return {"message":"Se a conta existir, enviaremos instruções."}
@router.post("/recuperar/confirmar",status_code=204)
def confirm(dados:RecoveryConfirm,db=Depends(get_db)):
    RecoveryService.confirm(db,dados.token,dados.senha)
