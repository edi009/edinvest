import csv
from pathlib import Path

from edinvest.imposto.apuracao import ItemApuracao

_FIELDNAMES = [
    "data", "ticker", "classe", "quantidade",
    "preco_medio", "preco_venda", "lucro_bruto",
    "aliquota", "prejuizo_usado", "ir_devido", "isento",
]


def exportar_csv(itens: list[ItemApuracao], destino: Path) -> None:
    with open(destino, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=_FIELDNAMES)
        writer.writeheader()
        for item in itens:
            writer.writerow({
                "data": str(item.data),
                "ticker": item.ticker,
                "classe": item.classe.value,
                "quantidade": str(item.quantidade),
                "preco_medio": str(item.preco_medio),
                "preco_venda": str(item.preco_venda),
                "lucro_bruto": str(item.lucro_bruto),
                "aliquota": str(item.aliquota),
                "prejuizo_usado": str(item.prejuizo_usado),
                "ir_devido": str(item.ir_devido),
                "isento": str(item.isento),
            })
