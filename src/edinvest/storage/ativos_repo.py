from ..domain.ativo import Ativo, ClasseAtivo
from .csv_repo import CsvRepo


class AtivosRepo(CsvRepo):
    fieldnames = ["ticker", "classe", "nome"]

    def save(self, ativo: Ativo) -> None:
        rows = self.read_all()
        row = {"ticker": ativo.ticker, "classe": ativo.classe.value, "nome": ativo.nome}
        for i, r in enumerate(rows):
            if r["ticker"] == ativo.ticker:
                rows[i] = row
                break
        else:
            rows.append(row)
        self.write_all(rows)

    def get_all(self) -> list[Ativo]:
        return [
            Ativo(ticker=r["ticker"], classe=ClasseAtivo(r["classe"]), nome=r["nome"])
            for r in self.read_all()
        ]

    def get_by_ticker(self, ticker: str) -> Ativo | None:
        for r in self.read_all():
            if r["ticker"] == ticker:
                return Ativo(
                    ticker=r["ticker"], classe=ClasseAtivo(r["classe"]), nome=r["nome"]
                )
        return None
