from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from app.service.cadastro_service import authorize
def test_admin_write():
    authorize(SimpleNamespace(perfil_id="ADMIN"),"clientes",True)
def test_tecnico_read_only():
    actor=SimpleNamespace(perfil_id="TECNICO")
    authorize(actor,"servicos")
    with pytest.raises(HTTPException) as error: authorize(actor,"servicos",True)
    assert error.value.status_code==403
