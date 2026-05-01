import pytest
from datetime import date
from decimal import Decimal
from edinvest.domain.operacao import Operacao, TipoOperacao


def test_tipo_operacao_all_values():
    expected = {"COMPRA", "VENDA", "BONIFICACAO", "DESDOBRAMENTO", "GRUPAMENTO"}
    assert {t.value for t in TipoOperacao} == expected


def test_operacao_compra_creation():
    op = Operacao(
        id="op1",
        portfolio_id="p1",
        ticker="PETR4",
        tipo=TipoOperacao.COMPRA,
        data=date(2024, 1, 15),
        quantidade=Decimal("100"),
        preco_unitario=Decimal("38.50"),
        taxas=Decimal("5.00"),
    )
    assert op.ticker == "PETR4"
    assert op.tipo == TipoOperacao.COMPRA
    assert op.quantidade == Decimal("100")
    assert op.preco_unitario == Decimal("38.50")
    assert op.taxas == Decimal("5.00")


def test_operacao_default_taxas_and_nota():
    op = Operacao(
        id="op1",
        portfolio_id="p1",
        ticker="VALE3",
        tipo=TipoOperacao.VENDA,
        data=date(2024, 3, 1),
        quantidade=Decimal("50"),
        preco_unitario=Decimal("70.00"),
    )
    assert op.taxas == Decimal("0")
    assert op.nota_id == ""


def test_operacao_is_frozen():
    op = Operacao(
        id="op1",
        portfolio_id="p1",
        ticker="PETR4",
        tipo=TipoOperacao.COMPRA,
        data=date(2024, 1, 15),
        quantidade=Decimal("100"),
        preco_unitario=Decimal("38.50"),
    )
    with pytest.raises(AttributeError):
        op.quantidade = Decimal("200")  # type: ignore


def test_tipo_operacao_from_value():
    assert TipoOperacao("COMPRA") == TipoOperacao.COMPRA
    assert TipoOperacao("DESDOBRAMENTO") == TipoOperacao.DESDOBRAMENTO
