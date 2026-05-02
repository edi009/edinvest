"""Tests for the Itaú PDF parser using real fixture PDFs."""
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

FIXTURE_DIR = Path(__file__).parent / "fixtures"
NOTA_JAN_08 = FIXTURE_DIR / "nota-itau-2026-01-08.pdf"
NOTA_JAN_16 = FIXTURE_DIR / "nota-itau-2026-01-16.pdf"


@pytest.fixture
def parser():
    from edinvest.parsers.corretoras.itau import ItauParser
    return ItauParser()


@pytest.fixture
def nota_jan08(parser):
    return parser.extrair(NOTA_JAN_08)


def test_pode_processar_reconhece_itau(parser):
    assert parser.pode_processar(NOTA_JAN_08) is True


def test_pode_processar_rejeita_xlsx(parser):
    xlsx = FIXTURE_DIR / "movimentacao-b3-jan.xlsx"
    assert parser.pode_processar(xlsx) is False


def test_extrair_data_pregao(nota_jan08):
    assert nota_jan08.data == date(2026, 1, 8)


def test_extrair_nota_id(nota_jan08):
    assert nota_jan08.nota_id == "580891"


def test_extrair_operacoes_count(nota_jan08):
    assert len(nota_jan08.operacoes) == 6


def test_extrair_primeira_operacao_tipo(nota_jan08):
    from edinvest.domain.operacao import TipoOperacao
    assert nota_jan08.operacoes[0].tipo == TipoOperacao.COMPRA


def test_extrair_primeira_operacao_especificacao(nota_jan08):
    assert nota_jan08.operacoes[0].especificacao == "FII ARCTIUM CI"


def test_extrair_primeira_operacao_quantidade(nota_jan08):
    assert nota_jan08.operacoes[0].quantidade == Decimal("26")


def test_extrair_primeira_operacao_preco(nota_jan08):
    assert nota_jan08.operacoes[0].preco_unitario == Decimal("89.44")


def test_extrair_primeira_operacao_valor(nota_jan08):
    assert nota_jan08.operacoes[0].valor == Decimal("2325.44")


def test_extrair_todas_operacoes_sao_compra(nota_jan08):
    from edinvest.domain.operacao import TipoOperacao
    for op in nota_jan08.operacoes:
        assert op.tipo == TipoOperacao.COMPRA


def test_extrair_taxa_liquidacao(nota_jan08):
    assert nota_jan08.taxa_liquidacao == Decimal("3.17")


def test_extrair_emolumentos(nota_jan08):
    assert nota_jan08.emolumentos == Decimal("0.70")


def test_extrair_taxa_custodia(nota_jan08):
    assert nota_jan08.taxa_custodia == Decimal("0.36")


def test_extrair_valor_liquido(nota_jan08):
    assert nota_jan08.valor_liquido == Decimal("14168.87")


def test_extrair_nota_jan16():
    """Second nota has stocks (not FIIs)."""
    from edinvest.parsers.corretoras.itau import ItauParser
    parser = ItauParser()
    nota = parser.extrair(NOTA_JAN_16)
    assert nota.data == date(2026, 1, 16)
    assert len(nota.operacoes) == 2
    specs = {op.especificacao for op in nota.operacoes}
    assert "FLEURY ON NM" in specs
    assert "VALE ON NM" in specs


def test_nota_total_taxas(nota_jan08):
    expected = Decimal("3.17") + Decimal("0.70") + Decimal("0.36")
    assert nota_jan08.total_taxas == expected
