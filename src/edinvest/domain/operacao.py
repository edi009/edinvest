from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum


class TipoOperacao(str, Enum):
    COMPRA = "COMPRA"
    VENDA = "VENDA"
    BONIFICACAO = "BONIFICACAO"
    DESDOBRAMENTO = "DESDOBRAMENTO"
    GRUPAMENTO = "GRUPAMENTO"


TIPOS_POSICAO: frozenset["TipoOperacao"] = frozenset({
    TipoOperacao.COMPRA, TipoOperacao.VENDA,
    TipoOperacao.BONIFICACAO, TipoOperacao.DESDOBRAMENTO,
    TipoOperacao.GRUPAMENTO,
})


@dataclass(frozen=True)
class Operacao:
    id: str
    portfolio_id: str
    ticker: str
    tipo: TipoOperacao
    data: date
    quantidade: Decimal
    preco_unitario: Decimal
    taxas: Decimal = Decimal("0")
    nota_id: str = ""
