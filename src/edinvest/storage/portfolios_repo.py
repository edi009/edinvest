from decimal import Decimal

from ..domain.ativo import ClasseAtivo
from ..domain.portfolio import MetaAlocacao, Portfolio
from .csv_repo import CsvRepo


class PortfoliosRepo(CsvRepo):
    fieldnames = ["id", "nome", "descricao"]

    def save(self, portfolio: Portfolio) -> None:
        rows = self.read_all()
        row = {"id": portfolio.id, "nome": portfolio.nome, "descricao": portfolio.descricao}
        for i, r in enumerate(rows):
            if r["id"] == portfolio.id:
                rows[i] = row
                break
        else:
            rows.append(row)
        self.write_all(rows)

    def get_all(self) -> list[Portfolio]:
        return [
            Portfolio(id=r["id"], nome=r["nome"], descricao=r["descricao"])
            for r in self.read_all()
        ]

    def get_by_id(self, portfolio_id: str) -> Portfolio | None:
        for r in self.read_all():
            if r["id"] == portfolio_id:
                return Portfolio(id=r["id"], nome=r["nome"], descricao=r["descricao"])
        return None

    def delete(self, portfolio_id: str) -> None:
        rows = [r for r in self.read_all() if r["id"] != portfolio_id]
        self.write_all(rows)


class PortfolioMetasRepo(CsvRepo):
    fieldnames = ["portfolio_id", "classe", "percentual"]

    def save_metas(self, portfolio_id: str, metas: list[MetaAlocacao]) -> None:
        total = sum(m.percentual for m in metas)
        if total != Decimal("100"):
            raise ValueError(
                f"A soma das metas deve ser 100%, mas é {total}%"
            )
        rows = [r for r in self.read_all() if r["portfolio_id"] != portfolio_id]
        for meta in metas:
            rows.append(
                {
                    "portfolio_id": meta.portfolio_id,
                    "classe": meta.classe.value,
                    "percentual": str(meta.percentual),
                }
            )
        self.write_all(rows)

    def get_metas(self, portfolio_id: str) -> list[MetaAlocacao]:
        return [
            MetaAlocacao(
                portfolio_id=r["portfolio_id"],
                classe=ClasseAtivo(r["classe"]),
                percentual=Decimal(r["percentual"]),
            )
            for r in self.read_all()
            if r["portfolio_id"] == portfolio_id
        ]
