import uuid
from decimal import Decimal
from pathlib import Path

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Footer, Header, Label, Select, Input, Button, DataTable
from textual.containers import VerticalScroll, Horizontal


class ImportarScreen(Screen):
    """Tela de importação de notas de corretagem e extratos B3."""

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with VerticalScroll():
            yield Label("[bold]Importar Arquivo[/bold]", markup=True)
            with Horizontal():
                yield Label("Portfólio: ")
                yield Select([], id="sel-portfolio", prompt="Selecione o portfólio")
            with Horizontal():
                yield Label("Arquivo:   ")
                yield Input(placeholder="/caminho/para/arquivo.pdf", id="inp-arquivo")
            yield Button("Carregar prévia", id="btn-preview", variant="primary")
            yield Label("", id="lbl-status")
            yield DataTable(id="preview-table")
            yield Button("Confirmar importação", id="btn-confirmar", variant="success")
        yield Footer()

    def on_mount(self) -> None:
        preview = self.query_one("#preview-table", DataTable)
        preview.add_columns("Ticker", "Tipo", "Data", "Qtd", "Preço (R$)", "Taxas (R$)")
        self._load_portfolios()

    def _load_portfolios(self) -> None:
        try:
            from edinvest.storage.portfolios_repo import PortfoliosRepo
            data_dir = self.app._data_dir  # type: ignore[attr-defined]
            repo = PortfoliosRepo(data_dir / "portfolios.csv")
            portfolios = repo.get_all()
            sel = self.query_one("#sel-portfolio", Select)
            sel.set_options([(p.nome, p.id) for p in portfolios])
        except Exception:
            pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-preview":
            self._carregar_preview()
        elif event.button.id == "btn-confirmar":
            self._confirmar_importacao()

    def _carregar_preview(self) -> None:
        arquivo = self.query_one("#inp-arquivo", Input).value.strip()
        if not arquivo:
            self._set_status("Informe o caminho do arquivo.", error=True)
            return
        path = Path(arquivo)
        if not path.exists():
            self._set_status(f"Arquivo não encontrado: {arquivo}", error=True)
            return

        table = self.query_one("#preview-table", DataTable)
        table.clear()
        self._pending_ops: list = []
        self._pending_proventos: list = []

        if path.suffix.lower() == ".pdf":
            self._preview_pdf(path, table)
        elif path.suffix.lower() in (".xlsx", ".xls"):
            self._preview_excel(path, table)
        else:
            self._set_status(f"Formato não suportado: {path.suffix}", error=True)

    def _preview_pdf(self, path: Path, table: DataTable) -> None:
        from edinvest.parsers.corretoras import detectar_parser
        parser = detectar_parser(path)
        if parser is None:
            self._set_status("Nenhum parser reconhece este PDF.", error=True)
            return
        try:
            nota = parser.extrair(path)
            self._pending_nota = nota
            for op in nota.operacoes:
                taxa = nota.taxa_por_operacao(op)
                table.add_row(
                    op.ticker,
                    op.tipo.value,
                    str(nota.data),
                    str(op.quantidade),
                    f"{op.preco_unitario:.2f}",
                    f"{taxa:.4f}",
                )
            self._set_status(
                f"Nota {nota.nota_id} — {len(nota.operacoes)} operação(ões) detectada(s)."
            )
        except Exception as e:
            self._set_status(f"Erro ao processar PDF: {e}", error=True)

    def _preview_excel(self, path: Path, table: DataTable) -> None:
        from edinvest.parsers.b3.movimentacao import MovimentacaoB3Parser
        try:
            parser = MovimentacaoB3Parser()
            resultado = parser.parse(path)
            self._pending_resultado = resultado
            for op in resultado.operacoes:
                table.add_row(
                    op.ticker, op.tipo.value, str(op.data),
                    str(op.quantidade), f"{op.preco_unitario:.2f}", "0.00",
                )
            for prov in resultado.proventos:
                table.add_row(
                    prov.ticker, prov.tipo.value, str(prov.data),
                    str(prov.quantidade), f"{prov.preco_unitario:.4f}", "0.00",
                )
            total = len(resultado.operacoes) + len(resultado.proventos)
            self._set_status(f"{total} movimentação(ões) detectada(s).")
        except Exception as e:
            self._set_status(f"Erro ao processar Excel: {e}", error=True)

    def _confirmar_importacao(self) -> None:
        sel = self.query_one("#sel-portfolio", Select)
        if sel.value is Select.BLANK:
            self._set_status("Selecione um portfólio.", error=True)
            return
        portfolio_id = sel.value
        try:
            self._persistir(portfolio_id)
            self._set_status("Importação concluída com sucesso!")
            self.query_one("#preview-table", DataTable).clear()
        except Exception as e:
            self._set_status(f"Erro ao salvar: {e}", error=True)

    def _persistir(self, portfolio_id: str) -> None:
        data_dir = self.app._data_dir  # type: ignore[attr-defined]
        from edinvest.storage.operacoes_repo import OperacoesRepo
        from edinvest.storage.proventos_repo import ProventosRepo
        from edinvest.storage.ativos_repo import AtivosRepo
        from edinvest.domain.operacao import Operacao
        from edinvest.domain.provento import Provento

        ops_repo = OperacoesRepo(data_dir / "operacoes.csv")
        ativos_repo = AtivosRepo(data_dir / "ativos.csv")

        nota = getattr(self, "_pending_nota", None)
        resultado = getattr(self, "_pending_resultado", None)

        if nota:
            for op in nota.operacoes:
                self._ensure_ativo(ativos_repo, op.ticker)
                operacao = Operacao(
                    id=str(uuid.uuid4()),
                    portfolio_id=portfolio_id,
                    ticker=op.ticker,
                    tipo=op.tipo,
                    data=nota.data,
                    quantidade=op.quantidade,
                    preco_unitario=op.preco_unitario,
                    taxas=nota.taxa_por_operacao(op),
                    nota_id=nota.nota_id,
                )
                ops_repo.save(operacao)

        if resultado:
            provs_repo = ProventosRepo(data_dir / "proventos.csv")
            for op in resultado.operacoes:
                self._ensure_ativo(ativos_repo, op.ticker)
                operacao = Operacao(
                    id=str(uuid.uuid4()),
                    portfolio_id=portfolio_id,
                    ticker=op.ticker,
                    tipo=op.tipo,
                    data=op.data,
                    quantidade=op.quantidade,
                    preco_unitario=op.preco_unitario,
                    taxas=Decimal("0"),
                )
                ops_repo.save(operacao)
            for prov in resultado.proventos:
                self._ensure_ativo(ativos_repo, prov.ticker)
                provento = Provento(
                    id=str(uuid.uuid4()),
                    portfolio_id=portfolio_id,
                    ticker=prov.ticker,
                    tipo=prov.tipo,
                    data_pagamento=prov.data,
                    valor_total=prov.valor,
                )
                provs_repo.save(provento)

    @staticmethod
    def _ensure_ativo(ativos_repo, ticker: str) -> None:
        from edinvest.domain.ativo import Ativo, ClasseAtivo
        if ativos_repo.get_by_ticker(ticker) is None:
            ativos_repo.save(Ativo(ticker=ticker, classe=ClasseAtivo.ACAO))

    def _set_status(self, msg: str, error: bool = False) -> None:
        color = "red" if error else "green"
        self.query_one("#lbl-status", Label).update(
            f"[{color}]{msg}[/{color}]"
        )
