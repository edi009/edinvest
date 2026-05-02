from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Footer, Header, Label, Select, DataTable, Button
from textual.containers import VerticalScroll, Horizontal

_MESES = [
    ("Janeiro", "1"), ("Fevereiro", "2"), ("Março", "3"),
    ("Abril", "4"), ("Maio", "5"), ("Junho", "6"),
    ("Julho", "7"), ("Agosto", "8"), ("Setembro", "9"),
    ("Outubro", "10"), ("Novembro", "11"), ("Dezembro", "12"),
]

_ANOS = [(str(a), str(a)) for a in range(2020, 2031)]


class ImpostoScreen(Screen):
    """Tela de apuração de Imposto de Renda mensal."""

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with VerticalScroll():
            yield Label("[bold]Apuração de IR[/bold]", markup=True)
            with Horizontal():
                yield Label("Mês: ")
                yield Select(_MESES, id="sel-mes", prompt="Mês")
                yield Label("  Ano: ")
                yield Select(_ANOS, id="sel-ano", prompt="Ano")
                yield Label("  Portfólio: ")
                yield Select([], id="sel-portfolio", prompt="Todos")
            yield Button("Calcular", id="btn-calcular", variant="primary")
            yield Label("", id="resumo-ir")
            yield DataTable(id="tabela-vendas")
            yield Button("Exportar CSV", id="btn-exportar", variant="success")
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one("#tabela-vendas", DataTable)
        table.add_columns(
            "Ticker", "Classe", "Data", "Qtd", "PM (R$)",
            "Preço Venda (R$)", "Lucro (R$)", "Alíquota", "IR (R$)",
        )
        self._load_portfolios()

    def _load_portfolios(self) -> None:
        try:
            from edinvest.storage.portfolios_repo import PortfoliosRepo
            data_dir = self.app._data_dir  # type: ignore[attr-defined]
            repo = PortfoliosRepo(data_dir / "portfolios.csv")
            portfolios = repo.get_all()
            sel = self.query_one("#sel-portfolio", Select)
            sel.set_options([("Todos", "")] + [(p.nome, p.id) for p in portfolios])
        except Exception:
            pass
