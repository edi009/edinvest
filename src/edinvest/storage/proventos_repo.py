from datetime import date
from decimal import Decimal

from ..domain.provento import Provento, TipoProvento
from .csv_repo import CsvRepo


class ProventosRepo(CsvRepo):
    fieldnames = [
        "id",
        "portfolio_id",
        "ticker",
        "tipo",
        "data_pagamento",
        "valor_total",
        "irrf",
    ]

    def save(self, provento: Provento) -> None:
        rows = self.read_all()
        rows.append(self._to_row(provento))
        self.write_all(rows)

    def get_all(self) -> list[Provento]:
        return [self._from_row(r) for r in self.read_all()]

    def get_by_portfolio(self, portfolio_id: str) -> list[Provento]:
        return [self._from_row(r) for r in self.read_all() if r["portfolio_id"] == portfolio_id]

    @staticmethod
    def _to_row(p: Provento) -> dict:
        return {
            "id": p.id,
            "portfolio_id": p.portfolio_id,
            "ticker": p.ticker,
            "tipo": p.tipo.value,
            "data_pagamento": p.data_pagamento.isoformat(),
            "valor_total": str(p.valor_total),
            "irrf": str(p.irrf),
        }

    @staticmethod
    def _from_row(r: dict) -> Provento:
        return Provento(
            id=r["id"],
            portfolio_id=r["portfolio_id"],
            ticker=r["ticker"],
            tipo=TipoProvento(r["tipo"]),
            data_pagamento=date.fromisoformat(r["data_pagamento"]),
            valor_total=Decimal(r["valor_total"]),
            irrf=Decimal(r["irrf"]),
        )
