from pathlib import Path

from textual.app import App
from textual.binding import Binding

from edinvest.config import settings
from edinvest.domain.portfolio import Portfolio

from .screens.home import HomeScreen
from .screens.portfolio import PortfolioScreen
from .screens.importar import ImportarScreen
from .screens.imposto import ImpostoScreen
from .screens.config import ConfigScreen


class EdinvestApp(App):
    """Edinvest — gestão de investimentos brasileiros."""

    TITLE = "Edinvest"

    BINDINGS = [
        Binding("1", "switch_screen('home')", "Home", show=True),
        Binding("2", "select_portfolio('0')", "Port.1", show=False),
        Binding("3", "select_portfolio('1')", "Port.2", show=False),
        Binding("4", "select_portfolio('2')", "Port.3", show=False),
        Binding("5", "select_portfolio('3')", "Port.4", show=False),
        Binding("6", "select_portfolio('4')", "Port.5", show=False),
        Binding("7", "select_portfolio('5')", "Port.6", show=False),
        Binding("8", "select_portfolio('6')", "Port.7", show=False),
        Binding("9", "select_portfolio('7')", "Port.8", show=False),
        Binding("i", "switch_screen('importar')", "Importar", show=True),
        Binding("r", "switch_screen('imposto')", "IR", show=True),
        Binding("s", "switch_screen('config')", "Config", show=True),
        Binding("u", "atualizar_cotacoes", "Atualizar", show=True),
        Binding("q", "quit", "Sair", show=True),
    ]

    SCREENS = {
        "home": HomeScreen,
        "importar": ImportarScreen,
        "imposto": ImpostoScreen,
        "config": ConfigScreen,
    }

    def __init__(self, data_dir: Path | None = None, **kwargs) -> None:
        super().__init__(**kwargs)
        self._data_dir: Path = data_dir or settings.data_dir
        self._portfolios: list[Portfolio] = []

    def on_mount(self) -> None:
        self._load_portfolios()
        self.push_screen("home")

    def _load_portfolios(self) -> None:
        try:
            from edinvest.storage.portfolios_repo import PortfoliosRepo
            repo = PortfoliosRepo(self._data_dir / "portfolios.csv")
            self._portfolios = repo.get_all()
        except Exception:
            self._portfolios = []

    def action_select_portfolio(self, idx: str) -> None:
        n = int(idx)
        if n < len(self._portfolios):
            self.switch_screen(PortfolioScreen(self._portfolios[n]))

    def action_atualizar_cotacoes(self) -> None:
        try:
            from edinvest.cotacoes.service import make_service
            service = make_service(self._data_dir)
            service.refresh_all()
            self.notify("Cotações atualizadas!", severity="information")
        except Exception as e:
            self.notify(f"Erro ao atualizar cotações: {e}", severity="error")
