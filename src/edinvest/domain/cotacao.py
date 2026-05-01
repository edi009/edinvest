from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True)
class Cotacao:
    ticker: str
    preco: Decimal
    timestamp: datetime
    fonte: str
