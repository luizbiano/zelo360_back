"""Explicit local-only demonstration seed. Never invoked by application startup."""
import argparse
import getpass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo
from sqlalchemy import select, text
from app.core.database import SessionLocal
from app.core.security import password_hash
from app.model.usuario_model import Perfil, Usuario
from app.model.cadastro_model import Cadastro
from app.model.unidade_model import Unidade
from app.model.os_model import ClienteEndereco, OrdemServico, OSExecutor, OSHistorico
from app.data.os_sequence import next_number
from app.seed.catalog import seed_catalog

TAG="SEED_DEMO"
ROLES={"ADMIN":1,"GESTOR":2,"ATENDENTE":3,"TECNICO":7,"ESTOQUE":2}
NAMES=["Condomínio Horizonte","Residencial Aurora","Edifício Cedro","Centro Comercial Atlas","Condomínio Ipê","Residencial Solar","Edifício Vale","Centro Empresarial Prisma","Residencial Jardim","Condomínio Brisa"]
PRODUCTS=[
("Tinta acrílica","L"),("Selador","L"),("Massa corrida","KG"),("Argamassa","KG"),("Rejunte","KG"),
("Cimento","KG"),("Areia","KG"),("Tubo PVC","M"),("Cabo elétrico","M"),("Eletroduto","M"),
("Torneira","UN"),("Registro","UN"),("Sifão","UN"),("Disjuntor","UN"),("Tomada","UN"),
("Interruptor","UN"),("Luminária","UN"),("Lâmpada LED","UN"),("Parafuso","UN"),("Bucha","UN")]
TASKS=["Reparo de vazamento em área comum","Pintura de corredor","Troca de luminárias","Reparo de piso","Manutenção de jardim","Limpeza de garagem","Ajuste de porta","Inspeção de instalações","Reparo de parede","Substituição de torneira"]
def audit():
    return {"usr_inclusao":TAG,"usr_modificacao":TAG}
def ensure(db,model,filters,values):
    row=db.scalar(select(model).filter_by(**filters).order_by(*model.__table__.primary_key.columns).limit(1))
    if row is not None:
        if getattr(row,"fl_delete","0")!="0": raise RuntimeError(f"Registro de demonstração excluído: {filters}. Nenhuma alteração gravada.")
        if getattr(row,"usr_inclusao",TAG)!=TAG: raise RuntimeError(f"Conflito com registro existente: {filters}")
        return row,False
    row=model(**filters,**values)
    db.add(row);db.flush()
    return row,True

