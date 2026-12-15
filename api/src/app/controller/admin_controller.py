from fastapi import APIRouter,Depends
from app.core.database import get_db
from app.core.dependencies import require_admin
from app.data.admin_data import AdminData
from app.service.admin_service import AdminService,user_view,profile_view
from app.schema.admin_schema import UserInput,UserCreate,ResetPassword,ProfileInput
router=APIRouter(prefix="/admin",tags=["Administração"])
@router.get("/usuarios")
def users(search:str="",db=Depends(get_db),actor=Depends(require_admin)): return [user_view(u) for u in AdminData.users(db,search)]
@router.post("/usuarios",status_code=201)
def create_user(dados:UserCreate,db=Depends(get_db),actor=Depends(require_admin)): return AdminService.save_user(db,actor,dados)
@router.put("/usuarios/{id}")
def update_user(id:int,dados:UserInput,db=Depends(get_db),actor=Depends(require_admin)): return AdminService.save_user(db,actor,dados,id)
@router.delete("/usuarios/{id}",status_code=204)
def delete_user(id:int,db=Depends(get_db),actor=Depends(require_admin)): AdminService.delete_user(db,actor,id)
@router.post("/usuarios/{id}/reset",status_code=204)
def reset(id:int,dados:ResetPassword,db=Depends(get_db),actor=Depends(require_admin)): AdminService.reset(db,actor,id,dados)
@router.get("/perfis")
def profiles(db=Depends(get_db),actor=Depends(require_admin)): return [profile_view(p) for p in AdminData.profiles(db)]
@router.post("/perfis",status_code=201)
def create_profile(dados:ProfileInput,db=Depends(get_db),actor=Depends(require_admin)): return AdminService.save_profile(db,actor,dados)
@router.put("/perfis/{id}")
def update_profile(id:str,dados:ProfileInput,db=Depends(get_db),actor=Depends(require_admin)): return AdminService.save_profile(db,actor,dados,id)
@router.delete("/perfis/{id}",status_code=204)
def delete_profile(id:str,db=Depends(get_db),actor=Depends(require_admin)): AdminService.delete_profile(db,actor,id)
