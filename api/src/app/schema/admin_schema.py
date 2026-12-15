from pydantic import BaseModel,Field
class UserInput(BaseModel):
    nome:str=Field(min_length=1,max_length=200)
    email:str=Field(min_length=3,max_length=254)
    perfil_id:str=Field(min_length=1,max_length=30)
class UserCreate(UserInput):
    senha:str|None=Field(default=None,min_length=12,max_length=128)
class ResetPassword(BaseModel):
    senha:str|None=Field(default=None,min_length=12,max_length=128)
class ProfileInput(BaseModel):
    id:str=Field(min_length=1,max_length=30,pattern=r"^[A-Z][A-Z0-9_]*$")
    descricao:str=Field(min_length=1,max_length=200)
