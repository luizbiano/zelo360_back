import os
from app.core.database import SessionLocal
from app.model.usuario_model import Perfil, Usuario
from app.data.usuario_data import UsuarioData
from app.core.security import password_hash, secret
def run():
    secret()
    with SessionLocal() as db:
        for role in ["ADMIN","GESTOR","ATENDENTE","TECNICO","ESTOQUE"]:
            if not db.get(Perfil,role):
                db.add(Perfil(id=role,descricao=role,usr_inclusao="SEED",usr_modificacao="SEED"))
        db.flush()
        email=os.getenv("SYS_USER_ADMIN","").strip().lower()
        if email and not UsuarioData.by_email(db,email):
            password=os.getenv("SYS_ADMIN_PASSWORD","")
            if not 12<=len(password)<=128: raise RuntimeError("Configure SYS_ADMIN_PASSWORD (12 a 128 caracteres)")
            db.add(Usuario(nome="Administrador",email=email,senha=password_hash.hash(password),perfil_id="ADMIN",alterar_senha=True,usr_inclusao="SEED",usr_modificacao="SEED"))
        db.commit()
if __name__=="__main__": run()
