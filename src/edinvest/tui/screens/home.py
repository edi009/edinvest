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
        from edinvest.services.preco_medio import calcular_posicao
        from edinvest.domain.operacao import TipoOperacao

        portfolios_repo = PortfoliosRepo(data_dir / "portfolios.csv")
        operacoes_repo = OperacoesRepo(data_dir / "operacoes.csv")
        ativos_repo = AtivosRepo(data_dir / "ativos.csv")
        cotacoes_repo = CotacoesCacheRepo(data_dir / "cotacoes_cache.csv")

        portfolios = portfolios_repo.get_all()
        cotacoes = {c.ticker: c for c in cotacoes_repo.get_all()}

        port_table = self.query_one("#tabela-portfolios", DataTable)
        classes_table = self.query_one("#tabela-classes", DataTable)

        total = Decimal("0")
        portfolio_values: list[tuple[str, Decimal]] = []
        class_values: dict[str, Decimal] = {}

        for portfolio in portfolios:
            ops = operacoes_repo.get_by_portfolio(portfolio.id)
            tickers = {
                op.ticker
                for op in ops
                if op.tipo in (
                    TipoOperacao.COMPRA, TipoOperacao.VENDA,
                    TipoOperacao.BONIFICACAO, TipoOperacao.DESDOBRAMENTO,
                    TipoOperacao.GRUPAMENTO,
                )
            }

            port_valor = Decimal("0")
            for ticker in tickers:
                ticker_ops = [op for op in ops if op.ticker == ticker]
                posicao = calcular_posicao(ticker_ops)
                if posicao.quantidade <= Decimal("0"):
                    continue
                quote = cotacoes.get(ticker)
                preco = quote.preco if quote else Decimal("0")
                valor = posicao.quantidade * preco
                port_valor += valor

                ativo = ativos_repo.get_by_ticker(ticker)
                classe = ativo.classe.value if ativo else "OUTRO"
                class_values[classe] = class_values.get(classe, Decimal("0")) + valor

            portfolio_values.append((portfolio.nome, port_valor))
            total += port_valor

        for nome, valor in portfolio_values:
            port_table.add_row(nome, f"{valor:,.2f}")

        barras_lines: list[str] = []
        for classe, valor in sorted(class_values.items()):
            peso = (valor / total * 100) if total > 0 else Decimal("0")
            classes_table.add_row(classe, f"{valor:,.2f}", f"{peso:.1f}%")
            cor = _CORES_CLASSE.get(classe, "white")
            barra = _barra_ascii(peso)
            barras_lines.append(
                f"[{cor}]{classe:<10}[/{cor}] [{cor}]{barra}[/{cor}] {peso:5.1f}%"
            )

        if barras_lines:
            self.query_one("#barras-classes", Label).update(
                "\n".join(barras_lines)
            )

        self.query_one("#patrimonio-total", Label).update(
            f"Patrimônio Total: R$ {total:,.2f}"
        )
