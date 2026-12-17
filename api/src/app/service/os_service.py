from datetime import datetime, timezone
from sqlalchemy import select
from zoneinfo import ZoneInfo
from fastapi import HTTPException
from app.core.permissions import check
from app.data.os_data import OSData
from app.data.os_sequence import next_number
from app.model.os_model import OrdemServico, ClienteEndereco, OSExecutor, OSHistorico, OSAlteracao
from app.model.cadastro_model import Cadastro
from app.model.usuario_model import Usuario

def required(row):
    if row is None: raise HTTPException(404,"Registro não encontrado")
    return row

def clean(value):
    if not value.strip(): raise HTTPException(422,"Texto obrigatório")
    return value.strip()

def audit(row,actor):
    row.usr_modificacao=actor.email
    if not row.usr_inclusao: row.usr_inclusao=actor.email

def endereco_view(row):
    return {"id":row.id,"cliente_id":row.cliente_id,"nome":row.nome,"endereco":row.endereco}

def view(db,row,detail=False):
    cliente=db.get(Cadastro,row.cliente_id)
    resp=db.get(Usuario,row.responsavel_id) if row.responsavel_id else None
    result={k:getattr(row,k) for k in ("id","numero","cliente_id","endereco_id","endereco_execucao","responsavel_id","descricao","prioridade","status","exige_orcamento","prazo_previsto","dt_inclusao","dt_modificacao")}
    result.update(cliente=cliente.nome,responsavel=resp.nome if resp else None)
    if detail:
        result["executores"]=[e.usuario_id for e in OSData.executores(db,row.id) if e.fl_delete=="0"]
        result["historico"]=[{k:getattr(e,k) for k in ("id","status_anterior","status_novo","usuario_id","ocorrido_em","observacao")} for e in OSData.historico(db,row.id)]
        result["alteracoes"]=[{k:getattr(a,k) for k in ("id","campo","anterior","novo","usuario_nome","ocorrido_em")} for a in db.scalars(select(OSAlteracao).where(OSAlteracao.os_id==row.id).order_by(OSAlteracao.id.desc())).all()]
    return result

def snapshot(db,row):
    def name(model,id):
        obj=db.get(model,id) if id else None
        return obj.nome if obj else None
    return {"cliente":name(Cadastro,row.cliente_id),"endereco":row.endereco_execucao,
            "endereco_id":row.endereco_id,"cliente_id":row.cliente_id,
            "responsavel":name(Usuario,row.responsavel_id),"responsavel_id":row.responsavel_id,
            "executores":[{"id":e.usuario_id,"nome":name(Usuario,e.usuario_id)} for e in sorted(OSData.executores(db,row.id),key=lambda e:e.usuario_id) if e.fl_delete=="0"],
            "descricao":row.descricao,"prioridade":row.prioridade,"exige_orcamento":row.exige_orcamento,
            "prazo_previsto":row.prazo_previsto.astimezone(timezone.utc).isoformat() if row.prazo_previsto else None}

def changes(before,after):
    return [(k,before[k],v) for k,v in after.items() if before[k]!=v]

