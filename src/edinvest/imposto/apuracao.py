from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from edinvest.domain.ativo import Ativo, ClasseAtivo
from edinvest.domain.operacao import Operacao, TipoOperacao
from edinvest.imposto.regras import (
    LIMITE_ISENCAO_ACAO,
    aliquota_categoria,
    categoria_tributaria,
)
from edinvest.services.preco_medio import ResultadoVenda, calcular_resultados_vendas


@dataclass(frozen=True)
class ItemApuracao:
    ticker: str
    classe: ClasseAtivo
    data: date
    quantidade: Decimal
    preco_medio: Decimal
    preco_venda: Decimal
    lucro_bruto: Decimal
    aliquota: Decimal
    ir_devido: Decimal
    prejuizo_usado: Decimal
    isento: bool


@dataclass
class ResultadoApuracao:
    mes: int
    ano: int
    portfolio_id: str
    itens: list[ItemApuracao]
    total_ir_devido: Decimal
    novos_prejuizos: dict[str, Decimal]


def calcular_apuracao(
    mes: int,
    ano: int,
    portfolio_id: str,
    operacoes: list[Operacao],
    ativos: dict[str, Ativo],
    prejuizos_acumulados: dict[str, Decimal],
) -> ResultadoApuracao:
    """Compute monthly IR apuration for all sales in the given month/year."""
    # Group operations by ticker for PM calculation
    ops_by_ticker: dict[str, list[Operacao]] = defaultdict(list)
    for op in operacoes:
        if op.portfolio_id == portfolio_id:
            ops_by_ticker[op.ticker].append(op)

    # Gather sales for the target month with their PM
    vendas_mes: list[ResultadoVenda] = []
    for ticker, ops in ops_by_ticker.items():
        for rv in calcular_resultados_vendas(ops):
            if rv.data.month == mes and rv.data.year == ano:
                vendas_mes.append(rv)

    if not vendas_mes:
        return ResultadoApuracao(
            mes=mes,
            ano=ano,
            portfolio_id=portfolio_id,
            itens=[],
            total_ir_devido=Decimal("0"),
            novos_prejuizos=dict(prejuizos_acumulados),
        )

    # Compute total ACAO sales for exemption check
    total_vendas_acao = Decimal("0")
    for rv in vendas_mes:
        ativo = ativos.get(rv.ticker)
        if ativo and ativo.classe == ClasseAtivo.ACAO:
            total_vendas_acao += rv.preco_venda * rv.quantidade_vendida

    acao_isento = total_vendas_acao <= LIMITE_ISENCAO_ACAO

    # Accumulate profits/losses per category using carry-forward pools
    pools: dict[str, Decimal] = dict(prejuizos_acumulados)

    itens: list[ItemApuracao] = []
    for rv in sorted(vendas_mes, key=lambda r: r.data):
        ativo = ativos.get(rv.ticker)
        if ativo is None:
            continue
        cat = categoria_tributaria(ativo.classe)
        if cat is None:
            continue

        aliq = aliquota_categoria(cat)
        lucro_bruto = rv.lucro_prejuizo  # already deducts taxas
        isento = cat == "swing" and acao_isento

        if isento:
            # Exempt ACAO: profit/loss still tracked in pool for future months
            # but no IR is due
            if lucro_bruto < Decimal("0"):
                pools[cat] = pools.get(cat, Decimal("0")) + abs(lucro_bruto)
            itens.append(ItemApuracao(
                ticker=rv.ticker,
                classe=ativo.classe,
                data=rv.data,
                quantidade=rv.quantidade_vendida,
                preco_medio=rv.preco_medio,
                preco_venda=rv.preco_venda,
                lucro_bruto=lucro_bruto,
                aliquota=aliq,
                ir_devido=Decimal("0"),
                prejuizo_usado=Decimal("0"),
                isento=True,
            ))
            continue

        saldo_pool = pools.get(cat, Decimal("0"))
        prejuizo_usado = Decimal("0")
        lucro_tributavel = lucro_bruto

        if lucro_bruto > Decimal("0") and saldo_pool > Decimal("0"):
            prejuizo_usado = min(saldo_pool, lucro_bruto)
            lucro_tributavel = lucro_bruto - prejuizo_usado
            pools[cat] = saldo_pool - prejuizo_usado
        elif lucro_bruto < Decimal("0"):
            pools[cat] = saldo_pool + abs(lucro_bruto)
            lucro_tributavel = Decimal("0")

        ir = (lucro_tributavel * aliq) if lucro_tributavel > Decimal("0") else Decimal("0")

        itens.append(ItemApuracao(
            ticker=rv.ticker,
            classe=ativo.classe,
            data=rv.data,
            quantidade=rv.quantidade_vendida,
            preco_medio=rv.preco_medio,
            preco_venda=rv.preco_venda,
            lucro_bruto=lucro_bruto,
            aliquota=aliq,
            ir_devido=ir,
            prejuizo_usado=prejuizo_usado,
            isento=False,
        ))

    total_ir = sum((i.ir_devido for i in itens), Decimal("0"))

    return ResultadoApuracao(
        mes=mes,
        ano=ano,
        portfolio_id=portfolio_id,
        itens=itens,
        total_ir_devido=total_ir,
        novos_prejuizos=pools,
    )
