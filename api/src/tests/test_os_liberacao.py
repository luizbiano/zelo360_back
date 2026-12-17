import pytest
from fastapi import HTTPException
from app.service.os_liberacao import validate_release

@pytest.mark.parametrize("status,required,versions,target",[
    ("ABERTA",False,[],"APROVADA"),
    ("EM_AVALIACAO",False,["REJEITADO"],"APROVADA"),
    ("APROVADA",True,["APROVADO"],"EM_EXECUCAO"),
    ("APROVADA",False,[],"EM_EXECUCAO"),
])
def test_allowed(status,required,versions,target):
    validate_release(status,required,versions,target)

@pytest.mark.parametrize("status,required,versions,target",[
    ("ABERTA",True,[],"APROVADA"),
    ("EM_AVALIACAO",False,["RASCUNHO"],"APROVADA"),
    ("AGUARDANDO_APROVACAO",False,["ENVIADO"],"APROVADA"),
    ("APROVADA",True,["REJEITADO"],"EM_EXECUCAO"),
    ("ABERTA",False,[],"EM_EXECUCAO"),
    ("APROVADA",False,["ENVIADO"],"EM_EXECUCAO"),
])
def test_blocked(status,required,versions,target):
    with pytest.raises(HTTPException) as exc:
        validate_release(status,required,versions,target)
    assert exc.value.status_code==409
