from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from edinvest.domain.cotacao import Cotacao
from edinvest.storage.cotacoes_cache import CotacoesCacheRepo
from edinvest.cotacoes.service import CotacoesService


def _now() -> datetime:
    return datetime.now(tz=timezone.utc)


def _cotacao(ticker: str = "PETR4", preco: str = "38.50", fonte: str = "brapi") -> Cotacao:
    return Cotacao(ticker=ticker, preco=Decimal(preco), timestamp=_now(), fonte=fonte)


def _stale_cotacao(ticker: str = "PETR4") -> Cotacao:
    old_ts = _now() - timedelta(hours=2)
    return Cotacao(ticker=ticker, preco=Decimal("38.50"), timestamp=old_ts, fonte="brapi")


def _make_provider(results: dict[str, Cotacao] | None = None, raises: Exception | None = None) -> MagicMock:
    p = MagicMock()
    if raises:
        p.fetch.side_effect = raises
    else:
        p.fetch.return_value = results or {}
    return p


@pytest.fixture
def cache_repo(tmp_data_dir: Path) -> CotacoesCacheRepo:
    return CotacoesCacheRepo(tmp_data_dir / "cotacoes_cache.csv")


def test_fetch_returns_empty_when_no_data(cache_repo: CotacoesCacheRepo):
    provider = _make_provider({})
    service = CotacoesService(cache_repo=cache_repo, providers=[provider])

    result = service.fetch(["PETR4"])

    assert result == {}


def test_fetch_uses_fresh_cache_without_calling_providers(cache_repo: CotacoesCacheRepo):
    fresh = _cotacao("PETR4")
    cache_repo.save(fresh)
    provider = _make_provider({})
    service = CotacoesService(cache_repo=cache_repo, providers=[provider], ttl_minutes=60)

    result = service.fetch(["PETR4"])

    assert "PETR4" in result
    provider.fetch.assert_not_called()


def test_fetch_calls_provider_when_cache_stale(cache_repo: CotacoesCacheRepo):
    cache_repo.save(_stale_cotacao("PETR4"))
    live = _cotacao("PETR4", "40.00", "brapi")
    provider = _make_provider({"PETR4": live})
    service = CotacoesService(cache_repo=cache_repo, providers=[provider], ttl_minutes=15)

    result = service.fetch(["PETR4"])

    assert result["PETR4"].preco == Decimal("40.00")
    provider.fetch.assert_called_once()


def test_fetch_calls_provider_when_no_cache(cache_repo: CotacoesCacheRepo):
    live = _cotacao("PETR4")
    provider = _make_provider({"PETR4": live})
    service = CotacoesService(cache_repo=cache_repo, providers=[provider])

    result = service.fetch(["PETR4"])

    assert "PETR4" in result
    provider.fetch.assert_called_once()


def test_fetch_saves_result_to_cache(cache_repo: CotacoesCacheRepo):
    live = _cotacao("PETR4", "40.00")
    provider = _make_provider({"PETR4": live})
    service = CotacoesService(cache_repo=cache_repo, providers=[provider])

    service.fetch(["PETR4"])

    saved = cache_repo.get("PETR4")
    assert saved is not None
    assert saved.preco == Decimal("40.00")


def test_fetch_falls_back_to_second_provider_when_first_fails(cache_repo: CotacoesCacheRepo):
    first = _make_provider(raises=Exception("BRAPI down"))
    live = _cotacao("PETR4", "38.50", "yfinance")
    second = _make_provider({"PETR4": live})
    service = CotacoesService(cache_repo=cache_repo, providers=[first, second], ttl_minutes=15)

    result = service.fetch(["PETR4"])

    assert "PETR4" in result
    assert result["PETR4"].fonte == "yfinance"


def test_fetch_uses_stale_cache_when_all_providers_fail(cache_repo: CotacoesCacheRepo):
    cache_repo.save(_stale_cotacao("PETR4"))
    first = _make_provider(raises=Exception("BRAPI down"))
    second = _make_provider(raises=Exception("yfinance down"))
    service = CotacoesService(cache_repo=cache_repo, providers=[first, second], ttl_minutes=15)

    result = service.fetch(["PETR4"])

    assert "PETR4" in result
    assert result["PETR4"].preco == Decimal("38.50")


def test_fetch_returns_empty_when_all_fail_and_no_cache(cache_repo: CotacoesCacheRepo):
    first = _make_provider(raises=Exception("BRAPI down"))
    second = _make_provider(raises=Exception("yfinance down"))
    service = CotacoesService(cache_repo=cache_repo, providers=[first, second])

    result = service.fetch(["PETR4"])

    assert result == {}


def test_fetch_multiple_tickers_partial_cache(cache_repo: CotacoesCacheRepo):
    cache_repo.save(_cotacao("PETR4"))
    live = _cotacao("VALE3", "65.20")
    provider = _make_provider({"VALE3": live})
    service = CotacoesService(cache_repo=cache_repo, providers=[provider], ttl_minutes=60)

    result = service.fetch(["PETR4", "VALE3"])

    assert "PETR4" in result
    assert "VALE3" in result
    provider.fetch.assert_called_once_with(["VALE3"])


def test_refresh_all_fetches_all_cached_tickers(cache_repo: CotacoesCacheRepo):
    cache_repo.save(_stale_cotacao("PETR4"))
    cache_repo.save(_stale_cotacao("VALE3"))
    live = {
        "PETR4": _cotacao("PETR4", "39.00"),
        "VALE3": _cotacao("VALE3", "66.00"),
    }
    provider = _make_provider(live)
    service = CotacoesService(cache_repo=cache_repo, providers=[provider], ttl_minutes=15)

    result = service.refresh_all()

    assert len(result) == 2
    assert result["PETR4"].preco == Decimal("39.00")
    assert result["VALE3"].preco == Decimal("66.00")


def test_refresh_all_returns_empty_when_cache_empty(cache_repo: CotacoesCacheRepo):
    provider = _make_provider({})
    service = CotacoesService(cache_repo=cache_repo, providers=[provider])

    result = service.refresh_all()

    assert result == {}
    provider.fetch.assert_not_called()
