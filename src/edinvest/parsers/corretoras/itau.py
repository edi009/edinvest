import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pdfplumber

from edinvest.domain.operacao import TipoOperacao
from edinvest.parsers.base import CorretoraPDFParser, NotaCorretagem, OperacaoBruta

_ITAU_MARKERS = ["ItaúCorretora de Valores", "Itau Corretora de Valores", "ITAUCORRETORA"]


def _parse_money(s: str) -> Decimal:
    """Convert 'R$ 3,17' or '3.325,44' to Decimal."""
    clean = s.replace("R$", "").strip()
    clean = clean.replace(".", "").replace(",", ".")
    return Decimal(clean)


def _extract_valor(text: str, label: str) -> Decimal:
    """Extract a monetary value following a label in the summary text."""
    pattern = re.escape(label) + r"\s+R\$\s*([\d.]+,\d+)"
    match = re.search(pattern, text)
    if match:
        return _parse_money(match.group(1))
    return Decimal("0")


def _extract_ticker(especificacao: str) -> str:
    """Best-effort extraction of B3 ticker from the PDF abbreviated name."""
    spec = especificacao.strip()

    if spec.startswith("FII "):
        # "FII CPSH CI" → "CPSH11"; "FII VINCI LG CI ER" → "VINCILG11"
        inner = spec[4:]
        parts = inner.split()
        code_parts = []
        for p in parts:
            if p in ("CI", "ER"):
                break
            code_parts.append(p)
        code = "".join(code_parts)[:6]
        return f"{code}11"

    if " CI" in spec:
        # ETF like "TREND OURO CI"
        code = spec.split(" CI")[0].replace(" ", "")[:6]
        return f"{code}11"

    # Stocks: "VALE ON NM" → "VALE" (user must add digit suffix)
    parts = spec.split()
    return parts[0][:6] if parts else spec


class ItauParser(CorretoraPDFParser):
    """Parser for Itaú brokerage notes (PDF)."""

    def pode_processar(self, pdf_path: Path) -> bool:
        if not pdf_path.is_file():
            return False
        try:
            with pdfplumber.open(pdf_path) as pdf:
                if not pdf.pages:
                    return False
                text = pdf.pages[0].extract_text() or ""
                return any(m in text for m in _ITAU_MARKERS)
        except Exception:
            return False

    def extrair(self, pdf_path: Path) -> NotaCorretagem:
        with pdfplumber.open(pdf_path) as pdf:
            page = pdf.pages[0]
            tables = page.extract_tables()

        nota_id, data = self._parse_header(tables[0])
        operacoes = self._parse_operacoes(tables[1])
        (
            taxa_liquidacao,
            taxa_registro,
            emolumentos,
            taxa_custodia,
            corretagem,
            valor_liquido,
        ) = self._parse_financeiro(tables[2])

        return NotaCorretagem(
            nota_id=nota_id,
            data=data,
            operacoes=operacoes,
            taxa_liquidacao=taxa_liquidacao,
            taxa_registro=taxa_registro,
            emolumentos=emolumentos,
            taxa_custodia=taxa_custodia,
            corretagem=corretagem,
            valor_liquido=valor_liquido,
        )

    def _parse_header(self, table: list) -> tuple:
        nota_id = ""
        data = None
        for row in table[:2]:
            for cell in row:
                if not cell:
                    continue
                if "Nº da Nota" in cell:
                    nota_id = cell.strip().split("\n")[-1]
                if "Data do pregão" in cell:
                    date_str = cell.strip().split("\n")[-1]
                    data = datetime.strptime(date_str, "%d/%m/%Y").date()
        return nota_id, data

    def _parse_operacoes(self, table: list) -> list[OperacaoBruta]:
        operacoes = []
        for row in table[1:]:
            if not row or len(row) < 10:
                continue
            negociacao = row[1] or ""
            if "LISTADO" not in negociacao and "OPCAO" not in negociacao:
                continue
            cv_raw = (row[2] or "").split("\n")[0].strip()
            if cv_raw not in ("C", "V"):
                continue
            especificacao = (row[5] or "").strip()
            qtd_str = (row[7] or "").strip()
            preco_str = (row[8] or "").strip()
            valor_str = (row[9] or "").strip()
            if not qtd_str or not preco_str:
                continue
            try:
                quantidade = Decimal(qtd_str)
                preco_unitario = _parse_money(preco_str)
                valor = _parse_money(valor_str)
            except InvalidOperation:
                continue
            tipo = TipoOperacao.COMPRA if cv_raw == "C" else TipoOperacao.VENDA
            ticker = _extract_ticker(especificacao)
            operacoes.append(
                OperacaoBruta(
                    especificacao=especificacao,
                    ticker=ticker,
                    tipo=tipo,
                    quantidade=quantidade,
                    preco_unitario=preco_unitario,
                    valor=valor,
                )
            )
        return operacoes

    def _parse_financeiro(
        self, table: list
    ) -> tuple[Decimal, Decimal, Decimal, Decimal, Decimal, Decimal]:
        summary = "\n".join(row[2] for row in table if row[2])

        taxa_liquidacao = _extract_valor(summary, "Taxa de liquidação/CCP")
        taxa_registro = _extract_valor(summary, "Taxa de Registro")
        emolumentos = _extract_valor(summary, "Emolumentos")
        taxa_custodia = _extract_valor(summary, "Taxa de transferência de ativos")

        # Corretagem = sum of Clearing + Execução entries in Corretagem/Despesas
        corretagem_match = re.search(
            r"Corretagem/Despesas.*?Total R\$\s*([\d.]+,\d+)", summary, re.DOTALL
        )
        corretagem = (
            _parse_money(corretagem_match.group(1)) if corretagem_match else Decimal("0")
        )

        # Líquido para DD/MM/YYYY R$ XX
        liquido_match = re.search(r"Líquido para \d{2}/\d{2}/\d{4} R\$\s*([\d.]+,\d+)", summary)
        valor_liquido = (
            _parse_money(liquido_match.group(1)) if liquido_match else Decimal("0")
        )

        return taxa_liquidacao, taxa_registro, emolumentos, taxa_custodia, corretagem, valor_liquido
