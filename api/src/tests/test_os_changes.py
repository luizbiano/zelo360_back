from app.service.os_service import changes
def test_changes_only_modified_fields():
    assert changes({"prioridade":"NORMAL","descricao":"Teste"},{"prioridade":"ALTA","descricao":"Teste"})==[("prioridade","NORMAL","ALTA")]
def test_no_changes():
    assert changes({"executores":[1,2]},{"executores":[1,2]})==[]
