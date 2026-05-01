from dataclasses import dataclass
from decimal import Decimal

from .ativo import ClasseAtivo


@dataclass(frozen=True)
class Portfolio:
    id: str
    nome: str
    descricao: str = ""


@dataclass(frozen=True)
class MetaAlocacao:
    portfolio_id: str
    classe: ClasseAtivo
    percentual: Decimal
