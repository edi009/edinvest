from abc import ABC, abstractmethod

from ..domain.cotacao import Cotacao


class ProviderCotacoes(ABC):
    @abstractmethod
    def fetch(self, tickers: list[str]) -> dict[str, Cotacao]:
        """Fetch quotes for the given tickers. Returns a dict keyed by ticker."""
        ...
