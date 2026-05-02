from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Footer, Header, Label, DataTable, Button, Input
from textual.containers import VerticalScroll, Horizontal


class ConfigScreen(Screen):
    """Tela de configurações — portfólios e opções gerais."""

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with VerticalScroll():
            yield Label("[bold]Configurações[/bold]", markup=True)

            yield Label("[bold]Portfólios:[/bold]", markup=True)
            yield DataTable(id="tabela-portfolios")
            with Horizontal():
                yield Input(placeholder="Nome do portfólio", id="inp-nome")
                yield Input(placeholder="Descrição", id="inp-descricao")
                yield Button("Adicionar", id="btn-add", variant="primary")

            yield Label("[bold]Pasta de dados:[/bold]", markup=True)
            yield Label("", id="lbl-data-dir")

            yield Label("[bold]Parsers disponíveis:[/bold]", markup=True)
            yield DataTable(id="tabela-parsers")
        yield Footer()

    def on_mount(self) -> None:
        self._setup_tables()
        self._load_data()

    def _setup_tables(self) -> None:
        port_table = self.query_one("#tabela-portfolios", DataTable)
        port_table.add_columns("ID", "Nome", "Descrição")

        parsers_table = self.query_one("#tabela-parsers", DataTable)
        parsers_table.add_columns("Parser", "Corretora")

    def _load_data(self) -> None:
        try:
            data_dir = self.app._data_dir  # type: ignore[attr-defined]
            self.query_one("#lbl-data-dir", Label).update(str(data_dir))
            self._load_portfolios(data_dir)
            self._load_parsers()
        except Exception:
            pass

    def _load_portfolios(self, data_dir) -> None:
        from edinvest.storage.portfolios_repo import PortfoliosRepo
        repo = PortfoliosRepo(data_dir / "portfolios.csv")
        table = self.query_one("#tabela-portfolios", DataTable)
        for p in repo.get_all():
            table.add_row(p.id, p.nome, p.descricao)

    def _load_parsers(self) -> None:
        table = self.query_one("#tabela-parsers", DataTable)
        table.add_row("ItauParser", "Itaú")
