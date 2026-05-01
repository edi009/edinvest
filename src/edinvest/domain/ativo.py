from dataclasses import dataclass
from enum import Enum


class ClasseAtivo(str, Enum):
    ACAO = "ACAO"
    FII = "FII"
    ETF_RV = "ETF_RV"
    ETF_RF = "ETF_RF"
    TESOURO = "TESOURO"
    RF_PRIVADA = "RF_PRIVADA"
    BDR = "BDR"


@dataclass(frozen=True)
class Ativo:
    ticker: str
    classe: ClasseAtivo
    nome: str = ""
