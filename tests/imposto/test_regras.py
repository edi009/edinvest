from decimal import Decimal

import pytest

from edinvest.domain.ativo import ClasseAtivo
from edinvest.imposto.regras import (
    ALIQUOTA_BDR,
    ALIQUOTA_ETF_RV,
    ALIQUOTA_FII,
    ALIQUOTA_SWING,
    LIMITE_ISENCAO_ACAO,
    aliquota_categoria,
    categoria_tributaria,
)


def test_categoria_acao_is_swing():
    assert categoria_tributaria(ClasseAtivo.ACAO) == "swing"


def test_categoria_fii_is_fii():
    assert categoria_tributaria(ClasseAtivo.FII) == "fii"


def test_categoria_etv_rv_is_etv_rv():
    assert categoria_tributaria(ClasseAtivo.ETF_RV) == "etv_rv"


def test_categoria_bdr_is_bdr():
    assert categoria_tributaria(ClasseAtivo.BDR) == "bdr"


def test_categoria_etf_rf_is_none():
    assert categoria_tributaria(ClasseAtivo.ETF_RF) is None


def test_categoria_tesouro_is_none():
    assert categoria_tributaria(ClasseAtivo.TESOURO) is None


def test_categoria_rf_privada_is_none():
    assert categoria_tributaria(ClasseAtivo.RF_PRIVADA) is None


def test_aliquota_swing_is_15_percent():
    assert aliquota_categoria("swing") == Decimal("0.15")


def test_aliquota_fii_is_20_percent():
    assert aliquota_categoria("fii") == Decimal("0.20")


def test_aliquota_etv_rv_is_15_percent():
    assert aliquota_categoria("etv_rv") == Decimal("0.15")


def test_aliquota_bdr_is_15_percent():
    assert aliquota_categoria("bdr") == Decimal("0.15")


def test_limite_isencao_acao_is_20k():
    assert LIMITE_ISENCAO_ACAO == Decimal("20000")


def test_constants_are_decimal():
    for val in (ALIQUOTA_SWING, ALIQUOTA_FII, ALIQUOTA_ETF_RV, ALIQUOTA_BDR, LIMITE_ISENCAO_ACAO):
        assert isinstance(val, Decimal)
