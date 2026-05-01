from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
import pytest
from edinvest.domain.cotacao import Cotacao
from edinvest.storage.cotacoes_cache import CotacoesCacheRepo


@pytest.fixture
def repo(tmp_data_dir: Path) -> CotacoesCacheRepo:
    return CotacoesCacheRepo(tmp_data_dir / "cotacoes_cache.csv")


def _cotacao(ticker: str = "PETR4") -> Cotacao:
    return Cotacao(
        ticker=ticker,
        preco=Decimal("38.50"),
        timestamp=datetime(2024, 4, 10, 14, 30, tzinfo=timezone.utc),
        fonte="brapi",
    )


def test_get_returns_none_when_empty(repo: CotacoesCacheRepo):
    assert repo.get("PETR4") is None


def test_save_and_get(repo: CotacoesCacheRepo):
    c = _cotacao()
    repo.save(c)
    result = repo.get("PETR4")
    assert result is not None
    assert result.preco == Decimal("38.50")
    assert result.fonte == "brapi"


def test_save_upserts_by_ticker(repo: CotacoesCacheRepo):
    c1 = Cotacao(
        ticker="PETR4",
        preco=Decimal("38.50"),
        timestamp=datetime(2024, 4, 10, 14, 30, tzinfo=timezone.utc),
        fonte="brapi",
    )
    c2 = Cotacao(
        ticker="PETR4",
        preco=Decimal("39.00"),
        timestamp=datetime(2024, 4, 10, 15, 0, tzinfo=timezone.utc),
        fonte="yfinance",
    )
    repo.save(c1)
    repo.save(c2)
    all_c = repo.get_all()
    assert len(all_c) == 1
    assert repo.get("PETR4").preco == Decimal("39.00")  # type: ignore


def test_save_multiple_tickers(repo: CotacoesCacheRepo):
    repo.save(_cotacao("PETR4"))
    repo.save(_cotacao("VALE3"))
    assert len(repo.get_all()) == 2


def test_preserves_timestamp(repo: CotacoesCacheRepo):
    ts = datetime(2024, 4, 10, 14, 30, 0, tzinfo=timezone.utc)
    c = Cotacao(ticker="PETR4", preco=Decimal("38.50"), timestamp=ts, fonte="brapi")
    repo.save(c)
    result = repo.get("PETR4")
    assert result is not None
    assert result.timestamp == ts
