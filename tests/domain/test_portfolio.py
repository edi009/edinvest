import pytest
from decimal import Decimal
from edinvest.domain.portfolio import Portfolio, MetaAlocacao
from edinvest.domain.ativo import ClasseAtivo


def test_portfolio_creation():
    p = Portfolio(id="p1", nome="Pessoal", descricao="Meu portfólio")
    assert p.id == "p1"
    assert p.nome == "Pessoal"
    assert p.descricao == "Meu portfólio"


def test_portfolio_default_descricao():
    p = Portfolio(id="p1", nome="Pessoal")
    assert p.descricao == ""


def test_portfolio_is_frozen():
    p = Portfolio(id="p1", nome="Pessoal")
    with pytest.raises(AttributeError):
        p.nome = "Outro"  # type: ignore


def test_meta_alocacao_creation():
    meta = MetaAlocacao(
        portfolio_id="p1",
        classe=ClasseAtivo.ACAO,
        percentual=Decimal("40"),
    )
    assert meta.portfolio_id == "p1"
    assert meta.classe == ClasseAtivo.ACAO
    assert meta.percentual == Decimal("40")


def test_meta_alocacao_is_frozen():
    meta = MetaAlocacao(
        portfolio_id="p1",
        classe=ClasseAtivo.FII,
        percentual=Decimal("30"),
    )
    with pytest.raises(AttributeError):
        meta.percentual = Decimal("50")  # type: ignore
