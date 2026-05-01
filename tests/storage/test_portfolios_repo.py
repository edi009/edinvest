import pytest
from decimal import Decimal
from pathlib import Path
from edinvest.domain.portfolio import Portfolio, MetaAlocacao
from edinvest.domain.ativo import ClasseAtivo
from edinvest.storage.portfolios_repo import PortfoliosRepo, PortfolioMetasRepo


@pytest.fixture
def portfolios_repo(tmp_data_dir: Path) -> PortfoliosRepo:
    return PortfoliosRepo(tmp_data_dir / "portfolios.csv")


@pytest.fixture
def metas_repo(tmp_data_dir: Path) -> PortfolioMetasRepo:
    return PortfolioMetasRepo(tmp_data_dir / "portfolio_metas.csv")


def test_get_all_empty(portfolios_repo: PortfoliosRepo):
    assert portfolios_repo.get_all() == []


def test_save_and_get_by_id(portfolios_repo: PortfoliosRepo):
    p = Portfolio(id="p1", nome="Pessoal", descricao="desc")
    portfolios_repo.save(p)
    result = portfolios_repo.get_by_id("p1")
    assert result == p


def test_save_multiple(portfolios_repo: PortfoliosRepo):
    p1 = Portfolio(id="p1", nome="Pessoal")
    p2 = Portfolio(id="p2", nome="Dependente")
    portfolios_repo.save(p1)
    portfolios_repo.save(p2)
    all_p = portfolios_repo.get_all()
    assert len(all_p) == 2


def test_upsert_updates_existing(portfolios_repo: PortfoliosRepo):
    p = Portfolio(id="p1", nome="Pessoal")
    portfolios_repo.save(p)
    updated = Portfolio(id="p1", nome="Pessoal Atualizado")
    portfolios_repo.save(updated)
    all_p = portfolios_repo.get_all()
    assert len(all_p) == 1
    assert all_p[0].nome == "Pessoal Atualizado"


def test_delete(portfolios_repo: PortfoliosRepo):
    p = Portfolio(id="p1", nome="Pessoal")
    portfolios_repo.save(p)
    portfolios_repo.delete("p1")
    assert portfolios_repo.get_by_id("p1") is None


def test_get_by_id_not_found(portfolios_repo: PortfoliosRepo):
    assert portfolios_repo.get_by_id("nonexistent") is None


def test_metas_save_and_get(metas_repo: PortfolioMetasRepo):
    metas = [
        MetaAlocacao(portfolio_id="p1", classe=ClasseAtivo.ACAO, percentual=Decimal("60")),
        MetaAlocacao(portfolio_id="p1", classe=ClasseAtivo.FII, percentual=Decimal("40")),
    ]
    metas_repo.save_metas("p1", metas)
    result = metas_repo.get_metas("p1")
    assert len(result) == 2
    assert sum(m.percentual for m in result) == Decimal("100")


def test_metas_replaces_existing(metas_repo: PortfolioMetasRepo):
    old_metas = [
        MetaAlocacao(portfolio_id="p1", classe=ClasseAtivo.ACAO, percentual=Decimal("100")),
    ]
    metas_repo.save_metas("p1", old_metas)
    new_metas = [
        MetaAlocacao(portfolio_id="p1", classe=ClasseAtivo.FII, percentual=Decimal("50")),
        MetaAlocacao(portfolio_id="p1", classe=ClasseAtivo.ACAO, percentual=Decimal("50")),
    ]
    metas_repo.save_metas("p1", new_metas)
    result = metas_repo.get_metas("p1")
    assert len(result) == 2


def test_metas_validates_sum_not_100(metas_repo: PortfolioMetasRepo):
    metas = [
        MetaAlocacao(portfolio_id="p1", classe=ClasseAtivo.ACAO, percentual=Decimal("60")),
        MetaAlocacao(portfolio_id="p1", classe=ClasseAtivo.FII, percentual=Decimal("30")),
    ]
    with pytest.raises(ValueError, match="100%"):
        metas_repo.save_metas("p1", metas)


def test_metas_isolated_per_portfolio(metas_repo: PortfolioMetasRepo):
    metas_p1 = [
        MetaAlocacao(portfolio_id="p1", classe=ClasseAtivo.ACAO, percentual=Decimal("100")),
    ]
    metas_p2 = [
        MetaAlocacao(portfolio_id="p2", classe=ClasseAtivo.FII, percentual=Decimal("100")),
    ]
    metas_repo.save_metas("p1", metas_p1)
    metas_repo.save_metas("p2", metas_p2)
    assert metas_repo.get_metas("p1")[0].classe == ClasseAtivo.ACAO
    assert metas_repo.get_metas("p2")[0].classe == ClasseAtivo.FII
