"""Tests for the B3 movimentação Excel parser."""
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

FIXTURE_DIR = Path(__file__).parent / "fixtures"
MOVI_JAN = FIXTURE_DIR / "movimentacao-b3-jan.xlsx"
MOVI_MAR = FIXTURE_DIR / "movimentacao-b3-mar.xlsx"


@pytest.fixture
def parser():
    from edinvest.parsers.b3.movimentacao import MovimentacaoB3Parser
    return MovimentacaoB3Parser()


@pytest.fixture
def resultado_jan(parser):
    return parser.parse(MOVI_JAN)


def test_parse_extrai_proventos(resultado_jan):
    assert len(resultado_jan.proventos) > 0


def test_parse_extrai_ticker_correto(resultado_jan):
    tickers = {p.ticker for p in resultado_jan.proventos}
    assert "CPSH11" in tickers
    assert "RZAT11" in tickers


def test_parse_rendimento_mapeia_para_dividendo(resultado_jan):
    from edinvest.domain.provento import TipoProvento
    cpsh = next(p for p in resultado_jan.proventos if p.ticker == "CPSH11")
    assert cpsh.tipo == TipoProvento.DIVIDENDO


def test_parse_rendimento_data(resultado_jan):
    cpsh = next(p for p in resultado_jan.proventos if p.ticker == "CPSH11")
    assert cpsh.data == date(2026, 1, 26)


def test_parse_rendimento_quantidade(resultado_jan):
    cpsh = next(p for p in resultado_jan.proventos if p.ticker == "CPSH11")
    assert cpsh.quantidade == Decimal("2010")


def test_parse_rendimento_preco_unitario(resultado_jan):
    cpsh = next(p for p in resultado_jan.proventos if p.ticker == "CPSH11")
    assert cpsh.preco_unitario == Decimal("0.11")


def test_parse_rendimento_valor(resultado_jan):
    cpsh = next(p for p in resultado_jan.proventos if p.ticker == "CPSH11")
    assert cpsh.valor == Decimal("221.10")


def test_parse_jcp_mapeia_para_jcp():
    from edinvest.parsers.b3.movimentacao import MovimentacaoB3Parser
    from edinvest.domain.provento import TipoProvento
    parser = MovimentacaoB3Parser()
    resultado = parser.parse(MOVI_MAR)
    # March file has ITUB4 JCP
    jcp = next((p for p in resultado.proventos if p.ticker == "ITUB4"), None)
    assert jcp is not None
    assert jcp.tipo == TipoProvento.JCP


def test_parse_sem_operacoes_compra_venda(resultado_jan):
    # January file has only rendimentos
    assert len(resultado_jan.operacoes) == 0


def test_parse_todos_proventos_jan(resultado_jan):
    # 11 rows in the January file
    assert len(resultado_jan.proventos) == 11


def test_parse_rzat11_rendimento(resultado_jan):
    rzat = next(p for p in resultado_jan.proventos if p.ticker == "RZAT11")
    assert rzat.data == date(2026, 1, 22)
    assert rzat.preco_unitario == Decimal("0.95")
    assert rzat.valor == Decimal("233.70")
