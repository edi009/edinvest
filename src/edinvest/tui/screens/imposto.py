from pathlib import Path

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Footer, Header, Label, Select, DataTable, Button
from textual.containers import VerticalScroll, Horizontal

_MESES = [
    ("Janeiro", "1"), ("Fevereiro", "2"), ("Março", "3"),
    ("Abril", "4"), ("Maio", "5"), ("Junho", "6"),
    ("Julho", "7"), ("Agosto", "8"), ("Setembro", "9"),
    ("Outubro", "10"), ("Novembro", "11"), ("Dezembro", "12"),
]

_ANOS = [(str(a), str(a)) for a in range(2020, 2031)]


class ImpostoScreen(Screen):
    """Tela de apuração de Imposto de Renda mensal."""

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with VerticalScroll():
            yield Label("[bold]Apuração de IR[/bold]", markup=True)
            with Horizontal():
                yield Label("Mês: ")
                yield Select(_MESES, id="sel-mes", prompt="Mês")
                yield Label("  Ano: ")
                yield Select(_ANOS, id="sel-ano", prompt="Ano")
                yield Label("  Portfólio: ")
                yield Select([], id="sel-portfolio", prompt="Todos")
            yield Button("Calcular", id="btn-calcular", variant="primary")
            yield Label("", id="resumo-ir")
            yield DataTable(id="tabela-vendas")
            yield Button("Exportar CSV", id="btn-exportar", variant="success")
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one("#tabela-vendas", DataTable)
        table.add_columns(
            "Ticker", "Classe", "Data", "Qtd", "PM (R$)",
            "Preço Venda (R$)", "Lucro (R$)", "Alíquota", "IR (R$)", "Status",
        )
        self._load_portfolios()

    def _load_portfolios(self) -> None:
        try:
            from edinvest.storage.portfolios_repo import PortfoliosRepo
            data_dir = self.app._data_dir  # type: ignore[attr-defined]
            repo = PortfoliosRepo(data_dir / "portfolios.csv")
            portfolios = repo.get_all()
            sel = self.query_one("#sel-portfolio", Select)
            sel.set_options([("Todos", "")] + [(p.nome, p.id) for p in portfolios])
        except Exception:
            pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-calcular":
            self._calcular()
        elif event.button.id == "btn-exportar":
            self._exportar()

    def _calcular(self) -> None:
        mes_sel = self.query_one("#sel-mes", Select)
        ano_sel = self.query_one("#sel-ano", Select)
        port_sel = self.query_one("#sel-portfolio", Select)

        if mes_sel.value is Select.BLANK or ano_sel.value is Select.BLANK:
            self._set_resumo("Selecione mês e ano.", error=True)
            return

        mes = int(mes_sel.value)
        ano = int(ano_sel.value)
        portfolio_id = None if (port_sel.value is Select.BLANK or port_sel.value == "") else port_sel.value

        try:
            resultado = self._apurar(mes, ano, portfolio_id)
            self._popular_tabela(resultado)
            total = resultado.total_ir_devido
            self._set_resumo(f"IR total devido em {mes:02d}/{ano}: R$ {total:.2f}")
            self._ultimo_resultado = resultado
        except Exception as e:
            self._set_resumo(f"Erro: {e}", error=True)

    def _apurar(self, mes: int, ano: int, portfolio_id: str | None):
        from decimal import Decimal
        from edinvest.storage.operacoes_repo import OperacoesRepo
        from edinvest.storage.ativos_repo import AtivosRepo
        from edinvest.storage.prejuizos_repo import PrejuizosRepo
        from edinvest.imposto.apuracao import calcular_apuracao

        data_dir = self.app._data_dir  # type: ignore[attr-defined]
        ops_repo = OperacoesRepo(data_dir / "operacoes.csv")
        ativos_repo = AtivosRepo(data_dir / "ativos.csv")
        prej_repo = PrejuizosRepo(data_dir / "prejuizos.csv")

        todas_ops = ops_repo.get_all()
        ativos = {a.ticker: a for a in ativos_repo.get_all()}

        portfolios = {op.portfolio_id for op in todas_ops} if portfolio_id is None else {portfolio_id}

        from edinvest.imposto.apuracao import ResultadoApuracao, ItemApuracao
        from dataclasses import dataclass

        # Combine results across portfolios when "Todos" selected
        todos_itens = []
        total_ir = Decimal("0")
        novos_prejuizos: dict[str, Decimal] = {}

        for pid in portfolios:
            ops = [o for o in todas_ops if o.portfolio_id == pid]
            prejuizos = {
                p.categoria: p.valor
                for p in prej_repo.get_all()
                if p.portfolio_id == pid
            }
            res = calcular_apuracao(mes, ano, pid, ops, ativos, prejuizos)
            todos_itens.extend(res.itens)
            total_ir += res.total_ir_devido
            for cat, val in res.novos_prejuizos.items():
                novos_prejuizos[cat] = novos_prejuizos.get(cat, Decimal("0")) + val

        return ResultadoApuracao(
            mes=mes,
            ano=ano,
            portfolio_id=portfolio_id or "todos",
            itens=todos_itens,
            total_ir_devido=total_ir,
            novos_prejuizos=novos_prejuizos,
        )

    def _popular_tabela(self, resultado) -> None:
        table = self.query_one("#tabela-vendas", DataTable)
        table.clear()
        for item in resultado.itens:
            status = "Isento" if item.isento else "Tributado"
            table.add_row(
                item.ticker,
                item.classe.value,
                str(item.data),
                str(item.quantidade),
                f"{item.preco_medio:.2f}",
                f"{item.preco_venda:.2f}",
                f"{item.lucro_bruto:.2f}",
                f"{item.aliquota:.0%}",
                f"{item.ir_devido:.2f}",
                status,
            )

    def _exportar(self) -> None:
        resultado = getattr(self, "_ultimo_resultado", None)
        if resultado is None:
            self._set_resumo("Execute o cálculo antes de exportar.", error=True)
            return
        try:
            from edinvest.imposto.relatorio import exportar_csv
            data_dir = self.app._data_dir  # type: ignore[attr-defined]
            destino = data_dir / f"ir_{resultado.ano}_{resultado.mes:02d}.csv"
            exportar_csv(resultado.itens, destino)
            self._set_resumo(f"Exportado: {destino}")
        except Exception as e:
            self._set_resumo(f"Erro ao exportar: {e}", error=True)

    def _set_resumo(self, msg: str, error: bool = False) -> None:
        color = "red" if error else "green"
        self.query_one("#resumo-ir", Label).update(f"[{color}]{msg}[/{color}]")
