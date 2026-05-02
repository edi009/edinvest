from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Footer, Header, Label, Select, Input, Button, DataTable
from textual.containers import VerticalScroll, Horizontal


class ImportarScreen(Screen):
    """Tela de importação de notas de corretagem e extratos B3."""

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with VerticalScroll():
            yield Label("[bold]Importar Arquivo[/bold]", markup=True)
            with Horizontal():
                yield Label("Portfólio: ")
                yield Select([], id="sel-portfolio", prompt="Selecione o portfólio")
            with Horizontal():
                yield Label("Arquivo:   ")
                yield Input(placeholder="/caminho/para/arquivo.pdf", id="inp-arquivo")
            yield Button("Carregar prévia", id="btn-preview", variant="primary")
            yield DataTable(id="preview-table")
            yield Button("Confirmar importação", id="btn-confirmar", variant="success")
        yield Footer()

    def on_mount(self) -> None:
        preview = self.query_one("#preview-table", DataTable)
        preview.add_columns("Ticker", "Tipo", "Data", "Qtd", "Preço", "Taxas")
        self._load_portfolios()

    def _load_portfolios(self) -> None:
        try:
            from edinvest.storage.portfolios_repo import PortfoliosRepo
            data_dir = self.app._data_dir  # type: ignore[attr-defined]
            repo = PortfoliosRepo(data_dir / "portfolios.csv")
            portfolios = repo.get_all()
            sel = self.query_one("#sel-portfolio", Select)
            sel.set_options([(p.nome, p.id) for p in portfolios])
        except Exception:
            pass
