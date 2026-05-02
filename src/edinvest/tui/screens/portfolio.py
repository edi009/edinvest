from decimal import Decimal
from pathlib import Path

from textual.app import ComposeResult
from textual.binding import Binding
from textual.screen import Screen
from textual.widgets import DataTable, Footer, Header, Label
from textual.containers import VerticalScroll

from edinvest.domain.portfolio import Portfolio


class PortfolioScreen(Screen):
    """Tela de portfólio — posições, preço médio e alocação."""

    BINDINGS = [
        Binding("escape", "app.switch_screen('home')", "Voltar", show=True),
    ]

    def __init__(self, portfolio: Portfolio, **kwargs) -> None:
        super().__init__(**kwargs)
        self._portfolio = portfolio

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with VerticalScroll():
            yield Label(
                f"[bold]Portfólio: {self._portfolio.nome}[/bold]",
                markup=True,
                id="port-titulo",
            )
            yield DataTable(id="tabela-ativos")
            yield Label("[bold]Alocação Real vs Meta:[/bold]", markup=True)
            yield Label("", id="barra-alocacao")
        yield Footer()

    def on_mount(self) -> None:
        self._setup_table()
        self._load_data()

    def _setup_table(self) -> None:
        table = self.query_one("#tabela-ativos", DataTable)
        table.add_columns(
            "Ticker", "Classe", "Qtd", "PM (R$)",
            "Cotação (R$)", "Var %", "Valor (R$)", "Peso %", "Meta %", "Desvio",
        )
        table.cursor_type = "row"

    def _load_data(self) -> None:
        try:
            data_dir: Path = self.app._data_dir  # type: ignore[attr-defined]
            self._populate(data_dir)
        except Exception:
            pass

    def _populate(self, data_dir: Path) -> None:
        from edinvest.storage.operacoes_repo import OperacoesRepo
        from edinvest.storage.ativos_repo import AtivosRepo
        from edinvest.storage.cotacoes_cache import CotacoesCacheRepo
        from edinvest.storage.portfolios_repo import PortfolioMetasRepo
        from edinvest.services.preco_medio import calcular_posicao
        from edinvest.domain.operacao import TipoOperacao

        ops_repo = OperacoesRepo(data_dir / "operacoes.csv")
        ativos_repo = AtivosRepo(data_dir / "ativos.csv")
        cotacoes_repo = CotacoesCacheRepo(data_dir / "cotacoes_cache.csv")
        metas_repo = PortfolioMetasRepo(data_dir / "portfolio_metas.csv")

        ops = ops_repo.get_by_portfolio(self._portfolio.id)
        cotacoes = {c.ticker: c for c in cotacoes_repo.get_all()}
        metas = {m.classe: m.percentual for m in metas_repo.get_metas(self._portfolio.id)}

        tickers = {
            op.ticker
            for op in ops
            if op.tipo in (
                TipoOperacao.COMPRA, TipoOperacao.VENDA,
                TipoOperacao.BONIFICACAO, TipoOperacao.DESDOBRAMENTO,
                TipoOperacao.GRUPAMENTO,
            )
        }

        table = self.query_one("#tabela-ativos", DataTable)
        total = Decimal("0")
        rows = []

        for ticker in sorted(tickers):
            ticker_ops = [op for op in ops if op.ticker == ticker]
            posicao = calcular_posicao(ticker_ops)
            if posicao.quantidade <= Decimal("0"):
                continue
            ativo = ativos_repo.get_by_ticker(ticker)
            classe = ativo.classe.value if ativo else "—"
            quote = cotacoes.get(ticker)
            preco = quote.preco if quote else Decimal("0")
            valor = posicao.quantidade * preco
            total += valor
            var = (
                ((preco - posicao.preco_medio) / posicao.preco_medio * 100)
                if posicao.preco_medio > 0 else Decimal("0")
            )
            rows.append((ticker, classe, posicao.quantidade, preco, valor, var))

        for ticker, classe, qtd, preco, valor, var in rows:
            peso = (valor / total * 100) if total > 0 else Decimal("0")
            meta = metas.get(
                next(
                    (m for m in metas if m.value == classe), None  # type: ignore
                ),
                Decimal("0"),
            )
            desvio = peso - meta if meta else Decimal("0")
            pm = calcular_posicao(
                [op for op in ops if op.ticker == ticker]
            ).preco_medio
            sign = "+" if var >= 0 else ""
            table.add_row(
                ticker, classe, f"{qtd:.0f}", f"{pm:.2f}",
                f"{preco:.2f}", f"{sign}{var:.1f}%",
                f"{valor:,.2f}", f"{peso:.1f}%",
                f"{meta:.1f}%", f"{desvio:+.1f}%",
            )
