from decimal import Decimal
from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import create_engine, event, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.database import Base
from app.core.permissions import matrix
from app.model.cadastro_model import Cadastro
from app.model.estoque_model import Almoxarifado, LocalizacaoEstoque, ProdutoEstoque, SaldoEstoque
from app.schema.estoque_schema import AlmoxarifadoInput, LocalizacaoInput, LocalizacaoEdicao, ProdutoEstoqueInput, LimitesInput, PosicaoInput
from app.service.estoque_service import EstoqueService as S
from app.service.cadastro_service import CadastroService

ADMIN=SimpleNamespace(perfil_id="ADMIN", email="admin@example.test")
READONLY=SimpleNamespace(perfil_id="LEITURA", email="leitura@example.test")


@pytest.fixture
def db():
    engine=create_engine("sqlite://")
    @event.listens_for(engine,"connect")
    def fk(conn, _):
        conn.execute("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(engine, tables=[Cadastro.__table__,Almoxarifado.__table__,LocalizacaoEstoque.__table__,ProdutoEstoque.__table__,SaldoEstoque.__table__])
    with Session(engine) as session:
        session.execute(text("CREATE TABLE perfil_permissao (perfil_id TEXT, modulo TEXT, operacao TEXT)"))
        session.execute(text("INSERT INTO perfil_permissao VALUES ('LEITURA','estoque_saldos','consultar'),('LEITURA','almoxarifados','consultar')"))
        session.add_all([Cadastro(categoria="produtos",nome="Tinta",unidade="L",preco=Decimal("35"),usr_inclusao=ADMIN.email,usr_modificacao=ADMIN.email),
                         Cadastro(categoria="servicos",nome="Pintura",unidade="UN",preco=Decimal("80"),usr_inclusao=ADMIN.email,usr_modificacao=ADMIN.email)])
        session.commit()
        yield session
    engine.dispose()


def setup_positions(db):
    a=S.save_warehouse(db,ADMIN,AlmoxarifadoInput(codigo="cent",nome="Central"))
    b=S.save_warehouse(db,ADMIN,AlmoxarifadoInput(codigo="ext",nome="Externo"))
    x=S.save_location(db,ADMIN,LocalizacaoInput(almoxarifado_id=a["id"],codigo="A1",descricao="Estante A"))
    y=S.save_location(db,ADMIN,LocalizacaoInput(almoxarifado_id=b["id"],codigo="A1",descricao="Estante A"))
    config=S.save_config(db,ADMIN,ProdutoEstoqueInput(produto_id=1,almoxarifado_id=a["id"],minimo="2.125",maximo="20"))
    return a,b,x,y,config


@pytest.mark.parametrize("kwargs",[
    {"minimo":"-1"}, {"minimo":"1.1111"}, {"minimo":"NaN"},
    {"minimo":"5","maximo":"4"}, {"maximo":"-1"}, {"minimo":"1000000000000"},
    {"fisico":10}, {"custo_medio":10},
])
def test_invalid_limits_or_mutation(kwargs):
    with pytest.raises(ValidationError):
        LimitesInput(**kwargs)


def test_limits_optional_and_fractional():
    assert LimitesInput(minimo="1.234").minimo==Decimal("1.234")
    assert LimitesInput().maximo is None
    assert LimitesInput(minimo="0",maximo="0").maximo==0


def test_normalization_and_duplicate(db):
    a,_,_,_,_=setup_positions(db)
    assert a["codigo"]=="CENT"
    with pytest.raises(HTTPException) as exc:
        S.save_warehouse(db,ADMIN,AlmoxarifadoInput(codigo=" cent ",nome="Outro"))
    assert exc.value.status_code==409
    assert len(S.list(db,ADMIN,Almoxarifado))==2


def test_location_scope_and_product_category(db):
    a,b,x,y,c=setup_positions(db)
    assert x["codigo"]==y["codigo"]=="A1"
    with pytest.raises(HTTPException) as exc:
        S.add_position(db,ADMIN,PosicaoInput(produto_estoque_id=c["id"],localizacao_id=y["id"]))
    assert exc.value.status_code==422
    with pytest.raises(HTTPException) as exc:
        S.save_config(db,ADMIN,ProdutoEstoqueInput(produto_id=2,almoxarifado_id=b["id"]))
    assert exc.value.status_code==404
    with pytest.raises(ValidationError):
        LocalizacaoEdicao(codigo="a",descricao="a",almoxarifado_id=b["id"])


def test_zero_balance_position_and_separate_price(db):
    a,b,x,y,c=setup_positions(db)
    S.save_config(db,ADMIN,ProdutoEstoqueInput(produto_id=1,almoxarifado_id=b["id"],minimo=7))
    p=S.add_position(db,ADMIN,PosicaoInput(produto_estoque_id=c["id"],localizacao_id=x["id"]))
    balances=S.balances(db,ADMIN)
    assert len(balances)==2
    balance=next(r for r in balances if r["id"]==c["id"])
    assert all(Decimal(balance[k])==0 for k in ("fisico","reservado","disponivel","custo_medio"))
    assert balance["posicoes"][0]["id"]==p["id"]
    assert db.get(Cadastro,1).preco==Decimal("35")
    with pytest.raises(HTTPException) as exc:
        S.add_position(db,ADMIN,PosicaoInput(produto_estoque_id=c["id"],localizacao_id=x["id"]))
    assert exc.value.status_code==409


@pytest.mark.parametrize("physical,reserved",[(-1,0),(1,-1),(1,2)])
def test_db_rejects_invalid_balances(db,physical,reserved):
    a,b,x,y,c=setup_positions(db)
    db.add(SaldoEstoque(produto_estoque_id=c["id"],almoxarifado_id=a["id"],localizacao_id=x["id"],fisico=physical,reservado=reserved,usr_inclusao=ADMIN.email,usr_modificacao=ADMIN.email))
    with pytest.raises(IntegrityError):
        db.commit()


def test_db_rejects_cross_warehouse(db):
    a,b,x,y,c=setup_positions(db)
    db.add(SaldoEstoque(produto_estoque_id=c["id"],almoxarifado_id=a["id"],localizacao_id=y["id"],fisico=0,reservado=0,usr_inclusao=ADMIN.email,usr_modificacao=ADMIN.email))
    with pytest.raises(IntegrityError):
        db.commit()


def test_linked_records_protected_and_soft_delete(db):
    a,b,x,y,c=setup_positions(db)
    p=S.add_position(db,ADMIN,PosicaoInput(produto_estoque_id=c["id"],localizacao_id=x["id"]))
    for model,id in [(Almoxarifado,a["id"]),(LocalizacaoEstoque,x["id"]),(ProdutoEstoque,c["id"])]:
        with pytest.raises(HTTPException) as exc:
            S.remove(db,ADMIN,model,id)
        assert exc.value.status_code==409
    with pytest.raises(HTTPException) as exc:
        CadastroService.delete(db,ADMIN,"produtos",1)
    assert exc.value.status_code==409
    saldo=db.get(SaldoEstoque,p["id"])
    saldo.fisico=Decimal("1")
    db.commit()
    with pytest.raises(HTTPException) as exc:
        S.remove(db,ADMIN,SaldoEstoque,p["id"])
    assert exc.value.status_code==409
    saldo.fisico=Decimal("0")
    db.commit()
    S.remove(db,ADMIN,SaldoEstoque,p["id"])
    assert not S.positions(db,ADMIN,c["id"])
    assert db.get(SaldoEstoque,p["id"]).fl_delete=="1"
    assert db.get(SaldoEstoque,p["id"]).usr_delete==ADMIN.email
    new=S.add_position(db,ADMIN,PosicaoInput(produto_estoque_id=c["id"],localizacao_id=x["id"]))
    assert new["id"]==p["id"]


def test_readonly_permissions(db):
    setup_positions(db)
    assert len(S.list(db,READONLY,Almoxarifado))==2
    assert len(S.balances(db,READONLY))==1
    assert matrix(db,"ADMIN")["estoque_saldos"]==["consultar"]
    with pytest.raises(HTTPException) as exc:
        S.save_warehouse(db,READONLY,AlmoxarifadoInput(codigo="X",nome="Bloqueado"))
    assert exc.value.status_code==403
    with pytest.raises(HTTPException) as exc:
        S.list(db,READONLY,ProdutoEstoque)
    assert exc.value.status_code==403
