from decimal import Decimal
from pathlib import Path

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import DataTable, Footer, Header, Label
from textual.containers import VerticalScroll

_BAR_WIDTH = 30
_CORES_CLASSE = {
    "ACAO": "green",
    "FII": "blue",
    "ETF_RV": "yellow",
    "ETF_RF": "cyan",
    "BDR": "magenta",
    "TESOURO": "red",
    "RF_PRIVADA": "white",
}


def _barra_ascii(percentual: Decimal, largura: int = _BAR_WIDTH) -> str:
    filled = int(percentual * largura / 100)
    return "█" * filled + "░" * (largura - filled)


class HomeScreen(Screen):
    """Tela inicial — patrimônio total e distribuição."""

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with VerticalScroll():
            yield Label("Patrimônio Total: R$ —", id="patrimonio-total")
            yield Label("[bold]Por Portfólio:[/bold]", markup=True)
            yield DataTable(id="tabela-portfolios")
            yield Label("[bold]Alocação por Classe:[/bold]", markup=True)
            yield DataTable(id="tabela-classes")
            yield Label("", id="barras-classes", markup=True)
        yield Footer()

    def on_mount(self) -> None:
        self._setup_tables()
        self._load_data()

    def _setup_tables(self) -> None:
        portfolios_table = self.query_one("#tabela-portfolios", DataTable)
        portfolios_table.add_columns("Portfólio", "Valor (R$)")
        portfolios_table.cursor_type = "row"

        classes_table = self.query_one("#tabela-classes", DataTable)
        classes_table.add_columns("Classe", "Valor (R$)", "Peso %")
        classes_table.cursor_type = "row"

    def _load_data(self) -> None:
        try:
            data_dir: Path = self.app._data_dir  # type: ignore[attr-defined]
            self._populate(data_dir)
        except Exception:
            pass

    def _populate(self, data_dir: Path) -> None:
        from edinvest.storage.portfolios_repo import PortfoliosRepo
        from edinvest.storage.operacoes_repo import OperacoesRepo
        from edinvest.storage.ativos_repo import AtivosRepo
        from edinvest.storage.cotacoes_cache import CotacoesCacheRepo
        from edinvest.services.consolidacao import consolidar

        portfolios_repo = PortfoliosRepo(data_dir / "portfolios.csv")
        operacoes_repo = OperacoesRepo(data_dir / "operacoes.csv")
        ativos_repo = AtivosRepo(data_dir / "ativos.csv")
        cotacoes_repo = CotacoesCacheRepo(data_dir / "cotacoes_cache.csv")

        portfolios = portfolios_repo.get_all()
        todos_ops = operacoes_repo.get_all()
        ativos = {a.ticker: a for a in ativos_repo.get_all()}
        cotacoes = {c.ticker: c.preco for c in cotacoes_repo.get_all()}

        resultado = consolidar(portfolios, todos_ops, ativos, cotacoes)

        port_table = self.query_one("#tabela-portfolios", DataTable)
        classes_table = self.query_one("#tabela-classes", DataTable)

        port_nome = {p.id: p.nome for p in portfolios}
        for pid, valor in resultado.por_portfolio.items():
            port_table.add_row(port_nome.get(pid, pid), f"{valor:,.2f}")

        total = resultado.total
        barras_lines: list[str] = []
        for classe, valor in sorted(resultado.por_classe.items()):
            peso = (valor / total * 100) if total > Decimal("0") else Decimal("0")
            classes_table.add_row(classe, f"{valor:,.2f}", f"{peso:.1f}%")
            cor = _CORES_CLASSE.get(classe, "white")
            barra = _barra_ascii(peso)
            barras_lines.append(
                f"[{cor}]{classe:<10}[/{cor}] [{cor}]{barra}[/{cor}] {peso:5.1f}%"
            )

        if barras_lines:
            self.query_one("#barras-classes", Label).update("\n".join(barras_lines))

        self.query_one("#patrimonio-total", Label).update(
            f"Patrimônio Total: R$ {total:,.2f}"
        )
