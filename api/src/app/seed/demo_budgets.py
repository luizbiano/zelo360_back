"""Optional local demonstration budgets; never runs at startup."""
import argparse
from decimal import Decimal as D
from sqlalchemy import select,text
from app.core.database import SessionLocal
from app.model.os_model import OrdemServico
from app.model.orcamento_model import Orcamento
from app.data.orcamento_data import OrcamentoData
from app.service.orcamento_service import calculate,money

TAG="SEED_DEMO_ORC"
def plan(i):
    return ("servicos",) if i<10 else ("produtos",) if i<20 else ("servicos","produtos")
def run(db):
    db.execute(text("SELECT pg_advisory_xact_lock(3602026)"))
    catalog=OrcamentoData.catalog(db)
    pools={t:[c for c in catalog if c.categoria==t and c.preco is not None and c.preco>0 and (c.usr_inclusao=="SEED_DEMO" or c.usr_inclusao=="SEED")] for t in ("servicos","produtos")}
    if any(len(p)<3 for p in pools.values()): raise RuntimeError("Execute primeiro o seed de demonstração com preços.")
    rows=db.scalars(select(OrdemServico).where(OrdemServico.usr_inclusao=="SEED_DEMO",OrdemServico.fl_delete=="0",OrdemServico.status.in_(["ABERTA","EM_AVALIACAO"])).order_by(OrdemServico.id)).all()
    eligible=[]
    for row in rows:
        db.refresh(row,with_for_update=True)
        if row.status not in ("ABERTA","EM_AVALIACAO") or row.fl_delete!="0": continue
        existing=db.scalars(select(Orcamento).where(Orcamento.os_id==row.id)).all()
        if existing and any(v.usr_inclusao!=TAG or v.fl_delete!="0" for v in existing): continue
        eligible.append((row,existing))
    # Keep previously seeded OSs in the cohort even if earlier candidates change.
    seeded=[x for x in eligible if x[1]]
    fresh=[x for x in eligible if not x[1]]
    cohort=seeded+fresh[:max(0,40-len(seeded))]
    if len(cohort)<40: raise RuntimeError("São necessárias 40 OSs fictícias elegíveis sem orçamento manual.")
    created=0
    for i,(row,existing) in enumerate(cohort):
        if existing: continue
        for version in range(1,4 if i<15 else 2):
            items=[]; subtotal=D(0)
            for kind in plan(i):
                pool=pools[kind]
                for j in range(2):
                    c=pool[(i*3+j)%len(pool)]
                    qty=D(i%7+1)+D("0.5")*j+D(version-1)
                    discount=D(5*(i%3)) if j else D(0)
                    gross,net=calculate(qty,c.preco,discount)
                    subtotal+=net
                    items.append(dict(cadastro_id=c.id,tipo=kind,descricao=c.nome,unidade=c.unidade,quantidade=str(qty),preco_catalogo=str(c.preco),preco_unitario=str(c.preco),desconto=str(discount),bruto=str(gross),total=str(net)))
            discount=D(5*(i%4))
            db.add(Orcamento(os_id=row.id,versao=version,status="RASCUNHO",itens=items,desconto_global=discount,subtotal=subtotal,total=money(subtotal*(100-discount)/100),usr_inclusao=TAG,usr_modificacao=TAG))
            created+=1
    db.flush()
    return created
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-local",action="store_true",required=True)
    parser.parse_args()
    with SessionLocal() as db:
        count=run(db)
        db.commit()
        print(f"Novas versões de orçamento: {count}")
if __name__=="__main__": main()
