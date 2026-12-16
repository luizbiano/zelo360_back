from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from fastapi import HTTPException
from app.core.permissions import check
from app.data.os_data import OSData
from app.data.os_sequence import next_number
from app.model.os_model import OrdemServico, ClienteEndereco, OSExecutor, OSHistorico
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
    return result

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
        if id is None: db.add(OSHistorico(os_id=row.id,status_novo="ABERTA",usuario_id=actor.id,ocorrido_em=now))
        db.commit();db.refresh(row)
        return view(db,row,True)
    @staticmethod
    def transition(db,actor,id,dados):
        check(db,actor,"ordens_servico","excluir" if dados.status=="CANCELADA" else "editar")
        row=required(OSData.get(db,id,True))
        if dados.status=="CANCELADA":
            if row.status not in ("ABERTA","EM_AVALIACAO"): raise HTTPException(409,"Cancelamento nesta etapa ainda não disponível")
            clean(dados.observacao or "")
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
