from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal

from edinvest.domain.ativo import Ativo
from edinvest.domain.operacao import Operacao, TIPOS_POSICAO
from edinvest.domain.portfolio import Portfolio
from edinvest.services.preco_medio import calcular_posicao


@dataclass
class PatrimonioConsolidado:
    total: Decimal
    por_portfolio: dict[str, Decimal] = field(default_factory=dict)
    por_classe: dict[str, Decimal] = field(default_factory=dict)


def consolidar(
    portfolios: list[Portfolio],
    operacoes: list[Operacao],
    ativos: dict[str, Ativo],
    cotacoes: dict[str, Decimal],
) -> PatrimonioConsolidado:
    por_portfolio: dict[str, Decimal] = {}
    por_classe: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    total = Decimal("0")

    ops_por_portfolio: dict[str, list[Operacao]] = defaultdict(list)
    for op in operacoes:
        ops_por_portfolio[op.portfolio_id].append(op)

    for portfolio in portfolios:
        ops = ops_por_portfolio.get(portfolio.id, [])

        ops_por_ticker: dict[str, list[Operacao]] = defaultdict(list)
        for op in ops:
            if op.tipo in TIPOS_POSICAO:
                ops_por_ticker[op.ticker].append(op)

        port_total = Decimal("0")
        for ticker, ticker_ops in ops_por_ticker.items():
            posicao = calcular_posicao(ticker_ops)
            if posicao.quantidade <= Decimal("0"):
                continue
            preco = cotacoes.get(ticker, Decimal("0"))
            valor = posicao.quantidade * preco
            port_total += valor

            ativo = ativos.get(ticker)
            classe = ativo.classe.value if ativo else "OUTRO"
            por_classe[classe] += valor

        por_portfolio[portfolio.id] = port_total
        total += port_total

    return PatrimonioConsolidado(
        total=total,
        por_portfolio=por_portfolio,
        por_classe=dict(por_classe),
    )