def run(db,password,price_catalog=False):
    db.execute(text("SELECT pg_advisory_xact_lock(3602026)"))
    now=datetime.now(timezone.utc)
    year=now.astimezone(ZoneInfo("America/Sao_Paulo")).year
    counts={}
    def add(model,filters,values):
        row,new=ensure(db,model,filters,values)
        key=model.__tablename__
        counts[key]=counts.get(key,0)+int(new)
        return row
    users={}
    hashed=password_hash.hash(password)
    for role,n in ROLES.items():
        profile=db.get(Perfil,role)
        if not profile or profile.fl_delete!="0": raise RuntimeError(f"Perfil obrigatório indisponível: {role}")
        users[role]=[]
        for i in range(1,n+1):
            email=f"demo.{role.lower()}{i:02d}@zelo360.example"
            users[role].append(add(Usuario,{"email":email},{"nome":f"[DEMO] {role.title()} {i:02d}","senha":hashed,"perfil_id":role,"alterar_senha":False,**audit()}))
    clients=[]
    for i in range(1,31):
        name=f"[DEMO] {NAMES[(i-1)%len(NAMES)]} {i:02d}"
        c=add(Cadastro,{"categoria":"clientes","nome":name},{"email":f"cliente{i:02d}@zelo360.example","endereco":f"Rua Fictícia Alfa, {100+i} — Cidade Demonstração",**audit()})
        addresses=[]
        for j,label in enumerate(["Principal","Unidade secundária"]):
            addresses.append(add(ClienteEndereco,{"cliente_id":c.id,"nome":label},{"endereco":c.endereco if j==0 else f"Avenida Fictícia Beta, {200+i} — Cidade Demonstração",**audit()}))
        clients.append((c,addresses))
    for i in range(1,13):
        add(Cadastro,{"categoria":"fornecedores","nome":f"[DEMO] Distribuidora {i:02d}"},{"email":f"fornecedor{i:02d}@zelo360.example",**audit()})
    for i,(name,unit) in enumerate(PRODUCTS):
        u=db.get(Unidade,unit)
        if not u or u.fl_delete!="0": raise RuntimeError(f"Unidade indisponível: {unit}")
        for j in range(1,5):
            add(Cadastro,{"categoria":"produtos","nome":f"[DEMO] {name} — Variante {j}"},{"unidade":unit,"preco":Decimal(5+i*3+j*7)+Decimal("0.90"),**audit()})
    seed_catalog(db)
    if price_catalog:
        services=db.scalars(select(Cadastro).where(Cadastro.categoria=="servicos",Cadastro.fl_delete=="0",Cadastro.usr_inclusao=="SEED",Cadastro.preco==0).order_by(Cadastro.id)).all()
        for i,s in enumerate(services):
            s.preco=Decimal(25+(i%20)*8)
            s.usr_modificacao=TAG
        counts["servicos_precificados"]=len(services)
    for i in range(1,101):
        marker=f"[DEMO-OS-{i:03d}]"
        existing=db.scalar(select(OrdemServico).where(OrdemServico.descricao.startswith(marker)).limit(1))
        if existing:
            if existing.usr_inclusao!=TAG: raise RuntimeError(f"Conflito: {marker}")
            continue
        c,addresses=clients[(i-1)%30]
        addr=addresses[(i//3)%2]
        opened=now-timedelta(days=1+i%24,hours=i%11)
        status="ABERTA" if i<=35 else "EM_AVALIACAO" if i<=85 else "CANCELADA"
        actor=users["ATENDENTE"][i%3]
        tech=users["TECNICO"][i%7]
        changed=opened+timedelta(hours=2+i%18)
        if changed>now: changed=now
        row=OrdemServico(numero=next_number(db,year),cliente_id=c.id,endereco_id=addr.id,endereco_execucao=addr.endereco,
            responsavel_id=None if i%5==0 else tech.id,descricao=f"{marker} {TASKS[(i-1)%len(TASKS)]}",
            prioridade=["BAIXA","NORMAL","ALTA","URGENTE"][(i//3)%4],status=status,exige_orcamento=i%4!=0,
            prazo_previsto=None if i%10==0 else now+timedelta(days=(i%13)-6),
            dt_inclusao=opened,dt_modificacao=opened if status=="ABERTA" else changed,**audit())
        db.add(row);db.flush()
        counts["ordem_servico"]=counts.get("ordem_servico",0)+1
        db.add(OSHistorico(os_id=row.id,status_novo="ABERTA",usuario_id=actor.id,ocorrido_em=opened,observacao="Abertura fictícia"))
        if status!="ABERTA":
            db.add(OSHistorico(os_id=row.id,status_anterior="ABERTA",status_novo=status,usuario_id=users["GESTOR"][0].id,ocorrido_em=changed,observacao="Cancelamento fictício para teste" if status=="CANCELADA" else "Avaliação fictícia"))
        if i%5:
            for uid in {tech.id,users["TECNICO"][(i+1)%7].id} if i%3==0 else {tech.id}:
                db.add(OSExecutor(os_id=row.id,usuario_id=uid,dt_inclusao=opened,dt_modificacao=opened,**audit()))
    db.flush()
    return counts

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-local",action="store_true",required=True)
    parser.add_argument("--price-catalog",action="store_true",help="Precifica apenas serviços do seed original com preço zero.")
    args=parser.parse_args()
    password=getpass.getpass("Senha dos usuários fictícios (12 a 128 caracteres): ")
    if not 12<=len(password)<=128: raise SystemExit("Senha inválida")
    with SessionLocal() as db:
        counts=run(db,password,args.price_catalog)
        db.commit()
        print("Novos registros:",counts)
        print("Usuários existentes mantêm suas senhas. Nenhum e-mail enviado.")
if __name__=="__main__": main()
