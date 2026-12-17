from app.seed.demo_budgets import plan
def test_composition():
    assert sum(plan(i)==("servicos",) for i in range(40))==10
    assert sum(plan(i)==("produtos",) for i in range(40))==10
    assert sum(len(plan(i))==2 for i in range(40))==20
