from datetime import date
from decimal import Decimal
from pathlib import Path
import pytest
from edinvest.domain.provento import Provento, TipoProvento
from edinvest.storage.proventos_repo import ProventosRepo


@pytest.fixture
def repo(tmp_data_dir: Path) -> ProventosRepo:
    return ProventosRepo(tmp_data_dir / "proventos.csv")


def _dividendo(id: str = "prov1", portfolio_id: str = "p1") -> Provento:
    return Provento(
        id=id,
        portfolio_id=portfolio_id,
        ticker="HGLG11",
        tipo=TipoProvento.RENDIMENTO,
        data_pagamento=date(2024, 2, 10),
        valor_total=Decimal("150.00"),
        irrf=Decimal("0"),
    )


def test_get_all_empty(repo: ProventosRepo):
    assert repo.get_all() == []


def test_save_and_get_all(repo: ProventosRepo):
    prov = _dividendo()
    repo.save(prov)
    result = repo.get_all()
    assert len(result) == 1
    assert result[0] == prov


def test_get_by_portfolio(repo: ProventosRepo):
    repo.save(_dividendo(id="prov1", portfolio_id="p1"))
    repo.save(_dividendo(id="prov2", portfolio_id="p2"))
    result = repo.get_by_portfolio("p1")
    assert len(result) == 1
    assert result[0].portfolio_id == "p1"


def test_two_sequential_saves(repo: ProventosRepo):
    repo.save(_dividendo(id="prov1"))
    repo.save(_dividendo(id="prov2"))
    assert len(repo.get_all()) == 2
