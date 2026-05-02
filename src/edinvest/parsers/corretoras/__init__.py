from pathlib import Path

from edinvest.parsers.base import CorretoraPDFParser
from edinvest.parsers.corretoras.itau import ItauParser

_PARSERS: list[CorretoraPDFParser] = [ItauParser()]


def detectar_parser(pdf_path: Path) -> CorretoraPDFParser | None:
    """Return the first registered parser that can process the given file."""
    for parser in _PARSERS:
        try:
            if parser.pode_processar(pdf_path):
                return parser
        except Exception:
            continue
    return None
