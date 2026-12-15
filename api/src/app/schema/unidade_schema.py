from pydantic import BaseModel,Field,ConfigDict
class UnidadeInput(BaseModel):
    sigla: str=Field(min_length=1,max_length=20)
    descricao: str=Field(min_length=1,max_length=200)
class UnidadeResponse(UnidadeInput):
    model_config=ConfigDict(from_attributes=True)
