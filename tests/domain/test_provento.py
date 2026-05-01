import pytest
from datetime import date
from decimal import Decimal
from edinvest.domain.provento import Provento, TipoProvento


def test_tipo_provento_all_values():
    expected = {"DIVIDENDO", "JCP", "RENDIMENTO"}
    assert {t.value for t in TipoProvento} == expected


def test_provento_creation():
    p = Provento(
        id="prov1",
        portfolio_id="p1",
        ticker="HGLG11",
        tipo=TipoProvento.RENDIMENTO,
        data_pagamento=date(2024, 2, 10),
        valor_total=Decimal("150.00"),
        irrf=Decimal("0"),
    )
    assert p.ticker == "HGLG11"
    assert p.tipo == TipoProvento.RENDIMENTO
    assert p.valor_total == Decimal("150.00")


def test_provento_default_irrf():
    p = Provento(
        id="prov1",
        portfolio_id="p1",
        ticker="PETR4",
        tipo=TipoProvento.JCP,
        data_pagamento=date(2024, 1, 5),
        valor_total=Decimal("100.00"),
    )
    assert p.irrf == Decimal("0")


def test_provento_is_frozen():
    p = Provento(
        id="prov1",
        portfolio_id="p1",
        ticker="PETR4",
        tipo=TipoProvento.DIVIDENDO,
        data_pagamento=date(2024, 1, 5),
        valor_total=Decimal("50.00"),
    )
    with pytest.raises(AttributeError):
        p.valor_total = Decimal("100.00")  # type: ignore
