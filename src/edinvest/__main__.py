import sys

from edinvest import __version__


def _cmd_cotacoes_refresh() -> None:
    from edinvest.cotacoes.service import make_service

    service = make_service()
    results = service.refresh_all()
    if not results:
        print("Cache vazio — nenhum ticker para atualizar.")
        return
    for ticker, cotacao in sorted(results.items()):
        print(f"{ticker}: R$ {cotacao.preco:.2f} ({cotacao.fonte})")


def main() -> None:
    args = sys.argv[1:]
    if args == ["cotacoes", "refresh"]:
        _cmd_cotacoes_refresh()
        return
    if args == ["--version"]:
        print(f"edinvest v{__version__}")
        return
    from edinvest.tui.app import EdinvestApp
    EdinvestApp().run()


if __name__ == "__main__":
    main()
