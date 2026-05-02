from datetime import datetime

from textual.reactive import reactive
from textual.widgets import Static


class StatusBar(Static):
    """Footer widget showing last quote update time."""

    ultima_atualizacao: reactive[str] = reactive("—")

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)

    def render(self) -> str:
        now = datetime.now().strftime("%H:%M:%S")
        return f"Cotações: {self.ultima_atualizacao}  |  {now}"

    def on_mount(self) -> None:
        self.set_interval(1, self.refresh)
