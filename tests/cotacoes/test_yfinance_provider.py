from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest

from edinvest.cotacoes.yfinance_provider import YfinanceProvider


def _make_fast_info(price: float | None) -> MagicMock:
    info = MagicMock()
    info.last_price = price
    return info


def _make_ticker(price: float | None) -> MagicMock:
    t = MagicMock()
    t.fast_info = _make_fast_info(price)
    return t


def test_fetch_returns_empty_for_no_tickers():
    provider = YfinanceProvider()
    assert provider.fetch([]) == {}


def test_fetch_appends_sa_suffix_for_b3_stocks():
    with patch("edinvest.cotacoes.yfinance_provider.yf") as mock_yf:
        mock_yf.Ticker.return_value = _make_ticker(38.50)
        provider = YfinanceProvider()
        provider.fetch(["PETR4"])
        mock_yf.Ticker.assert_called_once_with("PETR4.SA")


def test_fetch_does_not_append_sa_for_index():
    with patch("edinvest.cotacoes.yfinance_provider.yf") as mock_yf:
        mock_yf.Ticker.return_value = _make_ticker(128500.0)
        provider = YfinanceProvider()
        provider.fetch(["^BVSP"])
        mock_yf.Ticker.assert_called_once_with("^BVSP")


def test_fetch_returns_cotacoes_with_correct_values():
    with patch("edinvest.cotacoes.yfinance_provider.yf") as mock_yf:
        mock_yf.Ticker.return_value = _make_ticker(38.50)
        provider = YfinanceProvider()
        result = provider.fetch(["PETR4"])

    assert "PETR4" in result
    c = result["PETR4"]
    assert c.ticker == "PETR4"
    assert c.preco == Decimal("38.5")
    assert c.fonte == "yfinance"


def test_fetch_skips_ticker_when_price_is_none():
    with patch("edinvest.cotacoes.yfinance_provider.yf") as mock_yf:
        mock_yf.Ticker.return_value = _make_ticker(None)
        provider = YfinanceProvider()
        result = provider.fetch(["PETR4"])

    assert "PETR4" not in result


def test_fetch_skips_ticker_on_exception():
    with patch("edinvest.cotacoes.yfinance_provider.yf") as mock_yf:
        mock_yf.Ticker.side_effect = Exception("yfinance error")
        provider = YfinanceProvider()
        result = provider.fetch(["PETR4"])

    assert result == {}


def test_fetch_partial_results():
    def make_ticker(symbol):
        if symbol == "PETR4.SA":
            return _make_ticker(38.50)
        return _make_ticker(None)

    with patch("edinvest.cotacoes.yfinance_provider.yf") as mock_yf:
        mock_yf.Ticker.side_effect = make_ticker
        provider = YfinanceProvider()
        result = provider.fetch(["PETR4", "VALE3"])

    assert "PETR4" in result
    assert "VALE3" not in result


def test_fetch_returns_fonte_yfinance():
    with patch("edinvest.cotacoes.yfinance_provider.yf") as mock_yf:
        mock_yf.Ticker.return_value = _make_ticker(65.20)
        provider = YfinanceProvider()
        result = provider.fetch(["VALE3"])

    assert result["VALE3"].fonte == "yfinance"
