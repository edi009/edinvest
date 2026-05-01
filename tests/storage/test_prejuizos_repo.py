from decimal import Decimal
from pathlib import Path
import pytest
from edinvest.storage.prejuizos_repo import PrejuizoAcumulado, PrejuizosRepo


@pytest.fixture
def repo(tmp_data_dir: Path) -> PrejuizosRepo:
    return PrejuizosRepo(tmp_data_dir / "prejuizos_acumulados.csv")


def test_get_returns_none_when_empty(repo: PrejuizosRepo):
    assert repo.get("p1", "swing") is None


def test_save_and_get(repo: PrejuizosRepo):
    p = PrejuizoAcumulado(portfolio_id="p1", categoria="swing", valor=Decimal("500.00"))
    repo.save(p)
    result = repo.get("p1", "swing")
    assert result is not None
    assert result.valor == Decimal("500.00")


def test_save_upserts(repo: PrejuizosRepo):
    p1 = PrejuizoAcumulado(portfolio_id="p1", categoria="swing", valor=Decimal("500.00"))
    p2 = PrejuizoAcumulado(portfolio_id="p1", categoria="swing", valor=Decimal("300.00"))
    repo.save(p1)
    repo.save(p2)
    all_p = repo.get_all()
    assert len(all_p) == 1
    assert repo.get("p1", "swing").valor == Decimal("300.00")  # type: ignore


def test_separate_categories(repo: PrejuizosRepo):
    repo.save(PrejuizoAcumulado(portfolio_id="p1", categoria="swing", valor=Decimal("100")))
    repo.save(PrejuizoAcumulado(portfolio_id="p1", categoria="fii", valor=Decimal("200")))
    assert len(repo.get_all()) == 2
    assert repo.get("p1", "swing").valor == Decimal("100")  # type: ignore
    assert repo.get("p1", "fii").valor == Decimal("200")  # type: ignore


def test_separate_portfolios(repo: PrejuizosRepo):
    repo.save(PrejuizoAcumulado(portfolio_id="p1", categoria="swing", valor=Decimal("100")))
    repo.save(PrejuizoAcumulado(portfolio_id="p2", categoria="swing", valor=Decimal("200")))
    assert repo.get("p1", "swing").valor == Decimal("100")  # type: ignore
    assert repo.get("p2", "swing").valor == Decimal("200")  # type: ignore
