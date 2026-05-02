"""Tests for the parser registry."""
from pathlib import Path
import pytest

FIXTURE_DIR = Path(__file__).parent / "fixtures"


def test_detectar_parser_para_nota_itau():
    from edinvest.parsers.corretoras import detectar_parser
    from edinvest.parsers.corretoras.itau import ItauParser
    parser = detectar_parser(FIXTURE_DIR / "nota-itau-2026-01-08.pdf")
    assert isinstance(parser, ItauParser)


def test_detectar_parser_retorna_none_para_xlsx():
    from edinvest.parsers.corretoras import detectar_parser
    result = detectar_parser(FIXTURE_DIR / "movimentacao-b3-jan.xlsx")
    assert result is None


def test_detectar_parser_retorna_none_para_arquivo_inexistente():
    from edinvest.parsers.corretoras import detectar_parser
    result = detectar_parser(Path("/nao/existe.pdf"))
    assert result is None
