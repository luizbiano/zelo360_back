"""Explicit demonstration-only seed. Creates a separate cohort, never edits existing OSs."""
import argparse
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo
from sqlalchemy import select,text
from app.core.database import SessionLocal
from app.model.usuario_model import Usuario
from app.model.cadastro_model import Cadastro
from app.model.os_model import OrdemServico,ClienteEndereco,OSHistorico,OSExecutor
from app.model.orcamento_model import Orcamento,OrcamentoHistorico
from app.data.os_sequence import next_number
from app.data.orcamento_data import OrcamentoData
from app.service.orcamento_service import calculate,money
from app.service.orcamento_fluxo import validate_transition
from app.service.os_liberacao import validate_release

TAG="SEED_DEMO_COMERCIAL"
GROUPS=(("aguardando",10),("rejeitado",10),("aprovado",10),("execucao_com",5),("liberado_sem",5),("execucao_sem",5))

def run(db):
    db.execute(text("SELECT pg_advisory_xact_lock(3602026)"))
    users={}
    for role in ("ATENDENTE","GESTOR","TECNICO"):
        users[role]=db.scalar(select(Usuario).where(Usuario.perfil_id==role,Usuario.fl_delete=="0",Usuario.usr_inclusao=="SEED_DEMO").order_by(Usuario.id).limit(1))
        if not users[role]: raise RuntimeError("Execute primeiro demo_data: "+role)
    clients=db.execute(select(Cadastro,ClienteEndereco).join(ClienteEndereco,ClienteEndereco.cliente_id==Cadastro.id).where(Cadastro.categoria=="clientes",Cadastro.fl_delete=="0",Cadastro.usr_inclusao=="SEED_DEMO",ClienteEndereco.fl_delete=="0",ClienteEndereco.usr_inclusao=="SEED_DEMO").order_by(Cadastro.id,ClienteEndereco.id)).all()
    catalog=OrcamentoData.catalog(db)
    pools={t:[c for c in catalog if c.categoria==t and c.preco is not None and c.preco>0 and c.usr_inclusao in ("SEED","SEED_DEMO")] for t in ("servicos","produtos")}
    if not clients or any(not p for p in pools.values()): raise RuntimeError("Execute demo_data com preços antes deste seed.")
    now=datetime.now(timezone.utc)
    year=now.astimezone(ZoneInfo("America/Sao_Paulo")).year
    counts={}
    index=0
    for group,n in GROUPS:
        counts[group]=0
        for i in range(n):
            index+=1
            marker=f"[DEMO-COM-{index:03d}]"
            existing=db.scalar(select(OrdemServico).where(OrdemServico.descricao.startswith(marker)).limit(1))
            if existing:
                if existing.usr_inclusao!=TAG: raise RuntimeError("Conflito: "+marker)
                continue
            client,address=clients[(index-1)%len(clients)]
            opened=now-timedelta(days=3+index%12)
            actor=users["ATENDENTE"]; manager=users["GESTOR"]; tech=users["TECNICO"]
            row=OrdemServico(numero=next_number(db,year),cliente_id=client.id,endereco_id=address.id,endereco_execucao=address.endereco,responsavel_id=tech.id,descricao=f"{marker} {group} — manutenção predial fictícia",prioridade="NORMAL",status="ABERTA",exige_orcamento=not group.endswith("_sem"),prazo_previsto=now+timedelta(days=index%7-3),dt_inclusao=opened,dt_modificacao=opened,usr_inclusao=TAG,usr_modificacao=TAG)
            db.add(row);db.flush()
            db.add(OSExecutor(os_id=row.id,usuario_id=tech.id,usr_inclusao=TAG,usr_modificacao=TAG))
            tick=opened
            db.add(OSHistorico(os_id=row.id,status_novo="ABERTA",usuario_id=actor.id,ocorrido_em=tick,observacao="Abertura fictícia"))
            def os_change(target,user,reason):
                nonlocal tick
                tick+=timedelta(hours=1)
                db.add(OSHistorico(os_id=row.id,status_anterior=row.status,status_novo=target,usuario_id=user.id,ocorrido_em=tick,observacao=reason))
                row.status=target;row.dt_modificacao=tick
            def budget(version):
                nonlocal tick
                tick+=timedelta(hours=1)
                items=[];subtotal=Decimal(0)
                for kind,pool in pools.items():
                    c=pool[(index+version)%len(pool)]
                    qty=Decimal(version+1);gross,net=calculate(qty,c.preco,Decimal(0));subtotal+=net
                    items.append(dict(cadastro_id=c.id,tipo=kind,descricao=c.nome,unidade=c.unidade,quantidade=str(qty),preco_catalogo=str(c.preco),preco_unitario=str(c.preco),desconto="0",bruto=str(gross),total=str(net)))
                v=Orcamento(os_id=row.id,versao=version,status="RASCUNHO",itens=items,desconto_global=Decimal(0),subtotal=subtotal,total=money(subtotal),dt_inclusao=tick,dt_modificacao=tick,usr_inclusao=TAG,usr_modificacao=TAG)
                db.add(v);db.flush();return v
            def decision(v,target,user,reason):
                nonlocal tick
                validate_transition(v.status,target,reason)
                tick+=timedelta(hours=1)
                db.add(OrcamentoHistorico(orcamento_id=v.id,usuario_id=user.id,usuario_nome=user.nome,status_anterior=v.status,status_novo=target,ocorrido_em=tick,observacao=reason))
                v.status=target;v.dt_modificacao=tick
            os_change("EM_AVALIACAO",tech,"Avaliação fictícia")
            if row.exige_orcamento:
                v=budget(1)
                decision(v,"ENVIADO",actor,"Envio fictício");os_change("AGUARDANDO_APROVACAO",actor,"Envio fictício")
                if group=="rejeitado" or (group=="aprovado" and i<10):
                    decision(v,"REJEITADO",actor,"Cliente solicitou revisão fictícia");os_change("EM_AVALIACAO",actor,"Rejeição fictícia")
                    if group=="aprovado":
                        v=budget(2);decision(v,"ENVIADO",actor,"Revisão fictícia");os_change("AGUARDANDO_APROVACAO",actor,"Reenvio fictício")
                if group in ("aprovado","execucao_com"):
                    decision(v,"APROVADO",manager,"Autorização fictícia");os_change("APROVADA",manager,"Aprovação fictícia")
                if group=="execucao_com":
                    validate_release(row.status,True,[v.status],"EM_EXECUCAO");os_change("EM_EXECUCAO",tech,"Execução fictícia")
            else:
                validate_release(row.status,False,[],"APROVADA");os_change("APROVADA",manager,"Liberação direta fictícia")
                if group=="execucao_sem":
                    validate_release(row.status,False,[],"EM_EXECUCAO");os_change("EM_EXECUCAO",tech,"Execução fictícia")
            counts[group]+=1
    db.flush()
    return counts

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-local",action="store_true",required=True)
    parser.parse_args()
    with SessionLocal() as db:
        counts=run(db);db.commit()
        print("Novas OSs comerciais:",counts,"Total:",sum(counts.values()))
if __name__=="__main__": main()
