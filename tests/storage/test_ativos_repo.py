from pathlib import Path
import pytest
from edinvest.domain.ativo import Ativo, ClasseAtivo
from edinvest.storage.ativos_repo import AtivosRepo


@pytest.fixture
def repo(tmp_data_dir: Path) -> AtivosRepo:
    return AtivosRepo(tmp_data_dir / "ativos.csv")


def test_get_all_empty(repo: AtivosRepo):
    assert repo.get_all() == []


def test_save_and_get_by_ticker(repo: AtivosRepo):
    a = Ativo(ticker="PETR4", classe=ClasseAtivo.ACAO, nome="Petrobras")
    repo.save(a)
    result = repo.get_by_ticker("PETR4")
    assert result == a


def test_upsert_updates_existing(repo: AtivosRepo):
    a = Ativo(ticker="PETR4", classe=ClasseAtivo.ACAO)
    repo.save(a)
    updated = Ativo(ticker="PETR4", classe=ClasseAtivo.ACAO, nome="Petrobras ON")
    repo.save(updated)
    all_a = repo.get_all()
    assert len(all_a) == 1
    assert all_a[0].nome == "Petrobras ON"


def test_save_multiple(repo: AtivosRepo):
    repo.save(Ativo(ticker="PETR4", classe=ClasseAtivo.ACAO))
    repo.save(Ativo(ticker="HGLG11", classe=ClasseAtivo.FII))
    assert len(repo.get_all()) == 2


def test_get_by_ticker_not_found(repo: AtivosRepo):
    assert repo.get_by_ticker("NONEXISTENT") is None
