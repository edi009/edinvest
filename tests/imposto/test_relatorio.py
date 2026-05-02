"""Tests for IR report CSV export."""
import uuid
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from edinvest.domain.ativo import ClasseAtivo
from edinvest.imposto.apuracao import ItemApuracao
from edinvest.imposto.relatorio import exportar_csv


def _item(
    ticker="VALE3",
    classe=ClasseAtivo.ACAO,
    data=date(2024, 4, 30),
    quantidade=Decimal("100"),
    preco_medio=Decimal("60"),
    preco_venda=Decimal("80"),
    lucro_bruto=Decimal("2000"),
    aliquota=Decimal("0.15"),
    ir_devido=Decimal("300"),
    prejuizo_usado=Decimal("0"),
    isento=False,
):
    return ItemApuracao(
        ticker=ticker,
        classe=classe,
        data=data,
        quantidade=quantidade,
        preco_medio=preco_medio,
        preco_venda=preco_venda,
        lucro_bruto=lucro_bruto,
        aliquota=aliquota,
        ir_devido=ir_devido,
        prejuizo_usado=prejuizo_usado,
        isento=isento,
    )


def test_exportar_csv_cria_arquivo(tmp_path):
    destino = tmp_path / "relatorio.csv"
    exportar_csv([_item()], destino)
    assert destino.exists()


def test_exportar_csv_cabecalho(tmp_path):
    destino = tmp_path / "relatorio.csv"
    exportar_csv([_item()], destino)
    lines = destino.read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("data,")
    assert "ticker" in lines[0]
    assert "lucro_bruto" in lines[0]
    assert "ir_devido" in lines[0]


def test_exportar_csv_valores(tmp_path):
    destino = tmp_path / "relatorio.csv"
    exportar_csv([_item()], destino)
    lines = destino.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2  # header + 1 row
    row = lines[1]
    assert "VALE3" in row
    assert "2024-04-30" in row


def test_exportar_csv_isento_marcado(tmp_path):
    destino = tmp_path / "relatorio.csv"
    exportar_csv([_item(isento=True, ir_devido=Decimal("0"))], destino)
    content = destino.read_text(encoding="utf-8")
    assert "isento" in content.lower() or "True" in content or "Isento" in content


def test_exportar_csv_multiplos_itens(tmp_path):
    destino = tmp_path / "relatorio.csv"
    itens = [_item(ticker="VALE3"), _item(ticker="HGRU11", classe=ClasseAtivo.FII)]
    exportar_csv(itens, destino)
    lines = destino.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3  # header + 2 rows
