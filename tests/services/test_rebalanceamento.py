"""Tests for rebalanceamento service."""
from decimal import Decimal

import pytest

from edinvest.domain.ativo import ClasseAtivo
from edinvest.services.rebalanceamento import (
    PosicaoClasse,
    SugestaoAtivo,
    SugestaoClasse,
    calcular_rebalanceamento,
)


def _pos(ticker: str, classe: ClasseAtivo, valor: Decimal | str) -> PosicaoClasse:
    return PosicaoClasse(ticker=ticker, classe=classe, valor=Decimal(str(valor)))


# ── calcular_rebalanceamento basic ─────────────────────────────────────────────

def test_retorna_sugestoes_por_classe():
    posicoes = [
        _pos("VALE3", ClasseAtivo.ACAO, "8000"),
        _pos("HGRU11", ClasseAtivo.FII, "2000"),
    ]
    metas = {ClasseAtivo.ACAO: Decimal("70"), ClasseAtivo.FII: Decimal("30")}
    resultado = calcular_rebalanceamento(posicoes, metas)

    assert len(resultado.sugestoes_classe) == 2


def test_peso_atual_calculado_corretamente():
    posicoes = [
        _pos("VALE3", ClasseAtivo.ACAO, "8000"),
        _pos("HGRU11", ClasseAtivo.FII, "2000"),
    ]
    metas = {ClasseAtivo.ACAO: Decimal("70"), ClasseAtivo.FII: Decimal("30")}
    resultado = calcular_rebalanceamento(posicoes, metas)

    acao = next(s for s in resultado.sugestoes_classe if s.classe == ClasseAtivo.ACAO)
    assert acao.peso_atual == Decimal("80")
    assert acao.meta == Decimal("70")


def test_desvio_calculado_corretamente():
    posicoes = [
        _pos("VALE3", ClasseAtivo.ACAO, "8000"),
        _pos("HGRU11", ClasseAtivo.FII, "2000"),
    ]
    metas = {ClasseAtivo.ACAO: Decimal("70"), ClasseAtivo.FII: Decimal("30")}
    resultado = calcular_rebalanceamento(posicoes, metas)

    acao = next(s for s in resultado.sugestoes_classe if s.classe == ClasseAtivo.ACAO)
    assert acao.desvio == Decimal("10")   # 80% - 70%

    fii = next(s for s in resultado.sugestoes_classe if s.classe == ClasseAtivo.FII)
    assert fii.desvio == Decimal("-10")  # 20% - 30%


def test_ajuste_positivo_significa_compra():
    posicoes = [
        _pos("VALE3", ClasseAtivo.ACAO, "8000"),
        _pos("HGRU11", ClasseAtivo.FII, "2000"),
    ]
    metas = {ClasseAtivo.ACAO: Decimal("50"), ClasseAtivo.FII: Decimal("50")}
    resultado = calcular_rebalanceamento(posicoes, metas)

    fii = next(s for s in resultado.sugestoes_classe if s.classe == ClasseAtivo.FII)
    assert fii.ajuste_recomendado > Decimal("0")


def test_ajuste_negativo_significa_venda():
    posicoes = [
        _pos("VALE3", ClasseAtivo.ACAO, "8000"),
        _pos("HGRU11", ClasseAtivo.FII, "2000"),
    ]
    metas = {ClasseAtivo.ACAO: Decimal("50"), ClasseAtivo.FII: Decimal("50")}
    resultado = calcular_rebalanceamento(posicoes, metas)

    acao = next(s for s in resultado.sugestoes_classe if s.classe == ClasseAtivo.ACAO)
    assert acao.ajuste_recomendado < Decimal("0")


def test_ajuste_com_aporte_adicional():
    # Patrimônio R$10k, meta 50/50, novo aporte R$2k
    # Novo total R$12k: ACAO deve ter R$6k (+R$2k), FII deve ter R$6k (+R$4k)
    posicoes = [
        _pos("VALE3", ClasseAtivo.ACAO, "8000"),
        _pos("HGRU11", ClasseAtivo.FII, "2000"),
    ]
    metas = {ClasseAtivo.ACAO: Decimal("50"), ClasseAtivo.FII: Decimal("50")}
    resultado = calcular_rebalanceamento(posicoes, metas, aporte=Decimal("2000"))

    fii = next(s for s in resultado.sugestoes_classe if s.classe == ClasseAtivo.FII)
    assert fii.ajuste_recomendado == Decimal("4000")

    acao = next(s for s in resultado.sugestoes_classe if s.classe == ClasseAtivo.ACAO)
    assert acao.ajuste_recomendado == Decimal("-2000")


# ── SugestaoAtivo (within-class prioritization) ────────────────────────────────

def test_retorna_sugestoes_por_ativo():
    posicoes = [
        _pos("VALE3", ClasseAtivo.ACAO, "6000"),
        _pos("PETR4", ClasseAtivo.ACAO, "2000"),
        _pos("HGRU11", ClasseAtivo.FII, "2000"),
    ]
    metas = {ClasseAtivo.ACAO: Decimal("50"), ClasseAtivo.FII: Decimal("50")}
    resultado = calcular_rebalanceamento(posicoes, metas, aporte=Decimal("2000"))

    assert len(resultado.sugestoes_ativo) > 0


def test_ativo_com_menor_peso_na_classe_priorizado():
    # PETR4 has 25% of ACAO allocation, VALE3 has 75% → PETR4 should be prioritized for buying
    posicoes = [
        _pos("VALE3", ClasseAtivo.ACAO, "6000"),
        _pos("PETR4", ClasseAtivo.ACAO, "2000"),
        _pos("HGRU11", ClasseAtivo.FII, "2000"),
    ]
    metas = {ClasseAtivo.ACAO: Decimal("70"), ClasseAtivo.FII: Decimal("30")}
    resultado = calcular_rebalanceamento(posicoes, metas, aporte=Decimal("5000"))

    acao_sugestoes = [s for s in resultado.sugestoes_ativo if s.classe == ClasseAtivo.ACAO]
    assert len(acao_sugestoes) == 2
    # PETR4 (25% intra-class weight) should get a bigger suggestion than VALE3 (75%)
    petr = next(s for s in acao_sugestoes if s.ticker == "PETR4")
    vale = next(s for s in acao_sugestoes if s.ticker == "VALE3")
    assert petr.ajuste_recomendado >= vale.ajuste_recomendado


# ── edge cases ─────────────────────────────────────────────────────────────────

def test_retorna_total_patrimonio():
    posicoes = [
        _pos("VALE3", ClasseAtivo.ACAO, "8000"),
        _pos("HGRU11", ClasseAtivo.FII, "2000"),
    ]
    metas = {ClasseAtivo.ACAO: Decimal("70"), ClasseAtivo.FII: Decimal("30")}
    resultado = calcular_rebalanceamento(posicoes, metas)

    assert resultado.total_patrimonio == Decimal("10000")


def test_classe_sem_posicao_ainda_aparece_se_tem_meta():
    posicoes = [
        _pos("VALE3", ClasseAtivo.ACAO, "10000"),
    ]
    metas = {ClasseAtivo.ACAO: Decimal("70"), ClasseAtivo.FII: Decimal("30")}
    resultado = calcular_rebalanceamento(posicoes, metas)

    classes = {s.classe for s in resultado.sugestoes_classe}
    assert ClasseAtivo.FII in classes


def test_posicoes_vazias_retornam_resultado_vazio():
    resultado = calcular_rebalanceamento([], {})
    assert resultado.total_patrimonio == Decimal("0")
    assert resultado.sugestoes_classe == []
