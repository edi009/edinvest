from decimal import Decimal

from edinvest.domain.ativo import ClasseAtivo

ALIQUOTA_SWING: Decimal = Decimal("0.15")
ALIQUOTA_FII: Decimal = Decimal("0.20")
ALIQUOTA_ETF_RV: Decimal = Decimal("0.15")
ALIQUOTA_BDR: Decimal = Decimal("0.15")
LIMITE_ISENCAO_ACAO: Decimal = Decimal("20000")

_CATEGORIA_MAP: dict[ClasseAtivo, str] = {
    ClasseAtivo.ACAO: "swing",
    ClasseAtivo.FII: "fii",
    ClasseAtivo.ETF_RV: "etv_rv",
    ClasseAtivo.BDR: "bdr",
}

_ALIQUOTA_MAP: dict[str, Decimal] = {
    "swing": ALIQUOTA_SWING,
    "fii": ALIQUOTA_FII,
    "etv_rv": ALIQUOTA_ETF_RV,
    "bdr": ALIQUOTA_BDR,
}


def categoria_tributaria(classe: ClasseAtivo) -> str | None:
    return _CATEGORIA_MAP.get(classe)


def aliquota_categoria(cat: str) -> Decimal:
    return _ALIQUOTA_MAP[cat]
