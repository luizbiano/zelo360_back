from decimal import Decimal as D
from app.service.orcamento_service import calculate,money
def test_item_discount():
    assert calculate(D("2.5"),D("20"),D("10"))==(D("50.00"),D("45.00"))
def test_rounding():
    assert money(D("1.005"))==D("1.01")
def test_full_discount():
    assert calculate(D("1"),D("25"),D("100"))[1]==D("0.00")
