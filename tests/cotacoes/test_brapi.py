from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest
import requests

from edinvest.cotacoes.brapi import BrapiProvider


def _make_response(results: list[dict], status_code: int = 200) -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = {"results": results}
    if status_code >= 400:
        resp.raise_for_status.side_effect = requests.HTTPError(response=resp)
    else:
        resp.raise_for_status.return_value = None
    return resp


def _petr4_result() -> dict:
    return {
        "symbol": "PETR4",
        "regularMarketPrice": 38.50,
        "updatedAt": "2024-04-10T14:30:00.000Z",
    }


def test_fetch_returns_empty_for_no_tickers():
    provider = BrapiProvider()
    assert provider.fetch([]) == {}


def test_fetch_returns_cotacoes_on_success():
    session = MagicMock()
    session.get.return_value = _make_response([_petr4_result()])
    provider = BrapiProvider(session=session)

    result = provider.fetch(["PETR4"])

    assert "PETR4" in result
    c = result["PETR4"]
    assert c.ticker == "PETR4"
    assert c.preco == Decimal("38.5")
    assert c.fonte == "brapi"


def test_fetch_with_multiple_tickers():
    results = [
        {"symbol": "PETR4", "regularMarketPrice": 38.50, "updatedAt": "2024-04-10T14:30:00.000Z"},
        {"symbol": "VALE3", "regularMarketPrice": 65.20, "updatedAt": "2024-04-10T14:30:00.000Z"},
    ]
    session = MagicMock()
    session.get.return_value = _make_response(results)
    provider = BrapiProvider(session=session)

    result = provider.fetch(["PETR4", "VALE3"])

    assert len(result) == 2
    assert result["PETR4"].preco == Decimal("38.5")
    assert result["VALE3"].preco == Decimal("65.2")


def test_fetch_raises_on_http_error():
    session = MagicMock()
    session.get.return_value = _make_response([], status_code=500)
    provider = BrapiProvider(session=session)

    with pytest.raises(requests.HTTPError):
        provider.fetch(["PETR4"])


def test_fetch_raises_on_network_error():
    session = MagicMock()
    session.get.side_effect = requests.ConnectionError("offline")
    provider = BrapiProvider(session=session)

    with pytest.raises(requests.ConnectionError):
        provider.fetch(["PETR4"])


def test_fetch_includes_token_when_provided():
    session = MagicMock()
    session.get.return_value = _make_response([_petr4_result()])
    provider = BrapiProvider(token="mytoken", session=session)

    provider.fetch(["PETR4"])

    call_kwargs = session.get.call_args
    params = call_kwargs[1].get("params", call_kwargs[0][1] if len(call_kwargs[0]) > 1 else {})
    assert params.get("token") == "mytoken"


def test_fetch_ibov_ticker():
    results = [
        {"symbol": "^BVSP", "regularMarketPrice": 128500.0, "updatedAt": "2024-04-10T14:30:00.000Z"},
    ]
    session = MagicMock()
    session.get.return_value = _make_response(results)
    provider = BrapiProvider(session=session)

    result = provider.fetch(["^BVSP"])

    assert "^BVSP" in result
    assert result["^BVSP"].fonte == "brapi"


def test_fetch_parses_timestamp():
    session = MagicMock()
    session.get.return_value = _make_response([_petr4_result()])
    provider = BrapiProvider(session=session)

    result = provider.fetch(["PETR4"])

    c = result["PETR4"]
    assert c.timestamp == datetime(2024, 4, 10, 14, 30, 0, tzinfo=timezone.utc)


def test_fetch_uses_now_when_no_updated_at():
    results = [{"symbol": "PETR4", "regularMarketPrice": 38.50}]
    session = MagicMock()
    session.get.return_value = _make_response(results)
    provider = BrapiProvider(session=session)

    result = provider.fetch(["PETR4"])

    assert result["PETR4"].timestamp is not None
