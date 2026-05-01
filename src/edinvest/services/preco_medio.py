from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from ..domain.operacao import Operacao, TipoOperacao


@dataclass(frozen=True)
class Posicao:
    ticker: str
    portfolio_id: str
    quantidade: Decimal
    preco_medio: Decimal


@dataclass(frozen=True)
class ResultadoVenda:
    operacao_id: str
    ticker: str
    portfolio_id: str
    data: date
    quantidade_vendida: Decimal
    preco_venda: Decimal
    preco_medio: Decimal
    taxas: Decimal
    lucro_prejuizo: Decimal


def _processar(
    operacoes: list[Operacao],
) -> tuple[Decimal, Decimal, list[ResultadoVenda]]:
    """Process sorted operations; returns (quantidade, custo_total, resultados_vendas)."""
    quantidade = Decimal("0")
    custo_total = Decimal("0")
    resultados: list[ResultadoVenda] = []

    for op in sorted(operacoes, key=lambda o: o.data):
        if op.tipo == TipoOperacao.COMPRA:
            custo_total += op.preco_unitario * op.quantidade + op.taxas
            quantidade += op.quantidade

        elif op.tipo == TipoOperacao.VENDA:
            pm = custo_total / quantidade if quantidade > Decimal("0") else Decimal("0")
            resultados.append(
                ResultadoVenda(
                    operacao_id=op.id,
                    ticker=op.ticker,
                    portfolio_id=op.portfolio_id,
                    data=op.data,
                    quantidade_vendida=op.quantidade,
                    preco_venda=op.preco_unitario,
                    preco_medio=pm,
                    taxas=op.taxas,
                    lucro_prejuizo=(op.preco_unitario - pm) * op.quantidade - op.taxas,
                )
            )
            custo_total -= pm * op.quantidade
            quantidade -= op.quantidade
            if quantidade == Decimal("0"):
                custo_total = Decimal("0")

        elif op.tipo == TipoOperacao.BONIFICACAO:
            # CVM rule: bonus shares have zero cost → dilutes PM, total cost unchanged
            quantidade += op.quantidade

        elif op.tipo == TipoOperacao.DESDOBRAMENTO:
            # op.quantidade = ratio (e.g. 2 for a 2-for-1 split)
            quantidade *= op.quantidade

        elif op.tipo == TipoOperacao.GRUPAMENTO:
            # op.quantidade = ratio (e.g. 10 for a 10-for-1 reverse split)
            quantidade /= op.quantidade

    return quantidade, custo_total, resultados


def calcular_posicao(operacoes: list[Operacao]) -> Posicao:
    ticker = operacoes[0].ticker if operacoes else ""
    portfolio_id = operacoes[0].portfolio_id if operacoes else ""
    quantidade, custo_total, _ = _processar(operacoes)
    pm = custo_total / quantidade if quantidade > Decimal("0") else Decimal("0")
    return Posicao(
        ticker=ticker,
        portfolio_id=portfolio_id,
        quantidade=quantidade,
        preco_medio=pm,
    )


def calcular_resultados_vendas(operacoes: list[Operacao]) -> list[ResultadoVenda]:
    _, _, resultados = _processar(operacoes)
    return resultados
