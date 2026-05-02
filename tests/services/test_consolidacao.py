"""Tests for consolidacao service."""
import uuid
from datetime import date
from decimal import Decimal

import pytest

from edinvest.domain.ativo import Ativo, ClasseAtivo
from edinvest.domain.operacao import Operacao, TipoOperacao
from edinvest.domain.portfolio import Portfolio
from edinvest.services.consolidacao import PatrimonioConsolidado, consolidar


def _portfolio(pid: str, nome: str) -> Portfolio:
    return Portfolio(id=pid, nome=nome)


def _op(pid, ticker, tipo, data, qtd, preco):
    return Operacao(
        id=str(uuid.uuid4()),
        portfolio_id=pid,
        ticker=ticker,
        tipo=tipo,
        data=date.fromisoformat(data),
        quantidade=Decimal(str(qtd)),
        preco_unitario=Decimal(str(preco)),
    )


def test_consolidar_retorna_total_patrimonio():
    portfolios = [_portfolio("p1", "Geral")]
    ops = [_op("p1", "VALE3", TipoOperacao.COMPRA, "2024-01-01", 100, 60)]
    ativos = {"VALE3": Ativo(ticker="VALE3", classe=ClasseAtivo.ACAO)}
    cotacoes = {"VALE3": Decimal("80")}

    resultado = consolidar(portfolios, ops, ativos, cotacoes)

    assert resultado.total == Decimal("8000")


def test_consolidar_por_portfolio():
    portfolios = [_portfolio("p1", "A"), _portfolio("p2", "B")]
    ops = [
        _op("p1", "VALE3", TipoOperacao.COMPRA, "2024-01-01", 100, 60),
        _op("p2", "HGRU11", TipoOperacao.COMPRA, "2024-01-01", 50, 100),
    ]
    ativos = {
        "VALE3": Ativo(ticker="VALE3", classe=ClasseAtivo.ACAO),
        "HGRU11": Ativo(ticker="HGRU11", classe=ClasseAtivo.FII),
    }
    cotacoes = {"VALE3": Decimal("80"), "HGRU11": Decimal("120")}

    resultado = consolidar(portfolios, ops, ativos, cotacoes)

    assert resultado.por_portfolio["p1"] == Decimal("8000")
    assert resultado.por_portfolio["p2"] == Decimal("6000")
    assert resultado.total == Decimal("14000")


def test_consolidar_por_classe():
    portfolios = [_portfolio("p1", "A")]
    ops = [
        _op("p1", "VALE3", TipoOperacao.COMPRA, "2024-01-01", 100, 60),
        _op("p1", "HGRU11", TipoOperacao.COMPRA, "2024-01-01", 50, 100),
    ]
    ativos = {
        "VALE3": Ativo(ticker="VALE3", classe=ClasseAtivo.ACAO),
        "HGRU11": Ativo(ticker="HGRU11", classe=ClasseAtivo.FII),
    }
    cotacoes = {"VALE3": Decimal("80"), "HGRU11": Decimal("120")}

    resultado = consolidar(portfolios, ops, ativos, cotacoes)

    assert resultado.por_classe["ACAO"] == Decimal("8000")
    assert resultado.por_classe["FII"] == Decimal("6000")


def test_consolidar_exclui_posicoes_zeradas():
    portfolios = [_portfolio("p1", "A")]
    ops = [
        _op("p1", "VALE3", TipoOperacao.COMPRA, "2024-01-01", 100, 60),
        _op("p1", "VALE3", TipoOperacao.VENDA, "2024-02-01", 100, 80),
    ]
    ativos = {"VALE3": Ativo(ticker="VALE3", classe=ClasseAtivo.ACAO)}
    cotacoes = {"VALE3": Decimal("80")}

    resultado = consolidar(portfolios, ops, ativos, cotacoes)

    assert resultado.total == Decimal("0")
    assert resultado.por_classe.get("ACAO", Decimal("0")) == Decimal("0")


def test_consolidar_ticker_sem_cotacao_usa_zero():
    portfolios = [_portfolio("p1", "A")]
    ops = [_op("p1", "VALE3", TipoOperacao.COMPRA, "2024-01-01", 100, 60)]
    ativos = {"VALE3": Ativo(ticker="VALE3", classe=ClasseAtivo.ACAO)}
    cotacoes = {}  # no quotes

    resultado = consolidar(portfolios, ops, ativos, cotacoes)

    assert resultado.total == Decimal("0")


def test_consolidar_tipo_retorno():
    resultado = consolidar([], [], {}, {})
    assert isinstance(resultado, PatrimonioConsolidado)
    assert isinstance(resultado.total, Decimal)
    assert isinstance(resultado.por_portfolio, dict)
    assert isinstance(resultado.por_classe, dict)
