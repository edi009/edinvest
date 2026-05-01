from dataclasses import dataclass
from decimal import Decimal

from .csv_repo import CsvRepo


@dataclass(frozen=True)
class PrejuizoAcumulado:
    portfolio_id: str
    categoria: str
    valor: Decimal


class PrejuizosRepo(CsvRepo):
    fieldnames = ["portfolio_id", "categoria", "valor"]

    def save(self, prejuizo: PrejuizoAcumulado) -> None:
        self._upsert(self._to_row(prejuizo), ["portfolio_id", "categoria"])

    def get(self, portfolio_id: str, categoria: str) -> PrejuizoAcumulado | None:
        for r in self.read_all():
            if r["portfolio_id"] == portfolio_id and r["categoria"] == categoria:
                return self._from_row(r)
        return None

    def get_all(self) -> list[PrejuizoAcumulado]:
        return [self._from_row(r) for r in self.read_all()]

    @staticmethod
    def _to_row(p: PrejuizoAcumulado) -> dict:
        return {"portfolio_id": p.portfolio_id, "categoria": p.categoria, "valor": str(p.valor)}

    @staticmethod
    def _from_row(r: dict) -> PrejuizoAcumulado:
        return PrejuizoAcumulado(
            portfolio_id=r["portfolio_id"],
            categoria=r["categoria"],
            valor=Decimal(r["valor"]),
        )
