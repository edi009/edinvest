from datetime import datetime, timezone
from decimal import Decimal

import yfinance as yf

from ..domain.cotacao import Cotacao
from .base import ProviderCotacoes


class YfinanceProvider(ProviderCotacoes):
    def fetch(self, tickers: list[str]) -> dict[str, Cotacao]:
        if not tickers:
            return {}

        result: dict[str, Cotacao] = {}
        now = datetime.now(tz=timezone.utc)

        for ticker in tickers:
            yf_ticker = self._to_yf_ticker(ticker)
            try:
                info = yf.Ticker(yf_ticker).fast_info
                price = info.last_price
                if price is None:
                    continue
                result[ticker] = Cotacao(
                    ticker=ticker,
                    preco=Decimal(str(round(price, 2))),
                    timestamp=now,
                    fonte="yfinance",
                )
            except Exception:
                continue

        return result

    @staticmethod
    def _to_yf_ticker(ticker: str) -> str:
        if ticker.startswith("^"):
            return ticker
        return f"{ticker}.SA"
