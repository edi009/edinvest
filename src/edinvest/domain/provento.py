from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum


class TipoProvento(str, Enum):
    DIVIDENDO = "DIVIDENDO"
    JCP = "JCP"
    RENDIMENTO = "RENDIMENTO"


@dataclass(frozen=True)
class Provento:
    id: str
    portfolio_id: str
    ticker: str
    tipo: TipoProvento
    data_pagamento: date
    valor_total: Decimal
    irrf: Decimal = Decimal("0")
