import os
from datetime import datetime, timezone
from decimal import Decimal

import requests

from ..domain.cotacao import Cotacao
from .base import ProviderCotacoes

BRAPI_BASE_URL = "https://brapi.dev/api"


class BrapiProvider(ProviderCotacoes):
    def __init__(
        self,
        token: str | None = None,
        session: requests.Session | None = None,
    ) -> None:
        self._token = token or os.environ.get("BRAPI_TOKEN")
        self._session = session or requests.Session()

    def fetch(self, tickers: list[str]) -> dict[str, Cotacao]:
        if not tickers:
            return {}

        joined = ",".join(tickers)
        url = f"{BRAPI_BASE_URL}/quote/{joined}"
        params: dict[str, str] = {}
        if self._token:
            params["token"] = self._token

        resp = self._session.get(url, params=params, timeout=10)
        resp.raise_for_status()

        data = resp.json()
        now = datetime.now(tz=timezone.utc)
        result: dict[str, Cotacao] = {}

        for item in data.get("results", []):
            symbol: str = item["symbol"]
            price = Decimal(str(item["regularMarketPrice"]))
            updated_at = item.get("updatedAt")
            if updated_at:
                try:
                    ts = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
                except (ValueError, AttributeError):
                    ts = now
            else:
                ts = now

            result[symbol] = Cotacao(ticker=symbol, preco=price, timestamp=ts, fonte="brapi")

        return result
