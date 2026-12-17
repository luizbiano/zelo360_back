from datetime import datetime,timezone
from sqlalchemy import select
from fastapi import HTTPException
from app.core.permissions import check
from app.data.os_data import OSData
from app.data.orcamento_data import OrcamentoData
from app.model.orcamento_model import OrcamentoHistorico
from app.model.os_model import OSHistorico
from app.service.os_service import required,audit
from app.service.orcamento_fluxo import validate_transition
from app.service.orcamento_service import view

def change_budget(db,budget,actor,target,reason,now):
    validate_transition(budget.status,target,reason)
    db.add(OrcamentoHistorico(orcamento_id=budget.id,usuario_id=actor.id,usuario_nome=actor.nome,status_anterior=budget.status,status_novo=target,ocorrido_em=now,observacao=reason))
    budget.status=target
    audit(budget,actor)

def change_os(db,row,actor,target,reason,now):
    db.add(OSHistorico(os_id=row.id,status_anterior=row.status,status_novo=target,usuario_id=actor.id,ocorrido_em=now,observacao=reason))
    row.status=target
    audit(row,actor)

class OrcamentoComercial:
    @staticmethod
    def transition(db,actor,os_id,budget_id,dados):
        check(db,actor,"ordens_servico","consultar")
        check(db,actor,"ordens_servico","editar")
        check(db,actor,"orcamentos","consultar")
        target=dados.status
        check(db,actor,"orcamento_envio" if target=="ENVIADO" else "orcamento_decisao","editar")
        reason=(dados.observacao or "").strip() or None
        row=required(OSData.get(db,os_id,True))
        versions=OrcamentoData.versions(db,os_id)
        budget=required(next((v for v in versions if v.id==budget_id),None))
        validate_transition(budget.status,target,reason)
        now=datetime.now(timezone.utc)
        if target=="ENVIADO":
            if row.status not in ("ABERTA","EM_AVALIACAO"): raise HTTPException(409,"OS não permite envio nesta etapa")
            if budget.id!=versions[0].id: raise HTTPException(409,"Envie a versão mais recente")
            if any(v.status in ("ENVIADO","APROVADO") for v in versions): raise HTTPException(409,"Já existe orçamento enviado ou aprovado")
            for v in versions:
                if v.id!=budget.id and v.status=="RASCUNHO":
                    change_budget(db,v,actor,"SUBSTITUIDO","Substituído pela versão "+str(budget.versao),now)
            next_status="AGUARDANDO_APROVACAO"
        else:
            if row.status!="AGUARDANDO_APROVACAO": raise HTTPException(409,"OS não aguarda aprovação")
            next_status="APROVADA" if target=="APROVADO" else "EM_AVALIACAO"
        change_budget(db,budget,actor,target,reason,now)
        change_os(db,row,actor,next_status,f"Orçamento v{budget.versao}: {target}"+(f" — {reason}" if reason else ""),now)
        db.commit()
        db.refresh(budget)
        return {"orcamento":view(budget),"os_status":next_status}

    @staticmethod
    def history(db,actor,os_id,budget_id):
        check(db,actor,"ordens_servico","consultar")
        check(db,actor,"orcamentos","consultar")
        required(OSData.get(db,os_id))
        required(next((v for v in OrcamentoData.versions(db,os_id) if v.id==budget_id),None))
        rows=db.scalars(select(OrcamentoHistorico).where(OrcamentoHistorico.orcamento_id==budget_id).order_by(OrcamentoHistorico.id)).all()
        return [{k:getattr(v,k) for k in ("id","usuario_id","usuario_nome","status_anterior","status_novo","ocorrido_em","observacao")} for v in rows]
