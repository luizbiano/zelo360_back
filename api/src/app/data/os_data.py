from sqlalchemy import select, func, or_
from app.model.os_model import OrdemServico, ClienteEndereco, OSExecutor, OSHistorico
from app.model.cadastro_model import Cadastro
from app.model.usuario_model import Usuario

class OSData:
    @staticmethod
    def cliente(db,id):
        return db.scalar(select(Cadastro).where(Cadastro.id==id,Cadastro.categoria=="clientes",Cadastro.fl_delete=="0"))
    @staticmethod
    def endereco(db,cliente,id):
        return db.scalar(select(ClienteEndereco).where(ClienteEndereco.id==id,ClienteEndereco.cliente_id==cliente,ClienteEndereco.fl_delete=="0").with_for_update())
    @staticmethod
    def enderecos(db,cliente):
        return db.scalars(select(ClienteEndereco).where(ClienteEndereco.cliente_id==cliente,ClienteEndereco.fl_delete=="0").order_by(ClienteEndereco.nome)).all()
    @staticmethod
    def usuarios(db):
        return db.scalars(select(Usuario).where(Usuario.fl_delete=="0").order_by(Usuario.nome)).all()
    @staticmethod
    def get(db,id,lock=False):
        q=select(OrdemServico).where(OrdemServico.id==id,OrdemServico.fl_delete=="0")
        return db.scalar(q.with_for_update() if lock else q)
    @staticmethod
    def page(db,search,status,offset,limit):
        q=select(OrdemServico).join(Cadastro,Cadastro.id==OrdemServico.cliente_id).where(OrdemServico.fl_delete=="0")
        if search: q=q.where(or_(OrdemServico.numero.ilike(f"%{search}%"),OrdemServico.descricao.ilike(f"%{search}%"),Cadastro.nome.ilike(f"%{search}%")))
        if status: q=q.where(OrdemServico.status==status)
        total=db.scalar(select(func.count()).select_from(q.subquery()))
        return db.scalars(q.order_by(OrdemServico.id.desc()).offset(offset).limit(limit)).all(),total
    @staticmethod
    def executores(db,id):
        return db.scalars(select(OSExecutor).where(OSExecutor.os_id==id)).all()
    @staticmethod
    def historico(db,id):
        return db.scalars(select(OSHistorico).where(OSHistorico.os_id==id).order_by(OSHistorico.id)).all()

    @staticmethod
    def painel(db,search="",status="",prioridade="",responsavel_id=None,atrasadas=False):
        from datetime import datetime,timezone
        q=select(OrdemServico).join(Cadastro,Cadastro.id==OrdemServico.cliente_id).where(OrdemServico.fl_delete=="0")
        if search: q=q.where(or_(OrdemServico.numero.ilike(f"%{search}%"),OrdemServico.descricao.ilike(f"%{search}%"),Cadastro.nome.ilike(f"%{search}%")))
        if status: q=q.where(OrdemServico.status==status)
        if prioridade: q=q.where(OrdemServico.prioridade==prioridade)
        if responsavel_id is not None: q=q.where(OrdemServico.responsavel_id==responsavel_id)
        if atrasadas: q=q.where(OrdemServico.prazo_previsto<datetime.now(timezone.utc),OrdemServico.status.not_in(["CONCLUIDA","ENCERRADA","CANCELADA"]))
        total=db.scalar(select(func.count()).select_from(q.subquery()))
        rows=db.scalars(q.order_by(OrdemServico.id.desc()).limit(500)).all()
        ids=[r.id for r in rows]
        events=db.scalars(select(OSHistorico).where(OSHistorico.os_id.in_(ids)).order_by(OSHistorico.ocorrido_em,OSHistorico.id)).all() if ids else []
        grouped={}
        for e in events: grouped.setdefault(e.os_id,[]).append(e)
        return rows,total,grouped
