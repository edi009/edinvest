from pathlib import Path

import pytest

from edinvest.tui.app import EdinvestApp
from edinvest.tui.screens.home import HomeScreen
from edinvest.tui.screens.importar import ImportarScreen
from edinvest.tui.screens.imposto import ImpostoScreen
from edinvest.tui.screens.config import ConfigScreen


@pytest.fixture
def app(tmp_data_dir: Path) -> EdinvestApp:
    return EdinvestApp(data_dir=tmp_data_dir)


async def test_app_starts_on_home_screen(app: EdinvestApp) -> None:
    async with app.run_test() as pilot:
        assert isinstance(pilot.app.screen, HomeScreen)


async def test_press_i_switches_to_importar(app: EdinvestApp) -> None:
    async with app.run_test() as pilot:
        await pilot.press("i")
        assert isinstance(pilot.app.screen, ImportarScreen)


async def test_press_r_switches_to_imposto(app: EdinvestApp) -> None:
    async with app.run_test() as pilot:
        await pilot.press("r")
        assert isinstance(pilot.app.screen, ImpostoScreen)


async def test_press_s_switches_to_config(app: EdinvestApp) -> None:
    async with app.run_test() as pilot:
        await pilot.press("s")
        assert isinstance(pilot.app.screen, ConfigScreen)


async def test_press_1_returns_to_home(app: EdinvestApp) -> None:
    async with app.run_test() as pilot:
        await pilot.press("i")
        assert isinstance(pilot.app.screen, ImportarScreen)
        await pilot.press("1")
        assert isinstance(pilot.app.screen, HomeScreen)


async def test_press_2_with_no_portfolios_stays_on_home(app: EdinvestApp) -> None:
    async with app.run_test() as pilot:
        await pilot.press("2")
        assert isinstance(pilot.app.screen, HomeScreen)


async def test_press_u_notifies(app: EdinvestApp) -> None:
    async with app.run_test() as pilot:
        await pilot.press("u")
        assert isinstance(pilot.app.screen, HomeScreen)


async def test_home_screen_shows_empty_patrimonio(app: EdinvestApp) -> None:
    async with app.run_test() as pilot:
        assert isinstance(pilot.app.screen, HomeScreen)
        patrimonio_label = pilot.app.screen.query_one("#patrimonio-total")
        assert patrimonio_label is not None


async def test_navigation_back_to_home_from_config(app: EdinvestApp) -> None:
    async with app.run_test() as pilot:
        await pilot.press("s")
        await pilot.press("1")
        assert isinstance(pilot.app.screen, HomeScreen)
