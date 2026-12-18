from fastapi import HTTPException
from sqlalchemy import select
from datetime import datetime,timezone
from app.data.cadastro_data import CadastroData
from app.model.cadastro_model import Cadastro
CATEGORIES={"clientes","fornecedores","grupos","tipos","servicos","produtos"}
from app.data.unidade_data import UnidadeData
from app.core.permissions import check
PARENTS={"tipos":"grupos","servicos":"tipos"}
def authorize(actor,categoria,write=False):
    if categoria not in CATEGORIES: raise HTTPException(404,"Cadastro inexistente")
    allowed={"ADMIN","GESTOR"} if write else {"ADMIN","GESTOR","ATENDENTE","TECNICO","ESTOQUE"}
    if actor.perfil_id not in allowed: raise HTTPException(403,"Acesso restrito")
class CadastroService:
    @staticmethod
    def save(db,actor,categoria,dados,id=None,*,commit=True):
        check(db,actor,categoria,'incluir' if id is None else 'editar')
        values=dados.model_dump()
        values["nome"]=values["nome"].strip()
        if not values["nome"]: raise HTTPException(422,"Nome obrigatório")
        parent=PARENTS.get(categoria)
        if parent and not CadastroData.get(db,parent,dados.pai_id): raise HTTPException(422,"Selecione um registro superior válido")
        if not parent and dados.pai_id is not None: raise HTTPException(422,"Vínculo inválido")
        if categoria in {"servicos","produtos"} and (not dados.unidade or dados.preco is None): raise HTTPException(422,"Unidade e preço obrigatórios")
        if categoria in {"servicos","produtos"}:
            values["unidade"]=dados.unidade.strip().upper()
            unit=UnidadeData.get(db,values["unidade"])
            if not unit or unit.fl_delete!="0": raise HTTPException(422,"Unidade de medida inválida")
        row=CadastroData.get(db,categoria,id) if id is not None else Cadastro(categoria=categoria,usr_inclusao=actor.email)
        if row is None: raise HTTPException(404,"Registro não encontrado")
        for key,value in values.items(): setattr(row,key,value)
        row.usr_modificacao=actor.email
        db.add(row)
        if commit: db.commit();db.refresh(row)
        else: db.flush()
        return row
    @staticmethod
    def delete(db,actor,categoria,id):
        check(db,actor,categoria,'excluir')
        row=db.scalar(CadastroData.query(categoria).where(Cadastro.id==id).with_for_update())
        if not row: raise HTTPException(404,"Registro não encontrado")
        if db.scalar(select(Cadastro.id).where(Cadastro.pai_id==id,Cadastro.fl_delete=="0").limit(1)): raise HTTPException(409,"Existem registros vinculados")
        if categoria=="produtos":
            from app.model.estoque_model import ProdutoEstoque
            if db.scalar(select(ProdutoEstoque.id).where(ProdutoEstoque.produto_id==id,ProdutoEstoque.fl_delete=="0").limit(1)):
                raise HTTPException(409,"Produto vinculado ao estoque")
        row.fl_delete="1";row.dt_delete=datetime.now(timezone.utc);row.usr_delete=actor.email;row.usr_modificacao=actor.email
        db.commit()

