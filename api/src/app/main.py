import os
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.core.database import get_db
from app.core.dependencies import require_active_session
from app.controller.auth_controller import router
app=FastAPI(title="Zelo360")
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("CORS_ORIGINS","http://localhost:5173").split(","),allow_methods=["GET","POST","PUT","DELETE"],allow_headers=["Authorization","Content-Type"])
app.include_router(router)
@app.get("/health")
def health(db=Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status":"ok"}
@app.get("/dashboard")
def dashboard(u=Depends(require_active_session)): return {"mensagem":"Fundação Zelo360","perfil":u.perfil_id}

from app.controller.cadastro_controller import router as cadastro_router
app.include_router(cadastro_router)

from app.controller.unidade_controller import router as unidade_router
app.include_router(unidade_router)

from app.controller.admin_controller import router as admin_router
app.include_router(admin_router)

from app.controller.permissao_controller import router as permissao_router
app.include_router(permissao_router)

from app.controller.excel_controller import router as excel_router
app.include_router(excel_router)

from app.controller.os_controller import router as os_router
app.include_router(os_router)

from app.controller.orcamento_controller import router as orcamento_router
app.include_router(orcamento_router)

from app.controller.estoque_controller import router as estoque_router
app.include_router(estoque_router)
