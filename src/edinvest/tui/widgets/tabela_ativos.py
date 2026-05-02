from textual.app import ComposeResult
from textual.widget import Widget
from textual.widgets import DataTable


COLUNAS = [
    "Ticker",
    "Classe",
    "Qtd",
    "PM (R$)",
    "Cotação (R$)",
    "Var %",
    "Valor (R$)",
    "Peso %",
    "Meta %",
    "Desvio",
]


class TabelaAtivos(Widget):
    """DataTable widget for displaying portfolio assets."""

    DEFAULT_CSS = """
    TabelaAtivos {
        height: 1fr;
    }
    """

    def compose(self) -> ComposeResult:
        yield DataTable(id="ativos-table")

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns(*COLUNAS)
        table.cursor_type = "row"

    def populate(self, rows: list[tuple]) -> None:
        table = self.query_one(DataTable)
        table.clear()
        for row in rows:
            table.add_row(*row)
