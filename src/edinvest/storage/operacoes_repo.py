from datetime import date
from decimal import Decimal

from ..domain.operacao import Operacao, TipoOperacao
from .csv_repo import CsvRepo


class OperacoesRepo(CsvRepo):
    fieldnames = [
        "id",
        "portfolio_id",
        "ticker",
        "tipo",
        "data",
        "quantidade",
        "preco_unitario",
        "taxas",
        "nota_id",
    ]

    def save(self, operacao: Operacao) -> None:
        rows = self.read_all()
        rows.append(self._to_row(operacao))
        self.write_all(rows)

    def get_all(self) -> list[Operacao]:
        return [self._from_row(r) for r in self.read_all()]

    def get_by_portfolio(self, portfolio_id: str) -> list[Operacao]:
        return [self._from_row(r) for r in self.read_all() if r["portfolio_id"] == portfolio_id]

    def get_by_ticker(self, ticker: str, portfolio_id: str) -> list[Operacao]:
        return [
            self._from_row(r)
            for r in self.read_all()
            if r["ticker"] == ticker and r["portfolio_id"] == portfolio_id
        ]

    @staticmethod
    def _to_row(op: Operacao) -> dict:
        return {
            "id": op.id,
            "portfolio_id": op.portfolio_id,
            "ticker": op.ticker,
            "tipo": op.tipo.value,
            "data": op.data.isoformat(),
            "quantidade": str(op.quantidade),
            "preco_unitario": str(op.preco_unitario),
            "taxas": str(op.taxas),
            "nota_id": op.nota_id,
        }

    @staticmethod
    def _from_row(r: dict) -> Operacao:
        return Operacao(
            id=r["id"],
            portfolio_id=r["portfolio_id"],
            ticker=r["ticker"],
            tipo=TipoOperacao(r["tipo"]),
            data=date.fromisoformat(r["data"]),
            quantidade=Decimal(r["quantidade"]),
            preco_unitario=Decimal(r["preco_unitario"]),
            taxas=Decimal(r["taxas"]),
            nota_id=r["nota_id"],
        )
