from pydantic import BaseModel, Field
class Login(BaseModel):
    email: str
    senha: str = Field(max_length=128)
class AlterarSenha(BaseModel):
    senha_atual: str = Field(max_length=128)
    nova_senha: str = Field(min_length=12,max_length=128)
