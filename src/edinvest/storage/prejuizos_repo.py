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
        rows = self.read_all()
        row = {
            "portfolio_id": prejuizo.portfolio_id,
            "categoria": prejuizo.categoria,
            "valor": str(prejuizo.valor),
        }
        for i, r in enumerate(rows):
            if r["portfolio_id"] == prejuizo.portfolio_id and r["categoria"] == prejuizo.categoria:
                rows[i] = row
                break
        else:
            rows.append(row)
        self.write_all(rows)

    def get(self, portfolio_id: str, categoria: str) -> PrejuizoAcumulado | None:
        for r in self.read_all():
            if r["portfolio_id"] == portfolio_id and r["categoria"] == categoria:
                return PrejuizoAcumulado(
                    portfolio_id=r["portfolio_id"],
                    categoria=r["categoria"],
                    valor=Decimal(r["valor"]),
                )
        return None

    def get_all(self) -> list[PrejuizoAcumulado]:
        return [
            PrejuizoAcumulado(
                portfolio_id=r["portfolio_id"],
                categoria=r["categoria"],
                valor=Decimal(r["valor"]),
            )
            for r in self.read_all()
        ]
