"""Tests for monthly IR apuration.

PM values are synthetic (not from PDFs) to produce predictable tax scenarios.
All monetary values use Decimal to match production code.
"""
import uuid
from datetime import date
from decimal import Decimal

import pytest

from edinvest.domain.ativo import Ativo, ClasseAtivo
from edinvest.domain.operacao import Operacao, TipoOperacao
from edinvest.imposto.apuracao import ItemApuracao, ResultadoApuracao, calcular_apuracao


def _op(ticker, tipo, data, quantidade, preco, taxas=Decimal("0"), portfolio_id="p1"):
    return Operacao(
        id=str(uuid.uuid4()),
        portfolio_id=portfolio_id,
        ticker=ticker,
        tipo=tipo,
        data=data,
        quantidade=Decimal(str(quantidade)),
        preco_unitario=Decimal(str(preco)),
        taxas=Decimal(str(taxas)),
    )


def _ativos(*specs):
    """specs: (ticker, ClasseAtivo)"""
    return {ticker: Ativo(ticker=ticker, classe=classe) for ticker, classe in specs}


# ── Scenario 1: ACAO exempt (total sales ≤ R$20k) ─────────────────────────────

def test_acao_abaixo_20k_isento():
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 2, 1), 100, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 3, 11), 100, 80),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(3, 2024, "p1", ops, ativos, {})

    assert len(resultado.itens) == 1
    item = resultado.itens[0]
    assert item.isento is True
    assert item.ir_devido == Decimal("0")
    assert resultado.total_ir_devido == Decimal("0")


def test_acao_abaixo_20k_nao_gera_novo_prejuizo():
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 2, 1), 100, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 3, 11), 100, 80),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(3, 2024, "p1", ops, ativos, {})

    assert resultado.novos_prejuizos.get("swing", Decimal("0")) == Decimal("0")


# ── Scenario 2: ACAO taxable (total sales > R$20k) ────────────────────────────

def test_acao_acima_20k_cobra_15_percent():
    # 300 × R$80 = R$24k sales; PM = R$60 → profit = R$6,000; IR = 15% × 6000 = R$900
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 300, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 300, 80),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    assert len(resultado.itens) == 1
    item = resultado.itens[0]
    assert item.isento is False
    assert item.ir_devido == Decimal("900")
    assert resultado.total_ir_devido == Decimal("900")


def test_acao_acima_20k_lucro_bruto_correto():
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 300, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 300, 80),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    assert resultado.itens[0].lucro_bruto == Decimal("6000")


# ── Scenario 3: FII always taxable at 20% ─────────────────────────────────────

def test_fii_sempre_cobra_20_percent():
    # 100 × R$120 = R$12k (below 20k threshold, but FII has no exemption)
    ops = [
        _op("HGRU11", TipoOperacao.COMPRA, date(2024, 2, 1), 100, 100),
        _op("HGRU11", TipoOperacao.VENDA, date(2024, 3, 11), 100, 120),
    ]
    ativos = _ativos(("HGRU11", ClasseAtivo.FII))
    resultado = calcular_apuracao(3, 2024, "p1", ops, ativos, {})

    item = resultado.itens[0]
    assert item.isento is False
    assert item.ir_devido == Decimal("400")  # 20% × 2000


# ── Scenario 4: ETF_RV at 15% (no exemption) ──────────────────────────────────

def test_etf_rv_cobra_15_percent_sem_isencao():
    # R$12k in sales (below ACAO limit), but ETF has no exemption
    ops = [
        _op("BOVA11", TipoOperacao.COMPRA, date(2024, 2, 1), 100, 100),
        _op("BOVA11", TipoOperacao.VENDA, date(2024, 3, 11), 100, 120),
    ]
    ativos = _ativos(("BOVA11", ClasseAtivo.ETF_RV))
    resultado = calcular_apuracao(3, 2024, "p1", ops, ativos, {})

    item = resultado.itens[0]
    assert item.isento is False
    assert item.ir_devido == Decimal("300")  # 15% × 2000


# ── Scenario 5: BDR at 15% ────────────────────────────────────────────────────

def test_bdr_cobra_15_percent():
    ops = [
        _op("MSFT34", TipoOperacao.COMPRA, date(2024, 3, 1), 10, 100),
        _op("MSFT34", TipoOperacao.VENDA, date(2024, 4, 30), 10, 120),
    ]
    ativos = _ativos(("MSFT34", ClasseAtivo.BDR))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    item = resultado.itens[0]
    assert item.ir_devido == Decimal("30")  # 15% × 200


# ── Scenario 6: Loss carry-forward reduces taxable profit ─────────────────────

def test_prejuizo_anterior_reduz_ir():
    # Profit R$6,000 in swing; prior loss R$3,000 → net R$3,000 → IR = R$450
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 300, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 300, 80),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    prejuizos = {"swing": Decimal("3000")}
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, prejuizos)

    item = resultado.itens[0]
    assert item.prejuizo_usado == Decimal("3000")
    assert item.ir_devido == Decimal("450")  # 15% × (6000 - 3000)


def test_prejuizo_anterior_zerado_apos_uso():
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 300, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 300, 80),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    prejuizos = {"swing": Decimal("3000")}
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, prejuizos)

    assert resultado.novos_prejuizos.get("swing", Decimal("0")) == Decimal("0")


