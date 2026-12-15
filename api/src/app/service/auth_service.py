from fastapi import HTTPException
from app.data.usuario_data import UsuarioData
from app.core.security import password_hash, token
class AuthService:
    @staticmethod
    def login(db,dados):
        u=UsuarioData.by_email(db,dados.email)
        if not u or not password_hash.verify(dados.senha,u.senha):
            raise HTTPException(401,"Credenciais inválidas")
        return {"access_token":token(u),"token_type":"bearer","alterar_senha":u.alterar_senha}
    @staticmethod
    def change(db,u,dados):
        if not password_hash.verify(dados.senha_atual,u.senha) or dados.senha_atual==dados.nova_senha:
            raise HTTPException(400,"Senha atual inválida ou nova senha igual")
        u.senha=password_hash.hash(dados.nova_senha)
        u.alterar_senha=False
        u.token_version+=1
        u.usr_modificacao=u.email
        db.commit()
