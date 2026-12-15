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
