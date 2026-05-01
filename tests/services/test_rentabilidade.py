from datetime import date
from decimal import Decimal

from edinvest.domain.operacao import Operacao, TipoOperacao
from edinvest.domain.provento import Provento, TipoProvento
from edinvest.services.rentabilidade import (
    calcular_retorno_ativo,
    calcular_retorno_portfolio,
    calcular_total_proventos,
    filtrar_por_periodo,
)


def _compra(id_, qty, preco, taxas="0", ticker="PETR4", data=date(2024, 1, 1)):
    return Operacao(
        id=id_,
        portfolio_id="p1",
        ticker=ticker,
        tipo=TipoOperacao.COMPRA,
        data=data,
        quantidade=Decimal(str(qty)),
        preco_unitario=Decimal(str(preco)),
        taxas=Decimal(str(taxas)),
    )


def _venda(id_, qty, preco, taxas="0", data=date(2024, 2, 1)):
    return Operacao(
        id=id_,
        portfolio_id="p1",
        ticker="PETR4",
        tipo=TipoOperacao.VENDA,
        data=data,
        quantidade=Decimal(str(qty)),
        preco_unitario=Decimal(str(preco)),
        taxas=Decimal(str(taxas)),
    )


def _provento(id_, tipo, valor, irrf="0", data=date(2024, 1, 10)):
    return Provento(
        id=id_,
        portfolio_id="p1",
        ticker="PETR4",
        tipo=tipo,
        data_pagamento=data,
        valor_total=Decimal(str(valor)),
        irrf=Decimal(str(irrf)),
    )


def test_retorno_sem_preco_atual():
    ops = [_compra("op1", 100, "10.00")]
    r = calcular_retorno_ativo(ops)
    assert r.custo_total == Decimal("1000")
    assert r.valor_atual is None
    assert r.lucro_prejuizo_nao_realizado is None
    assert r.variacao_percentual is None
    assert r.lucro_prejuizo_realizado == Decimal("0")


def test_retorno_com_preco_lucro():
    ops = [_compra("op1", 100, "10.00")]
    r = calcular_retorno_ativo(ops, preco_atual=Decimal("15.00"))
    assert r.valor_atual == Decimal("1500")
    assert r.lucro_prejuizo_nao_realizado == Decimal("500")
    assert r.variacao_percentual == Decimal("50")  # 500/1000 * 100


def test_retorno_com_preco_prejuizo():
    ops = [_compra("op1", 100, "10.00")]
    r = calcular_retorno_ativo(ops, preco_atual=Decimal("8.00"))
    assert r.lucro_prejuizo_nao_realizado == Decimal("-200")
    assert r.variacao_percentual == Decimal("-20")


def test_retorno_inclui_lucro_realizado():
    # Compra 100 at 10.00, venda 50 at 12.00: lucro=(12-10)*50=100
    ops = [_compra("op1", 100, "10.00"), _venda("op2", 50, "12.00")]
    r = calcular_retorno_ativo(ops)
    assert r.lucro_prejuizo_realizado == Decimal("100")


def test_retorno_posicao_atual():
    ops = [_compra("op1", 100, "10.00"), _venda("op2", 30, "12.00")]
    r = calcular_retorno_ativo(ops)
    assert r.quantidade == Decimal("70")
    assert r.preco_medio == Decimal("10.00")
    assert r.custo_total == Decimal("700")


def test_retorno_portfolio_agrupa_por_ticker():
    ops = [
        _compra("op1", 100, "10.00", ticker="PETR4"),
        _compra("op2", 50, "20.00", ticker="VALE3"),
    ]
    retornos = calcular_retorno_portfolio(ops)
    tickers = {r.ticker for r in retornos}
    assert tickers == {"PETR4", "VALE3"}
    assert len(retornos) == 2


def test_retorno_portfolio_com_precos():
    ops = [
        _compra("op1", 100, "10.00", ticker="PETR4"),
        _compra("op2", 50, "20.00", ticker="VALE3"),
    ]
    precos = {"PETR4": Decimal("12.00"), "VALE3": Decimal("18.00")}
    retornos = calcular_retorno_portfolio(ops, precos_atuais=precos)
    petr4 = next(r for r in retornos if r.ticker == "PETR4")
    vale3 = next(r for r in retornos if r.ticker == "VALE3")
    assert petr4.valor_atual == Decimal("1200")
    assert vale3.lucro_prejuizo_nao_realizado == Decimal("-100")


def test_filtrar_por_periodo_ambos_limites():
    ops = [
        _compra("op1", 100, "10.00", data=date(2024, 1, 1)),
        _compra("op2", 50, "12.00", data=date(2024, 3, 1)),
        _compra("op3", 30, "11.00", data=date(2024, 6, 1)),
    ]
    filtradas = filtrar_por_periodo(ops, inicio=date(2024, 2, 1), fim=date(2024, 4, 30))
    assert len(filtradas) == 1
    assert filtradas[0].id == "op2"


def test_filtrar_por_periodo_so_inicio():
    ops = [
        _compra("op1", 100, "10.00", data=date(2024, 1, 1)),
        _compra("op2", 50, "12.00", data=date(2024, 6, 1)),
    ]
    filtradas = filtrar_por_periodo(ops, inicio=date(2024, 3, 1))
    assert len(filtradas) == 1
    assert filtradas[0].id == "op2"


def test_total_proventos_dividendo_isento():
    proventos = [_provento("prov1", TipoProvento.DIVIDENDO, "100.00", "0")]
    total = calcular_total_proventos(proventos)
    assert total == Decimal("100.00")


def test_total_proventos_jcp_liquido():
    # JCP: 15% retido na fonte; net = valor - irrf
    proventos = [_provento("prov1", TipoProvento.JCP, "100.00", "15.00")]
    total = calcular_total_proventos(proventos)
    assert total == Decimal("85.00")


def test_total_proventos_filtrado_por_periodo():
    proventos = [
        _provento("prov1", TipoProvento.DIVIDENDO, "100.00", data=date(2024, 1, 10)),
        _provento("prov2", TipoProvento.DIVIDENDO, "200.00", data=date(2024, 4, 10)),
    ]
    total = calcular_total_proventos(proventos, inicio=date(2024, 3, 1))
    assert total == Decimal("200.00")


def test_total_proventos_vazio():
    assert calcular_total_proventos([]) == Decimal("0")
