from decimal import Decimal

from ..domain.ativo import ClasseAtivo
from ..domain.portfolio import MetaAlocacao, Portfolio
from .csv_repo import CsvRepo


class PortfoliosRepo(CsvRepo):
    fieldnames = ["id", "nome", "descricao"]

    def save(self, portfolio: Portfolio) -> None:
        self._upsert(self._to_row(portfolio), "id")

    def get_all(self) -> list[Portfolio]:
        return [self._from_row(r) for r in self.read_all()]

    def get_by_id(self, portfolio_id: str) -> Portfolio | None:
        for r in self.read_all():
            if r["id"] == portfolio_id:
                return self._from_row(r)
        return None

    def delete(self, portfolio_id: str) -> None:
        rows = [r for r in self.read_all() if r["id"] != portfolio_id]
        self.write_all(rows)

    @staticmethod
    def _to_row(p: Portfolio) -> dict:
        return {"id": p.id, "nome": p.nome, "descricao": p.descricao}

    @staticmethod
    def _from_row(r: dict) -> Portfolio:
        return Portfolio(id=r["id"], nome=r["nome"], descricao=r["descricao"])


class PortfolioMetasRepo(CsvRepo):
    fieldnames = ["portfolio_id", "classe", "percentual"]

    def save_metas(self, portfolio_id: str, metas: list[MetaAlocacao]) -> None:
        total = sum(m.percentual for m in metas)
        if total != Decimal("100"):
            raise ValueError(f"A soma das metas deve ser 100%, mas é {total}%")
        rows = [r for r in self.read_all() if r["portfolio_id"] != portfolio_id]
        rows.extend(self._to_row(m) for m in metas)
        self.write_all(rows)

    def get_metas(self, portfolio_id: str) -> list[MetaAlocacao]:
        return [
            self._from_row(r)
            for r in self.read_all()
            if r["portfolio_id"] == portfolio_id
        ]

    @staticmethod
    def _to_row(meta: MetaAlocacao) -> dict:
        return {
            "portfolio_id": meta.portfolio_id,
            "classe": meta.classe.value,
            "percentual": str(meta.percentual),
        }

    @staticmethod
    def _from_row(r: dict) -> MetaAlocacao:
        return MetaAlocacao(
            portfolio_id=r["portfolio_id"],
            classe=ClasseAtivo(r["classe"]),
            percentual=Decimal(r["percentual"]),
        )
