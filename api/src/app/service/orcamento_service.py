from decimal import Decimal, ROUND_HALF_UP
from fastapi import HTTPException
from app.core.permissions import check
from app.data.os_data import OSData
from app.data.orcamento_data import OrcamentoData
from app.model.orcamento_model import Orcamento
from app.service.os_service import required,audit

def money(v):
    return v.quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)

def calculate(qty,price,discount):
    gross=money(qty*price)
    return gross,money(gross*(100-discount)/100)

def view(row):
    return {k:getattr(row,k) for k in ("id","os_id","versao","status","itens","desconto_global","subtotal","total","usr_inclusao","dt_inclusao")}

class OrcamentoService:
    @staticmethod
    def list(db,actor,os_id):
        check(db,actor,"ordens_servico","consultar")
        check(db,actor,"orcamentos","consultar")
        required(OSData.get(db,os_id))
        return [view(r) for r in OrcamentoData.versions(db,os_id)]
    @staticmethod
    def create(db,actor,os_id,dados):
        check(db,actor,"ordens_servico","consultar")
        check(db,actor,"orcamentos","consultar")
        row=required(OSData.get(db,os_id,True))
        if row.status not in ("ABERTA","EM_AVALIACAO"): raise HTTPException(409,"OS não permite orçamento nesta etapa")
        versions=OrcamentoData.versions(db,os_id)
        check(db,actor,"orcamentos","editar" if versions else "incluir")
        if dados.desconto_global: check(db,actor,"orcamento_descontos","editar")
        catalog={c.id:c for c in OrcamentoData.catalog(db)}
        items=[]
        subtotal=Decimal(0)
        for item in dados.itens:
            c=catalog.get(item.cadastro_id)
            if not c or c.preco is None: raise HTTPException(422,"Item de catálogo inválido ou sem preço")
            price=c.preco if item.preco_unitario is None else item.preco_unitario
            if price!=c.preco: check(db,actor,"orcamento_precos","editar")
            if item.desconto: check(db,actor,"orcamento_descontos","editar")
            gross,net=calculate(item.quantidade,price,item.desconto)
            subtotal+=net
            items.append({"cadastro_id":c.id,"tipo":c.categoria,"descricao":c.nome,"unidade":c.unidade,"quantidade":str(item.quantidade),"preco_catalogo":str(c.preco),"preco_unitario":str(price),"desconto":str(item.desconto),"bruto":str(gross),"total":str(net)})
        total=money(subtotal*(100-dados.desconto_global)/100)
        if subtotal>=Decimal("10000000000000000"): raise HTTPException(422,"Valor excede limite do orçamento")
        budget=Orcamento(os_id=os_id,versao=versions[0].versao+1 if versions else 1,status="RASCUNHO",itens=items,desconto_global=dados.desconto_global,subtotal=subtotal,total=total)
        from datetime import datetime,timezone
        from app.service.orcamento_comercial import change_budget
        now=datetime.now(timezone.utc)
        for previous in versions:
            if previous.status=="RASCUNHO":
                change_budget(db,previous,actor,"SUBSTITUIDO","Substituído pela versão "+str(budget.versao),now)
        audit(budget,actor);db.add(budget);db.commit();db.refresh(budget)
        return view(budget)
