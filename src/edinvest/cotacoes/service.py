from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..config import settings
from ..domain.cotacao import Cotacao
from ..storage.cotacoes_cache import CotacoesCacheRepo
from .base import ProviderCotacoes
from .brapi import BrapiProvider
from .yfinance_provider import YfinanceProvider


class CotacoesService:
    def __init__(
        self,
        cache_repo: CotacoesCacheRepo,
        providers: list[ProviderCotacoes] | None = None,
        ttl_minutes: int | None = None,
    ) -> None:
        self._cache = cache_repo
        self._providers = (
            providers if providers is not None else [BrapiProvider(), YfinanceProvider()]
        )
        ttl = ttl_minutes if ttl_minutes is not None else settings.cotacoes_ttl_minutes
        self._ttl = timedelta(minutes=ttl)

    def fetch(self, tickers: list[str]) -> dict[str, Cotacao]:
        if not tickers:
            return {}

        now = datetime.now(tz=timezone.utc)
        result: dict[str, Cotacao] = {}
        stale_cache: dict[str, Cotacao] = {}
        needs_live: list[str] = []

        for ticker in tickers:
            cached = self._cache.get(ticker)
            if cached is not None:
                age = now - cached.timestamp
                if age <= self._ttl:
                    result[ticker] = cached
                else:
                    stale_cache[ticker] = cached
                    needs_live.append(ticker)
            else:
                needs_live.append(ticker)

        remaining = list(needs_live)
        for provider in self._providers:
            if not remaining:
                break
            try:
                fetched = provider.fetch(remaining)
                for ticker, cotacao in fetched.items():
                    result[ticker] = cotacao
                    self._cache.save(cotacao)
                remaining = [t for t in remaining if t not in result]
            except Exception:
                continue

        for ticker in remaining:
            if ticker in stale_cache:
                result[ticker] = stale_cache[ticker]

        return result

    def refresh_all(self) -> dict[str, Cotacao]:
        tickers = [c.ticker for c in self._cache.get_all()]
        if not tickers:
            return {}
        result: dict[str, Cotacao] = {}
        stale_cache: dict[str, Cotacao] = {}

        for c in self._cache.get_all():
            stale_cache[c.ticker] = c

        remaining = list(tickers)
        for provider in self._providers:
            if not remaining:
                break
            try:
                fetched = provider.fetch(remaining)
                for ticker, cotacao in fetched.items():
                    result[ticker] = cotacao
                    self._cache.save(cotacao)
                remaining = [t for t in remaining if t not in result]
            except Exception:
                continue

        for ticker in remaining:
            if ticker in stale_cache:
                result[ticker] = stale_cache[ticker]

        return result


def make_service(data_dir: Path | None = None) -> CotacoesService:
    data_dir = data_dir or settings.data_dir
    cache_repo = CotacoesCacheRepo(data_dir / "cotacoes_cache.csv")
    return CotacoesService(cache_repo=cache_repo)
