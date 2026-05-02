from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path

from edinvest.domain.operacao import TipoOperacao


@dataclass(frozen=True)
class OperacaoBruta:
    """A single parsed operation before portfolio assignment."""
    especificacao: str
    ticker: str
    tipo: TipoOperacao
    quantidade: Decimal
    preco_unitario: Decimal
    valor: Decimal


@dataclass
class NotaCorretagem:
    """Parsed brokerage note containing operations and fees."""
    nota_id: str
    data: date
    operacoes: list[OperacaoBruta] = field(default_factory=list)
    taxa_liquidacao: Decimal = field(default_factory=lambda: Decimal("0"))
    taxa_registro: Decimal = field(default_factory=lambda: Decimal("0"))
    emolumentos: Decimal = field(default_factory=lambda: Decimal("0"))
    taxa_custodia: Decimal = field(default_factory=lambda: Decimal("0"))
    corretagem: Decimal = field(default_factory=lambda: Decimal("0"))
    valor_liquido: Decimal = field(default_factory=lambda: Decimal("0"))

    @property
    def total_taxas(self) -> Decimal:
        return (
            self.taxa_liquidacao
            + self.taxa_registro
            + self.emolumentos
            + self.taxa_custodia
            + self.corretagem
        )

    def taxa_por_operacao(self, op: OperacaoBruta) -> Decimal:
        total_valor = sum(o.valor for o in self.operacoes) or Decimal("1")
        return (op.valor / total_valor) * self.total_taxas


class CorretoraPDFParser(ABC):
    """Interface for broker PDF parsers."""

    @abstractmethod
    def pode_processar(self, pdf_path: Path) -> bool:
        """Return True if this parser can process the given PDF."""
        ...

    @abstractmethod
    def extrair(self, pdf_path: Path) -> NotaCorretagem:
        """Extract a NotaCorretagem from the given PDF file."""
        ...
