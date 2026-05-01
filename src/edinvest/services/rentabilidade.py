from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from ..domain.operacao import Operacao
from ..domain.provento import Provento
from .preco_medio import calcular_posicao, calcular_resultados_vendas


@dataclass(frozen=True)
class RetornoAtivo:
    ticker: str
    quantidade: Decimal
    preco_medio: Decimal
    custo_total: Decimal
    valor_atual: Decimal | None
    lucro_prejuizo_realizado: Decimal
    lucro_prejuizo_nao_realizado: Decimal | None
    variacao_percentual: Decimal | None


def calcular_retorno_ativo(
    operacoes: list[Operacao],
    preco_atual: Decimal | None = None,
) -> RetornoAtivo:
    ticker = operacoes[0].ticker if operacoes else ""
    posicao = calcular_posicao(operacoes)
    resultados = calcular_resultados_vendas(operacoes)
    lucro_realizado = sum((r.lucro_prejuizo for r in resultados), Decimal("0"))

    custo_total = posicao.quantidade * posicao.preco_medio
    valor_atual = None
    lpl_nao_realizado = None
    variacao_percentual = None

    if preco_atual is not None and posicao.quantidade > Decimal("0"):
        valor_atual = posicao.quantidade * preco_atual
        lpl_nao_realizado = valor_atual - custo_total
        if custo_total > Decimal("0"):
            variacao_percentual = (lpl_nao_realizado / custo_total) * Decimal("100")

    return RetornoAtivo(
        ticker=ticker,
        quantidade=posicao.quantidade,
        preco_medio=posicao.preco_medio,
        custo_total=custo_total,
        valor_atual=valor_atual,
        lucro_prejuizo_realizado=lucro_realizado,
        lucro_prejuizo_nao_realizado=lpl_nao_realizado,
        variacao_percentual=variacao_percentual,
    )


def calcular_retorno_portfolio(
    operacoes: list[Operacao],
    precos_atuais: dict[str, Decimal] | None = None,
) -> list[RetornoAtivo]:
    ops_por_ticker: dict[str, list[Operacao]] = {}
    for op in operacoes:
        ops_por_ticker.setdefault(op.ticker, []).append(op)

    return [
        calcular_retorno_ativo(ops, precos_atuais.get(ticker) if precos_atuais else None)
        for ticker, ops in ops_por_ticker.items()
    ]


def filtrar_por_periodo(
    operacoes: list[Operacao],
    inicio: date | None = None,
    fim: date | None = None,
) -> list[Operacao]:
    result = operacoes
    if inicio is not None:
        result = [op for op in result if op.data >= inicio]
    if fim is not None:
        result = [op for op in result if op.data <= fim]
    return result


def calcular_total_proventos(
    proventos: list[Provento],
    inicio: date | None = None,
    fim: date | None = None,
) -> Decimal:
    """Net provento income after IRRF already withheld at source."""
    filtered = proventos
    if inicio is not None:
        filtered = [p for p in filtered if p.data_pagamento >= inicio]
    if fim is not None:
        filtered = [p for p in filtered if p.data_pagamento <= fim]
    return sum((p.valor_total - p.irrf for p in filtered), Decimal("0"))