# ── Scenario 7: Loss generates new accumulated loss ───────────────────────────

def test_prejuizo_acumulado_quando_venda_no_vermelho():
    # Sell below PM → loss R$1,000; IR = 0; new accumulated loss = R$1,000
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 100, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 100, 50),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    assert resultado.total_ir_devido == Decimal("0")
    assert resultado.novos_prejuizos["swing"] == Decimal("1000")


def test_prejuizo_acumulado_adiciona_ao_existente():
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 100, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 100, 50),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    prejuizos = {"swing": Decimal("500")}
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, prejuizos)

    assert resultado.novos_prejuizos["swing"] == Decimal("1500")


# ── Scenario 8: Taxas reduzem lucro bruto ─────────────────────────────────────

def test_taxas_reduzem_lucro():
    # profit = (80-60)*100 - taxas_50 = 2000-50 = 1950; sales = 8000 → exempt
    # Actually with taxas, let's do acima 20k:
    # profit = (80-60)*300 - 50 = 5950; IR = 15% × 5950 = 892.50
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 300, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 300, 80, taxas=Decimal("50")),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    assert resultado.itens[0].lucro_bruto == Decimal("5950")
    assert resultado.itens[0].ir_devido == Decimal("892.50")


# ── Scenario 9: Vendas de meses diferentes não são misturadas ─────────────────

def test_vendas_de_outro_mes_ignoradas():
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 2, 1), 100, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 3, 10), 100, 80),   # março
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 4, 1), 200, 70),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 200, 90),   # abril
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    # Only April sale (200 × R$90 = R$18k → exempt); March sale not included
    assert len(resultado.itens) == 1
    assert resultado.itens[0].isento is True


# ── Scenario 10: Mixed portfolio (FII + ACAO in same month) ──────────────────

def test_fii_e_acao_calculados_independentemente():
    ops = [
        _op("HGRU11", TipoOperacao.COMPRA, date(2024, 2, 1), 100, 100),
        _op("HGRU11", TipoOperacao.VENDA, date(2024, 4, 5), 100, 120),
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 2, 1), 100, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 100, 80),
    ]
    ativos = _ativos(("HGRU11", ClasseAtivo.FII), ("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    tickers = {i.ticker for i in resultado.itens}
    assert "HGRU11" in tickers
    assert "VALE3" in tickers

    fii_item = next(i for i in resultado.itens if i.ticker == "HGRU11")
    acao_item = next(i for i in resultado.itens if i.ticker == "VALE3")

    assert fii_item.ir_devido == Decimal("400")     # FII always taxable
    assert acao_item.isento is True                  # ACAO sales 100×80 = R$8k < R$20k


def test_total_ir_somado_corretamente():
    ops = [
        _op("HGRU11", TipoOperacao.COMPRA, date(2024, 2, 1), 100, 100),
        _op("HGRU11", TipoOperacao.VENDA, date(2024, 4, 5), 100, 120),
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 2, 1), 300, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 300, 80),
    ]
    ativos = _ativos(("HGRU11", ClasseAtivo.FII), ("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    # FII: 20% × 2000 = 400; ACAO: 15% × 6000 = 900 (24k > 20k)
    assert resultado.total_ir_devido == Decimal("1300")


# ── Scenario 11: No sales in month returns empty result ───────────────────────

def test_sem_vendas_no_mes_retorna_vazio():
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 100, 60),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    assert resultado.itens == []
    assert resultado.total_ir_devido == Decimal("0")


# ── Scenario 12: ACAO exemption threshold is aggregate (multiple tickers) ─────

def test_isencao_acao_baseada_no_total_de_todas_acoes():
    # Two ACAO tickers, individually below 20k, but combined above
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 150, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 150, 80),   # 150×80 = 12k
        _op("PETR4", TipoOperacao.COMPRA, date(2024, 3, 1), 150, 60),
        _op("PETR4", TipoOperacao.VENDA, date(2024, 4, 30), 150, 80),   # 150×80 = 12k
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO), ("PETR4", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    # Total ACAO sales = 24k > 20k → both are taxable
    for item in resultado.itens:
        assert item.isento is False


# ── Scenario 13: ResultadoApuracao fields ─────────────────────────────────────

def test_resultado_apuracao_campos():
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 300, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 300, 80),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    assert resultado.mes == 4
    assert resultado.ano == 2024
    assert resultado.portfolio_id == "p1"
    assert isinstance(resultado.total_ir_devido, Decimal)


# ── Scenario 14: ItemApuracao fields ──────────────────────────────────────────

def test_item_apuracao_campos():
    ops = [
        _op("VALE3", TipoOperacao.COMPRA, date(2024, 3, 1), 300, 60),
        _op("VALE3", TipoOperacao.VENDA, date(2024, 4, 30), 300, 80),
    ]
    ativos = _ativos(("VALE3", ClasseAtivo.ACAO))
    resultado = calcular_apuracao(4, 2024, "p1", ops, ativos, {})

    item = resultado.itens[0]
    assert item.ticker == "VALE3"
    assert item.classe == ClasseAtivo.ACAO
    assert item.data == date(2024, 4, 30)
    assert item.quantidade == Decimal("300")
    assert item.preco_medio == Decimal("60")
    assert item.preco_venda == Decimal("80")
    assert isinstance(item.aliquota, Decimal)
