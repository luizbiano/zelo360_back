from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from datetime import datetime,timezone
from app.data.admin_data import AdminData
from app.model.usuario_model import Usuario,Perfil
from app.core.security import password_hash
from app.core.mailer import send,enabled
import secrets
def temporary(dados):
    if dados.senha: return dados.senha
    if not enabled(): raise HTTPException(422,'Informe senha temporária ou configure MailerSend')
    return secrets.token_urlsafe(24)
def notify(row,senha):
    try: send(row.email,'Acesso Zelo360','Sua senha temporária: '+senha+'\nAltere-a no primeiro acesso.')
    except HTTPException: return False
    return True
def user_view(u):
    return dict(id=u.id,nome=u.nome,email=u.email,perfil_id=u.perfil_id,alterar_senha=u.alterar_senha)
def profile_view(p):
    return dict(id=p.id,descricao=p.descricao)
def commit(db):
    try: db.commit()
    except IntegrityError:
        db.rollback();raise HTTPException(409,"Registro duplicado ou vínculo inválido")
def active(row):
    if not row or row.fl_delete!="0": raise HTTPException(404,"Registro não encontrado")
    return row
def remove(row,actor):
    row.fl_delete="1";row.dt_delete=datetime.now(timezone.utc);row.usr_delete=actor.email;row.usr_modificacao=actor.email
class AdminService:
    @staticmethod
    def save_user(db,actor,dados,id=None):
        profile=active(AdminData.profile(db,dados.perfil_id))
        email=dados.email.strip().lower();nome=dados.nome.strip()
        if not nome or email.count("@")!=1 or not all(email.split("@")) or any(c.isspace() for c in email): raise HTTPException(422,"Nome ou e-mail inválido")
        if id is None:
            senha=temporary(dados)
            row=Usuario(usr_inclusao=actor.email,senha=password_hash.hash(senha),alterar_senha=True,token_version=0)
        else:
            row=active(AdminData.user(db,id))
            if row.id==actor.id and (profile.id!="ADMIN" or email!=row.email): raise HTTPException(409,"Não altere seu próprio perfil ou e-mail administrativo")
            if row.perfil_id!=profile.id or row.email!=email: row.token_version+=1
        row.nome=nome;row.email=email;row.perfil_id=profile.id;row.usr_modificacao=actor.email
        db.add(row);commit(db);db.refresh(row)
        result=user_view(row)
        if id is None and not dados.senha: result['email_enviado']=notify(row,senha)
        return result
    @staticmethod
    def delete_user(db,actor,id):
        if id==actor.id: raise HTTPException(409,"Não é possível inativar a própria conta")
        row=active(AdminData.user(db,id));remove(row,actor);row.token_version+=1;commit(db)
    @staticmethod
    def reset(db,actor,id,dados):
        if id==actor.id: raise HTTPException(409,"Use a alteração de senha da própria conta")
        row=active(AdminData.user(db,id));senha=temporary(dados);row.senha=password_hash.hash(senha);row.alterar_senha=True;row.token_version+=1;row.usr_modificacao=actor.email;commit(db)
        return {'email_enviado':notify(row,senha) if not dados.senha else None}
    @staticmethod
    def save_profile(db,actor,dados,id=None):
        desc=dados.descricao.strip()
        if not desc: raise HTTPException(422,"Descrição obrigatória")
        if id is None:
            if AdminData.profile(db,dados.id): raise HTTPException(409,"Código já cadastrado")
            row=Perfil(id=dados.id,usr_inclusao=actor.email)
        else:
            if id!=dados.id: raise HTTPException(422,"Código imutável")
            row=active(AdminData.profile(db,id))
        row.descricao=desc;row.usr_modificacao=actor.email;db.add(row);commit(db);db.refresh(row);return profile_view(row)
    @staticmethod
    def delete_profile(db,actor,id):
        if id in {"ADMIN","GESTOR","ATENDENTE","TECNICO","ESTOQUE"}: raise HTTPException(409,"Perfil padrão protegido")
        row=active(AdminData.profile(db,id))
        if db.scalar(select(Usuario.id).where(Usuario.perfil_id==id,Usuario.fl_delete=="0").limit(1)): raise HTTPException(409,"Perfil em uso")
        remove(row,actor);commit(db)
