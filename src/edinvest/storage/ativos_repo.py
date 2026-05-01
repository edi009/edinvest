from ..domain.ativo import Ativo, ClasseAtivo
from .csv_repo import CsvRepo


class AtivosRepo(CsvRepo):
    fieldnames = ["ticker", "classe", "nome"]

    def save(self, ativo: Ativo) -> None:
        self._upsert(self._to_row(ativo), "ticker")

    def get_all(self) -> list[Ativo]:
        return [self._from_row(r) for r in self.read_all()]

    def get_by_ticker(self, ticker: str) -> Ativo | None:
        for r in self.read_all():
            if r["ticker"] == ticker:
                return self._from_row(r)
        return None

    @staticmethod
    def _to_row(a: Ativo) -> dict:
        return {"ticker": a.ticker, "classe": a.classe.value, "nome": a.nome}

    @staticmethod
    def _from_row(r: dict) -> Ativo:
        return Ativo(ticker=r["ticker"], classe=ClasseAtivo(r["classe"]), nome=r["nome"])
