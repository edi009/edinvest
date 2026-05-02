from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal

from edinvest.domain.ativo import ClasseAtivo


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
    aporte: Decimal = Decimal("0"),
) -> ResultadoRebalanceamento:
    if not posicoes and not metas:
        return ResultadoRebalanceamento(
            total_patrimonio=Decimal("0"),
            sugestoes_classe=[],
            sugestoes_ativo=[],
        )

    total_atual = sum(p.valor for p in posicoes)
    total_novo = total_atual + aporte

    # Aggregate value per class
    valor_por_classe: dict[ClasseAtivo, Decimal] = defaultdict(lambda: Decimal("0"))
    for p in posicoes:
        valor_por_classe[p.classe] += p.valor

    # All classes that appear in either positions or targets
    todas_classes = set(valor_por_classe.keys()) | set(metas.keys())

    sugestoes_classe: list[SugestaoClasse] = []
    for classe in sorted(todas_classes, key=lambda c: c.value):
        valor_atual = valor_por_classe.get(classe, Decimal("0"))
        meta = metas.get(classe, Decimal("0"))
        peso_atual = (valor_atual / total_atual * 100) if total_atual > Decimal("0") else Decimal("0")
        desvio = peso_atual - meta
        valor_meta = total_novo * meta / Decimal("100") if total_novo > Decimal("0") else Decimal("0")
        ajuste = valor_meta - valor_atual

        sugestoes_classe.append(SugestaoClasse(
            classe=classe,
            valor_atual=valor_atual,
            peso_atual=peso_atual,
            meta=meta,
            desvio=desvio,
            ajuste_recomendado=ajuste,
        ))

    # Within-class prioritization: ticker with lower weight gets proportionally more
    sugestoes_ativo: list[SugestaoAtivo] = []
    classes_com_compra = {s.classe for s in sugestoes_classe if s.ajuste_recomendado > Decimal("0")}

    for classe in classes_com_compra:
        tickers_classe = [p for p in posicoes if p.classe == classe]
        if not tickers_classe:
            continue

        total_classe = sum(p.valor for p in tickers_classe)
        ajuste_classe = next(
            s.ajuste_recomendado for s in sugestoes_classe if s.classe == classe
        )
        num_tickers = len(tickers_classe)

        # Equal target weight within class: each ticker gets 1/n of total target
        target_por_ticker = Decimal("1") / Decimal(str(num_tickers))

        for p in sorted(tickers_classe, key=lambda x: x.valor):
            peso_intra = (p.valor / total_classe) if total_classe > Decimal("0") else Decimal("0")
            # Deficit relative to equal-weight target determines buy priority
            deficit = target_por_ticker - peso_intra
            if deficit > Decimal("0"):
                ajuste_ativo = ajuste_classe * deficit / sum(
                    max(target_por_ticker - (t.valor / total_classe if total_classe > 0 else Decimal("0")), Decimal("0"))
                    for t in tickers_classe
                ) if any(
                    target_por_ticker - (t.valor / total_classe if total_classe > 0 else Decimal("0")) > 0
                    for t in tickers_classe
                ) else Decimal("0")
            else:
                ajuste_ativo = Decimal("0")

            sugestoes_ativo.append(SugestaoAtivo(
                ticker=p.ticker,
                classe=classe,
                peso_intra_classe=peso_intra * 100,
                ajuste_recomendado=ajuste_ativo,
            ))

    return ResultadoRebalanceamento(
        total_patrimonio=total_atual,
        sugestoes_classe=sugestoes_classe,
        sugestoes_ativo=sugestoes_ativo,
    )
