import os,secrets,hashlib,logging
from datetime import datetime,timezone,timedelta
from sqlalchemy import text
from fastapi import HTTPException
from app.data.usuario_data import UsuarioData
from app.data.admin_data import AdminData
from app.core.security import password_hash
from app.core.mailer import send,enabled
def digest(value): return hashlib.sha256(value.encode()).hexdigest()
class RecoveryService:
    @staticmethod
    def request(db,email):
        if not enabled(): return
        u=UsuarioData.by_email(db,email)
        if not u: return
        u=AdminData.user(db,u.id)
        if u.fl_delete!="0": return
        now=datetime.now(timezone.utc)
        recent=db.execute(text("SELECT 1 FROM senha_recuperacao WHERE usuario_id=:id AND criado_em>:since LIMIT 1"),{"id":u.id,"since":now-timedelta(minutes=5)}).first()
        if recent: return
        raw=secrets.token_urlsafe(32)
        db.execute(text("INSERT INTO senha_recuperacao (token_hash,usuario_id,versao,criado_em,expira_em) VALUES (:h,:id,:v,:n,:e)"),{"h":digest(raw),"id":u.id,"v":u.token_version,"n":now,"e":now+timedelta(minutes=30)})
        db.commit()
        try: send(u.email,"Recuperação de acesso Zelo360","Use este link em até 30 minutos: "+os.getenv("APP_FRONTEND_URL","http://localhost:5173").rstrip("/")+"/?reset="+raw+"\nSe não solicitou, ignore.")
        except HTTPException: logging.getLogger(__name__).warning("Falha no envio de recuperação")
    @staticmethod
    def confirm(db,raw,senha):
        h=digest(raw)
        row=db.execute(text("SELECT usuario_id,versao,expira_em,usado FROM senha_recuperacao WHERE token_hash=:h"),{"h":h}).mappings().first()
        if not row: raise HTTPException(400,"Link inválido ou expirado")
        u=AdminData.user(db,row["usuario_id"])
        row=db.execute(text("SELECT versao,expira_em,usado FROM senha_recuperacao WHERE token_hash=:h FOR UPDATE"),{"h":h}).mappings().first()
        if not u or u.fl_delete!="0" or row["usado"] or row["versao"]!=u.token_version or row["expira_em"]<=datetime.now(timezone.utc): raise HTTPException(400,"Link inválido ou expirado")
        u.senha=password_hash.hash(senha);u.alterar_senha=False;u.token_version+=1;u.usr_modificacao=u.email
        db.execute(text("UPDATE senha_recuperacao SET usado=true WHERE token_hash=:h"),{"h":h});db.commit()
