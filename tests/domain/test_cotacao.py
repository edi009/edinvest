import pytest
from datetime import datetime, timezone
from decimal import Decimal
from edinvest.domain.cotacao import Cotacao


def test_cotacao_creation():
    ts = datetime(2024, 4, 10, 14, 30, tzinfo=timezone.utc)
    c = Cotacao(ticker="PETR4", preco=Decimal("38.50"), timestamp=ts, fonte="brapi")
    assert c.ticker == "PETR4"
    assert c.preco == Decimal("38.50")
    assert c.timestamp == ts
    assert c.fonte == "brapi"


def test_cotacao_is_frozen():
    ts = datetime(2024, 4, 10, 14, 30, tzinfo=timezone.utc)
    c = Cotacao(ticker="PETR4", preco=Decimal("38.50"), timestamp=ts, fonte="brapi")
    with pytest.raises(AttributeError):
        c.preco = Decimal("40.00")  # type: ignore
