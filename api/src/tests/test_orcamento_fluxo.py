import pytest
from fastapi import HTTPException
from app.service.orcamento_fluxo import validate_transition

@pytest.mark.parametrize("current,target",[("RASCUNHO","ENVIADO"),("ENVIADO","APROVADO"),("ENVIADO","REJEITADO"),("RASCUNHO","SUBSTITUIDO")])
def test_valid_transition(current,target):
    validate_transition(current,target,"Decisão registrada")

@pytest.mark.parametrize("current,target",[("RASCUNHO","APROVADO"),("APROVADO","REJEITADO"),("REJEITADO","ENVIADO"),("CANCELADO","ENVIADO"),("SUBSTITUIDO","APROVADO")])
def test_invalid_transition(current,target):
    with pytest.raises(HTTPException) as exc:
        validate_transition(current,target,"Teste")
    assert exc.value.status_code==409

@pytest.mark.parametrize("target",["REJEITADO","CANCELADO"])
def test_reason_required(target):
    with pytest.raises(HTTPException) as exc:
        validate_transition("ENVIADO",target," ")
    assert exc.value.status_code==422
