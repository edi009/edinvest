import pytest
from edinvest.domain.ativo import Ativo, ClasseAtivo


def test_classe_ativo_all_values():
    expected = {"ACAO", "FII", "ETF_RV", "ETF_RF", "TESOURO", "RF_PRIVADA", "BDR"}
    assert {c.value for c in ClasseAtivo} == expected


def test_ativo_creation():
    ativo = Ativo(ticker="PETR4", classe=ClasseAtivo.ACAO, nome="Petrobras")
    assert ativo.ticker == "PETR4"
    assert ativo.classe == ClasseAtivo.ACAO
    assert ativo.nome == "Petrobras"


def test_ativo_default_nome():
    ativo = Ativo(ticker="HGLG11", classe=ClasseAtivo.FII)
    assert ativo.nome == ""


def test_ativo_is_frozen():
    ativo = Ativo(ticker="PETR4", classe=ClasseAtivo.ACAO)
    with pytest.raises(AttributeError):
        ativo.ticker = "VALE3"  # type: ignore


def test_classe_ativo_from_value():
    assert ClasseAtivo("FII") == ClasseAtivo.FII
    assert ClasseAtivo("ETF_RV") == ClasseAtivo.ETF_RV
