import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from app.core.database import get_db
from app.core.security import secret
from app.data.usuario_data import UsuarioData
bearer=HTTPBearer()
def current_user(credentials=Depends(bearer),db=Depends(get_db)):
    try:
        payload=jwt.decode(credentials.credentials,secret(),algorithms=["HS256"],options={"require":["exp","sub","ver"]})
        u=UsuarioData.by_id(db,int(payload["sub"]))
        if u and u.token_version==payload["ver"]: return u
    except (jwt.InvalidTokenError,ValueError,KeyError): pass
    raise HTTPException(401,"Sessão inválida")
def require_active_session(u=Depends(current_user)):
    if u.alterar_senha: raise HTTPException(403,"Altere sua senha")
    return u
def require_admin(u=Depends(require_active_session)):
    if u.perfil_id!="ADMIN": raise HTTPException(403,"Acesso restrito")
    return u
