from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import text
from app.core.database import get_db
from app.core.dependencies import require_admin,require_active_session
from app.core.permissions import matrix,MODULES,allowed_ops
from app.data.admin_data import AdminData
router=APIRouter(tags=["Permissões"])
@router.get("/permissoes/me")
def mine(db=Depends(get_db),actor=Depends(require_active_session)): return matrix(db,actor.perfil_id)
@router.get("/admin/permissoes/{perfil}")
def get_matrix(perfil:str,db=Depends(get_db),actor=Depends(require_admin)): return matrix(db,perfil)
@router.put("/admin/permissoes/{perfil}")
def save(perfil:str,dados:dict[str,list[str]],db=Depends(get_db),actor=Depends(require_admin)):
    if perfil=="ADMIN": raise HTTPException(409,"Administrador protegido")
    p=AdminData.profile(db,perfil)
    if not p or p.fl_delete!="0": raise HTTPException(404,"Perfil inexistente")
    if any(m not in MODULES or any(o not in allowed_ops(m) for o in ops) or (ops and "consultar" not in ops) for m,ops in dados.items()): raise HTTPException(422,"Permissões inválidas; manutenção exige consulta")
    db.execute(text("DELETE FROM perfil_permissao WHERE perfil_id=:p"),{"p":perfil})
    for m,ops in dados.items():
        for o in set(ops): db.execute(text("INSERT INTO perfil_permissao VALUES (:p,:m,:o)"),{"p":perfil,"m":m,"o":o})
    db.commit()
    return matrix(db,perfil)

