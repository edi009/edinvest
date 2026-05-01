from datetime import date
from decimal import Decimal
from pathlib import Path
import pytest
from edinvest.domain.operacao import Operacao, TipoOperacao
from edinvest.storage.operacoes_repo import OperacoesRepo


@pytest.fixture
def repo(tmp_data_dir: Path) -> OperacoesRepo:
    return OperacoesRepo(tmp_data_dir / "operacoes.csv")


def _compra(id: str = "op1", portfolio_id: str = "p1", ticker: str = "PETR4") -> Operacao:
    return Operacao(
        id=id,
        portfolio_id=portfolio_id,
        ticker=ticker,
        tipo=TipoOperacao.COMPRA,
        data=date(2024, 1, 15),
        quantidade=Decimal("100"),
        preco_unitario=Decimal("38.50"),
        taxas=Decimal("5.00"),
    )


def test_get_all_empty(repo: OperacoesRepo):
    assert repo.get_all() == []


def test_save_and_get_all(repo: OperacoesRepo):
    op = _compra()
    repo.save(op)
    result = repo.get_all()
    assert len(result) == 1
    assert result[0] == op


def test_save_preserves_decimal_precision(repo: OperacoesRepo):
    op = _compra()
    repo.save(op)
    result = repo.get_all()[0]
    assert result.preco_unitario == Decimal("38.50")
    assert result.taxas == Decimal("5.00")


def test_save_preserves_date(repo: OperacoesRepo):
    op = _compra()
    repo.save(op)
    result = repo.get_all()[0]
    assert result.data == date(2024, 1, 15)


def test_get_by_portfolio(repo: OperacoesRepo):
    repo.save(_compra(id="op1", portfolio_id="p1"))
    repo.save(_compra(id="op2", portfolio_id="p2"))
    result = repo.get_by_portfolio("p1")
    assert len(result) == 1
    assert result[0].id == "op1"


def test_get_by_ticker_and_portfolio(repo: OperacoesRepo):
    repo.save(_compra(id="op1", portfolio_id="p1", ticker="PETR4"))
    repo.save(_compra(id="op2", portfolio_id="p1", ticker="VALE3"))
    result = repo.get_by_ticker("PETR4", "p1")
    assert len(result) == 1
    assert result[0].ticker == "PETR4"


def test_two_sequential_saves(repo: OperacoesRepo):
    repo.save(_compra(id="op1"))
    repo.save(_compra(id="op2"))
    assert len(repo.get_all()) == 2
