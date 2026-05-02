from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True)
class PosicaoB3:
    """Asset position snapshot from B3."""
    ticker: str
    quantidade: Decimal
    preco_medio: Decimal
    data_referencia: date


@dataclass
class ResultadoPosicao:
    """Parsed result from a B3 posição Excel file."""
    posicoes: list[PosicaoB3] = field(default_factory=list)


class PosicaoB3Parser:
    """Parser for B3 position snapshot Excel files (stub)."""

    def parse(self, xlsx_path: Path) -> ResultadoPosicao:
        return ResultadoPosicao()
