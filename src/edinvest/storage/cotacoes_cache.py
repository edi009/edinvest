from datetime import datetime
from decimal import Decimal

from ..domain.cotacao import Cotacao
from .csv_repo import CsvRepo


class CotacoesCacheRepo(CsvRepo):
    fieldnames = ["ticker", "preco", "timestamp", "fonte"]

    def save(self, cotacao: Cotacao) -> None:
        rows = self.read_all()
        row = self._to_row(cotacao)
        for i, r in enumerate(rows):
            if r["ticker"] == cotacao.ticker:
                rows[i] = row
                break
        else:
            rows.append(row)
        self.write_all(rows)

    def get(self, ticker: str) -> Cotacao | None:
        for r in self.read_all():
            if r["ticker"] == ticker:
                return self._from_row(r)
        return None

    def get_all(self) -> list[Cotacao]:
        return [self._from_row(r) for r in self.read_all()]

    @staticmethod
    def _to_row(c: Cotacao) -> dict:
        return {
            "ticker": c.ticker,
            "preco": str(c.preco),
            "timestamp": c.timestamp.isoformat(),
            "fonte": c.fonte,
        }

    @staticmethod
    def _from_row(r: dict) -> Cotacao:
        return Cotacao(
            ticker=r["ticker"],
            preco=Decimal(r["preco"]),
            timestamp=datetime.fromisoformat(r["timestamp"]),
            fonte=r["fonte"],
        )
