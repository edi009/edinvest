from decimal import Decimal

from textual.app import ComposeResult
from textual.widget import Widget
from textual.widgets import Label


class BarraAlocacao(Widget):
    """Visual widget showing real vs target allocation per asset class."""

    DEFAULT_CSS = """
    BarraAlocacao {
        height: auto;
        padding: 0 1;
    }
    BarraAlocacao Label {
        width: 100%;
    }
    """

    def __init__(
        self,
        alocacoes: list[tuple[str, Decimal, Decimal]],
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self._alocacoes = alocacoes

    def compose(self) -> ComposeResult:
        for classe, real, meta in self._alocacoes:
            real_f = float(real)
            meta_f = float(meta)
            bar_real = "█" * int(real_f / 2)
            diff = real_f - meta_f
            sign = "+" if diff >= 0 else ""
            label = (
                f"{classe:<10} {bar_real:<25} {real_f:5.1f}% "
                f"(meta {meta_f:.1f}%, {sign}{diff:.1f}%)"
            )
            yield Label(label)
