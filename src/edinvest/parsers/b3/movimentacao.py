from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import pandas as pd

from edinvest.domain.operacao import TipoOperacao
from edinvest.domain.provento import TipoProvento


@dataclass(frozen=True)
class ProventoB3:
    """Raw provento data parsed from B3 movimentação file."""
    ticker: str
    tipo: TipoProvento
    data: date
    quantidade: Decimal
    preco_unitario: Decimal
    valor: Decimal
    instituicao: str = ""


@dataclass(frozen=True)
class OperacaoB3:
    """Raw operation data parsed from B3 movimentação file."""
    ticker: str
    tipo: TipoOperacao
    data: date
    quantidade: Decimal
    preco_unitario: Decimal
    valor: Decimal
    instituicao: str = ""


@dataclass
class ResultadoMovimentacao:
    """Parsed result from a B3 movimentação Excel file."""
    operacoes: list[OperacaoB3] = field(default_factory=list)
    proventos: list[ProventoB3] = field(default_factory=list)


_TIPO_PROVENTO_MAP: dict[str, TipoProvento] = {
    "rendimento": TipoProvento.DIVIDENDO,
    "dividendo": TipoProvento.DIVIDENDO,
    "juros sobre capital próprio": TipoProvento.JCP,
    "jcp": TipoProvento.JCP,
    "rendimentos": TipoProvento.DIVIDENDO,
}

_TIPO_OPERACAO_MAP: dict[str, TipoOperacao] = {
    "compra": TipoOperacao.COMPRA,
    "venda": TipoOperacao.VENDA,
    "bonificação em ativos": TipoOperacao.BONIFICACAO,
    "desdobramento": TipoOperacao.DESDOBRAMENTO,
    "grupamento": TipoOperacao.GRUPAMENTO,
}


def _parse_ticker(produto: str) -> str:
    """Extract ticker from 'TICKER11 - FULL NAME' format."""
    return produto.split(" - ")[0].strip()


def _parse_date(date_str: str) -> date:
    return datetime.strptime(str(date_str).strip(), "%d/%m/%Y").date()


class MovimentacaoB3Parser:
    """Parser for B3 movimentação Excel files."""

    def parse(self, xlsx_path: Path) -> ResultadoMovimentacao:
        df = pd.read_excel(xlsx_path)
        resultado = ResultadoMovimentacao()

        for _, row in df.iterrows():
            try:
                movimentacao = str(row.get("Movimentação", "")).strip().lower()
                produto = str(row.get("Produto", "")).strip()
                ticker = _parse_ticker(produto)
                data = _parse_date(row.get("Data", ""))
                quantidade = Decimal(str(row.get("Quantidade", 0)))
                preco_unitario = Decimal(str(round(float(row.get("Preço unitário", 0)), 10)))
                valor = Decimal(str(round(float(row.get("Valor da Operação", 0)), 10)))
                instituicao = str(row.get("Instituição", "")).strip()

                if movimentacao in _TIPO_PROVENTO_MAP:
                    tipo_prov = _TIPO_PROVENTO_MAP[movimentacao]
                    resultado.proventos.append(
                        ProventoB3(
                            ticker=ticker,
                            tipo=tipo_prov,
                            data=data,
                            quantidade=quantidade,
                            preco_unitario=preco_unitario,
                            valor=valor,
                            instituicao=instituicao,
                        )
                    )
                elif movimentacao in _TIPO_OPERACAO_MAP:
                    tipo_op = _TIPO_OPERACAO_MAP[movimentacao]
                    resultado.operacoes.append(
                        OperacaoB3(
                            ticker=ticker,
                            tipo=tipo_op,
                            data=data,
                            quantidade=quantidade,
                            preco_unitario=preco_unitario,
                            valor=valor,
                            instituicao=instituicao,
                        )
                    )
            except Exception:
                continue

        return resultado
