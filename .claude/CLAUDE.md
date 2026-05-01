# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Edinvest** is a personal finance TUI (Terminal User Interface) application for managing Brazilian investment portfolios. It targets a single user tracking stocks, FIIs, ETFs, fixed income, and Tesouro Direto across multiple brokers, with built-in Brazilian income tax calculation.

Stack: Python 3.13.5, Textual (TUI), Rich, pdfplumber, pandas, yfinance. The UI labels are in **pt-BR**; code identifiers are in **English**.

## Development Commands

```bash
# Setup
pip install -r requirements-dev.txt

# Daily
make run      # python -m edinvest
make test     # pytest
make lint     # flake8
make fmt      # black

# Build
make dist     # PyInstaller standalone executable
```

Run a single test: `pytest tests/path/to/test_file.py::test_name`

## Architecture

The app is layered — data flows from parsers → domain → storage → services → TUI screens.

```
src/edinvest/
├── __main__.py          # Entry point
├── config.py            # Settings (data dir, timezone)
├── domain/              # Pure dataclasses/enums, no I/O
├── storage/             # CSV persistence (one repo per domain entity)
├── services/            # Business logic (preco_medio, rentabilidade, imposto)
├── cotacoes/            # Quote providers (BRAPI primary, yfinance fallback)
├── parsers/             # PDF/CSV importers; registry pattern for brokers
│   ├── corretoras/      # One file per broker (itau.py = MVP)
│   └── b3/              # B3 exchange extract parsers
└── tui/                 # Textual screens and widgets
    ├── app.py           # EdinvestApp, global keybindings
    └── screens/         # home, portfolio, importar, imposto, config
```

**Data storage:** Local CSV files in `./data/` (configurable).

**Key domain types:**
- `ClasseAtivo`: ACAO, FII, ETF_RV, ETF_RF, TESOURO, RF_PRIVADA, BDR
- `TipoOperacao`: COMPRA, VENDA, BONIFICACAO, DESDOBRAMENTO, GRUPAMENTO
- `TipoProvento`: DIVIDENDO, JCP, RENDIMENTO

**Always use `Decimal` for money values, never `float`.**
**Always use `datetime.date` for operation dates.**

## Key Design Decisions

- **Parser registry pattern** — new brokers are added by registering a class that implements `CorretoraPDFParser`; no changes needed to the import screen.
- **Tax calculation** — monthly apuration in `imposto/apuracao.py` with carry-forward of losses (`prejuizos_repo.py`). Tax rules are versioned in `imposto/regras.py` to handle legislative changes.
- **Quote providers** — `cotacoes/service.py` orchestrates BRAPI + yfinance with a local cache; business logic only calls `service.py`, never providers directly.
- **Weighted average cost** — implemented in `services/preco_medio.py` per Rule 7.1 of the PRD; bonificação, desdobramento, and grupamento all adjust cost basis.

## TUI Global Keybindings

`1` Home/consolidado · `2-9` Portfolios · `i` Import · `r` Imposto · `s` Configurações · `u` Refresh quotes · `q` Quit

## Implementation Roadmap

Detailed 8-phase plan in `PLAN.md`. Phase 1 (project foundation) has not started — no source code exists yet. Start there before implementing any features. Each phase has entry/exit criteria and an end-to-end verification procedure in `PLAN.md`.

Full product requirements (use cases, business rules, screen specs) are in `prd/PRD.md`.

## Sample Data

`examples/notas-corretagem/itau/` — sample Itaú broker PDFs for parser development.  
`examples/rendimentos/b3/` — sample B3 extract Excel files.

## Testing Conventions

### TDD Workflow
- Always write failling tests BEFORE implementation
- Use AAA pattern: Arrange-Act-Assert
- One assertion per test when possible
- Test names describe behavior: "should_return_empty_whrn_no_items"

### Test-First Rules
- When I ask for a feature, write tests first
- Tests should FAIL initially (no implementation exists)
- Only after tests are written, implement minimal code to pass
