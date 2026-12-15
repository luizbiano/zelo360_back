import pytest
from pydantic import ValidationError
from app.schema.admin_schema import ResetPassword,ProfileInput
def test_short_password():
    with pytest.raises(ValidationError): ResetPassword(senha="short")
def test_invalid_profile():
    with pytest.raises(ValidationError): ProfileInput(id="bad role",descricao="Teste")
