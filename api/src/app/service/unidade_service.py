from fastapi import HTTPException
from sqlalchemy import select,func
from sqlalchemy.exc import IntegrityError
from datetime import datetime,timezone
from app.data.unidade_data import UnidadeData
from app.core.permissions import check
from app.model.unidade_model import Unidade
from app.model.cadastro_model import Cadastro
class UnidadeService:
    @staticmethod
    def authorize(actor):
        if actor.perfil_id not in {"ADMIN","GESTOR"}: raise HTTPException(403,"Acesso restrito")
    @staticmethod
    def save(db,actor,dados,sigla=None,*,commit=True):
        check(db,actor,'unidades','incluir' if sigla is None else 'editar')
        code=dados.sigla.strip().upper()
        desc=dados.descricao.strip()
        if not code or not desc or any(c.isspace() for c in code) or "/" in code: raise HTTPException(422,"Sigla ou descrição inválida")
        if sigla is not None and sigla!=code: raise HTTPException(422,"A sigla não pode ser alterada")
        row=UnidadeData.get(db,code)
        if sigla is None:
            if row and row.fl_delete=="0": raise HTTPException(409,"Sigla já cadastrada")
            if row:
                row.fl_delete="0";row.dt_delete=None;row.usr_delete=None
            else: row=Unidade(sigla=code,usr_inclusao=actor.email)
        elif not row or row.fl_delete!="0": raise HTTPException(404,"Unidade não encontrada")
        row.descricao=desc;row.usr_modificacao=actor.email
        db.add(row)
        try:
            if commit: db.commit()
            else: db.flush()
        except IntegrityError:
            db.rollback();raise HTTPException(409,"Sigla já cadastrada")
        db.refresh(row);return row
    @staticmethod
    def delete(db,actor,sigla):
        check(db,actor,'unidades','excluir')
        row=UnidadeData.get(db,sigla)
        if not row or row.fl_delete!="0": raise HTTPException(404,"Unidade não encontrada")
        if db.scalar(select(Cadastro.id).where(Cadastro.categoria.in_(["produtos","servicos"]),Cadastro.fl_delete=="0",func.upper(func.trim(Cadastro.unidade))==sigla).limit(1)): raise HTTPException(409,"Unidade vinculada a produtos ou serviços")
        row.fl_delete="1";row.dt_delete=datetime.now(timezone.utc);row.usr_delete=actor.email;row.usr_modificacao=actor.email
        db.commit()
