from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal

from edinvest.domain.ativo import ClasseAtivo

_ZERO = Decimal("0")
_HUNDRED = Decimal("100")


@dataclass(frozen=True)
class PosicaoClasse:
    ticker: str
    classe: ClasseAtivo
    valor: Decimal


@dataclass(frozen=True)
class SugestaoClasse:
    classe: ClasseAtivo
    valor_atual: Decimal
    peso_atual: Decimal
    meta: Decimal
    desvio: Decimal
    ajuste_recomendado: Decimal


@dataclass(frozen=True)
class SugestaoAtivo:
    ticker: str
    classe: ClasseAtivo
    peso_intra_classe: Decimal
    ajuste_recomendado: Decimal


@dataclass
class ResultadoRebalanceamento:
    total_patrimonio: Decimal
    sugestoes_classe: list[SugestaoClasse]
    sugestoes_ativo: list[SugestaoAtivo]


def calcular_rebalanceamento(
    posicoes: list[PosicaoClasse],
    metas: dict[ClasseAtivo, Decimal],
    aporte: Decimal = _ZERO,
) -> ResultadoRebalanceamento:
    if not posicoes and not metas:
        return ResultadoRebalanceamento(
            total_patrimonio=_ZERO,
            sugestoes_classe=[],
            sugestoes_ativo=[],
        )

    total_atual = sum(p.valor for p in posicoes)
    total_novo = total_atual + aporte

    valor_por_classe: dict[ClasseAtivo, Decimal] = defaultdict(lambda: _ZERO)
    for p in posicoes:
        valor_por_classe[p.classe] += p.valor

    todas_classes = set(valor_por_classe.keys()) | set(metas.keys())

    sugestoes_classe: list[SugestaoClasse] = []
    for classe in sorted(todas_classes, key=lambda c: c.value):
        valor_atual = valor_por_classe.get(classe, _ZERO)
        meta = metas.get(classe, _ZERO)
        peso_atual = (valor_atual / total_atual * _HUNDRED) if total_atual > _ZERO else _ZERO
        desvio = peso_atual - meta
        valor_meta = total_novo * meta / _HUNDRED if total_novo > _ZERO else _ZERO
        ajuste = valor_meta - valor_atual

        sugestoes_classe.append(SugestaoClasse(
            classe=classe,
            valor_atual=valor_atual,
            peso_atual=peso_atual,
            meta=meta,
            desvio=desvio,
            ajuste_recomendado=ajuste,
        ))

    ajuste_por_classe = {s.classe: s.ajuste_recomendado for s in sugestoes_classe}

    sugestoes_ativo: list[SugestaoAtivo] = []
    classes_com_compra = {s.classe for s in sugestoes_classe if s.ajuste_recomendado > _ZERO}

    for classe in classes_com_compra:
        tickers_classe = [p for p in posicoes if p.classe == classe]
        if not tickers_classe:
            continue

        total_classe = sum(p.valor for p in tickers_classe)
        ajuste_classe = ajuste_por_classe[classe]
        num_tickers = len(tickers_classe)
        target_por_ticker = Decimal("1") / Decimal(str(num_tickers))

        # Pre-compute how much each ticker is below its equal-weight target
        deficits = {
            p.ticker: max(
                target_por_ticker - (p.valor / total_classe if total_classe > _ZERO else _ZERO),
                _ZERO,
            )
            for p in tickers_classe
        }
        total_deficit = sum(deficits.values())

        for p in sorted(tickers_classe, key=lambda x: x.valor):
            peso_intra = (p.valor / total_classe) if total_classe > _ZERO else _ZERO
            deficit = deficits[p.ticker]
            ajuste_ativo = (
                ajuste_classe * deficit / total_deficit
                if total_deficit > _ZERO else _ZERO
            )
            sugestoes_ativo.append(SugestaoAtivo(
                ticker=p.ticker,
                classe=classe,
                peso_intra_classe=peso_intra * _HUNDRED,
                ajuste_recomendado=ajuste_ativo,
            ))

    return ResultadoRebalanceamento(
        total_patrimonio=total_atual,
        sugestoes_classe=sugestoes_classe,
        sugestoes_ativo=sugestoes_ativo,
    )
