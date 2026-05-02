from pathlib import Path

from edinvest.parsers.b3.movimentacao import MovimentacaoB3Parser, ProventoB3


def extrair_proventos(xlsx_path: Path) -> list[ProventoB3]:
    """Convenience wrapper — return only proventos from a B3 movimentação file."""
    parser = MovimentacaoB3Parser()
    resultado = parser.parse(xlsx_path)
    return resultado.proventos