class OSService:
    @staticmethod
    def save_endereco(db,actor,cliente,dados,id=None):
        check(db,actor,"clientes","editar")
        required(OSData.cliente(db,cliente))
        row=required(OSData.endereco(db,cliente,id)) if id else ClienteEndereco(cliente_id=cliente)
        row.nome=clean(dados.nome);row.endereco=clean(dados.endereco)
        audit(row,actor);db.add(row);db.commit();db.refresh(row)
        return endereco_view(row)
    @staticmethod
    def save(db,actor,dados,id=None):
        check(db,actor,"ordens_servico","editar" if id else "incluir")
        required(OSData.cliente(db,dados.cliente_id))
        endereco=required(OSData.endereco(db,dados.cliente_id,dados.endereco_id))
        usuarios={u.id for u in OSData.usuarios(db)}
        if not set(dados.executores).issubset(usuarios) or (dados.responsavel_id is not None and dados.responsavel_id not in usuarios):
            raise HTTPException(422,"Profissional inválido")
        now=datetime.now(timezone.utc)
        row=required(OSData.get(db,id,True)) if id else OrdemServico(numero=next_number(db,now.astimezone(ZoneInfo("America/Sao_Paulo")).year),status="ABERTA")
        if row.status not in ("ABERTA","EM_AVALIACAO"): raise HTTPException(409,"OS não editável nesta etapa")
        before=snapshot(db,row) if id else None
        for k,v in dados.model_dump(exclude={"executores"}).items(): setattr(row,k,v)
        row.descricao=clean(row.descricao)
        row.endereco_execucao=endereco.endereco
        audit(row,actor);db.add(row);db.flush()
        existing={e.usuario_id:e for e in OSData.executores(db,row.id)}
        for uid in set(dados.executores)|set(existing):
            e=existing.get(uid) or OSExecutor(os_id=row.id,usuario_id=uid)
            active=uid in dados.executores
            e.fl_delete="0" if active else "1"
            e.dt_delete=None if active else now
            e.usr_delete=None if active else actor.email
            audit(e,actor);db.add(e)
        db.flush()
        if before is not None:
            for campo,anterior,novo in changes(before,snapshot(db,row)):
                db.add(OSAlteracao(os_id=row.id,usuario_id=actor.id,usuario_nome=actor.nome,ocorrido_em=now,campo=campo,anterior={"valor":anterior},novo={"valor":novo}))
        if id is None: db.add(OSHistorico(os_id=row.id,status_novo="ABERTA",usuario_id=actor.id,ocorrido_em=now))
        db.commit();db.refresh(row)
        return view(db,row,True)
    @staticmethod
    def transition(db,actor,id,dados):
        from app.data.orcamento_data import OrcamentoData
        from app.service.orcamento_comercial import change_budget
        from app.service.os_liberacao import validate_release
        check(db,actor,"ordens_servico","consultar")
        if dados.status in ("APROVADA","EM_EXECUCAO"):
            check(db,actor,"os_liberacao" if dados.status=="APROVADA" else "os_execucao","editar")
        else:
            check(db,actor,"ordens_servico","excluir" if dados.status=="CANCELADA" else "editar")
        row=required(OSData.get(db,id,True))
        versions=OrcamentoData.versions(db,id)
        if dados.status in ("APROVADA","EM_EXECUCAO"):
            validate_release(row.status,row.exige_orcamento,[v.status for v in versions],dados.status)
            if dados.status=="APROVADA": clean(dados.observacao or "")
        elif dados.status=="CANCELADA":
            if row.status not in ("ABERTA","EM_AVALIACAO","AGUARDANDO_APROVACAO"): raise HTTPException(409,"Cancelamento nesta etapa ainda não disponível")
            reason=clean(dados.observacao or "")
            for v in versions:
                if v.status in ("RASCUNHO","ENVIADO"):
                    change_budget(db,v,actor,"CANCELADO",reason,datetime.now(timezone.utc))
        elif row.status!="ABERTA": raise HTTPException(409,"Transição inválida")
        db.add(OSHistorico(os_id=id,status_anterior=row.status,status_novo=dados.status,usuario_id=actor.id,ocorrido_em=datetime.now(timezone.utc),observacao=dados.observacao))
        row.status=dados.status;audit(row,actor);db.commit();db.refresh(row)
        return view(db,row,True)

def aging(row,events,now):
    terminal={"ENCERRADA","CANCELADA"}
    start=row.dt_inclusao
    durations={}
    current="ABERTA"
    for event in events:
        end=max(start,event.ocorrido_em)
        durations[current]=durations.get(current,0)+int((end-start).total_seconds())
        current=event.status_novo
        start=end
    end=start if row.status in terminal else max(start,now)
    elapsed=int((end-start).total_seconds())
    durations[current]=durations.get(current,0)+elapsed
    return {"segundos_etapa":elapsed,"segundos_total":sum(durations.values()),"etapas":durations,
            "atrasada":bool(row.prazo_previsto and row.prazo_previsto<now and row.status not in terminal|{"CONCLUIDA"})}

def painel(db,search,status,prioridade,responsavel_id,atrasadas):
    rows,total,events=OSData.painel(db,search,status,prioridade,responsavel_id,atrasadas)
    now=datetime.now(timezone.utc)
    result=[]
    for row in rows:
        item=view(db,row)
        item.update(aging(row,events.get(row.id,[]),now))
        result.append(item)
    return {"data":result,"total":total,"limit":500}
