# Plano de Execução — Edinvest MVP

## Contexto

Projeto greenfield: existe apenas `prd/PRD.md`, um `.venv` vazio com Python 3.13.5 e o commit inicial. O PRD define um TUI pessoal (Textual) para sistematizar investimentos hoje controlados em Excel, cobrindo portfólios múltiplos, importação de notas/extratos, cálculo de preço médio, apuração de IR brasileiro, dashboards e sugestão de rebalanceamento. O objetivo deste plano é transformar a especificação em 8 fases sequenciais, cada uma entregando valor testável, até um executável standalone via PyInstaller.

## Decisões (fixadas com o usuário)

| Item | Decisão |
|---|---|
| Python | 3.13.5 (já instalado no `.venv`) — satisfaz requisito ≥3.11 do PRD |
| Gestão de dependências | `pip` + `requirements.txt` (+ `requirements-dev.txt`) |
| Lint/format | `black` + `flake8` |
| Testes | `pytest` + `pytest-cov` |
| Idioma da TUI | pt-BR nos labels; identificadores de código em inglês |
| Corretoras com parser de PDF no MVP | **Apenas Itaú** + interface `CorretoraPDFParser` plugável |
| Exportação IR no MVP | **Apenas CSV** (PDF fica para v1.x) |
| Armazenamento | CSVs locais em `./data/` (diretório configurável) |

## Estrutura do projeto

```
edinvest/
├── prd/PRD.md
├── data/                       # criado em runtime; pode ser reconfigurado
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml              # configuração de black, flake8, pytest
├── README.md
├── src/edinvest/
│   ├── __init__.py
│   ├── __main__.py             # entry point: `python -m edinvest`
│   ├── config.py               # Settings (diretório de dados, timezone, etc.)
│   ├── domain/                 # dataclasses/enums puros, sem IO
│   │   ├── portfolio.py        # Portfolio, MetaAlocacao
│   │   ├── ativo.py            # Ativo, ClasseAtivo (Enum: ACAO, FII, ETF, RF, TESOURO…)
│   │   ├── operacao.py         # Operacao, TipoOperacao (COMPRA, VENDA, BONIFICACAO, DESDOBRAMENTO)
│   │   ├── provento.py         # Provento, TipoProvento (DIVIDENDO, JCP, RENDIMENTO)
│   │   └── cotacao.py          # Cotacao
│   ├── storage/
│   │   ├── csv_repo.py         # leitura/escrita genérica de CSV + migração de schema
│   │   ├── portfolios_repo.py
│   │   ├── operacoes_repo.py
│   │   ├── proventos_repo.py
│   │   ├── ativos_repo.py
│   │   ├── cotacoes_cache.py
│   │   └── prejuizos_repo.py
│   ├── services/
│   │   ├── preco_medio.py      # regra 7.1
│   │   ├── rentabilidade.py    # cálculos por período
│   │   ├── rebalanceamento.py  # sugestão compra/venda por meta
│   │   └── consolidacao.py     # visão somada entre portfólios
│   ├── cotacoes/
│   │   ├── base.py             # interface ProviderCotacoes
│   │   ├── brapi.py            # BRAPI (primário)
│   │   ├── yfinance_provider.py # fallback
│   │   └── service.py          # orquestra providers + cache
│   ├── imposto/
│   │   ├── regras.py           # tabelas de alíquota (seção 7.2/7.3) — versionadas
│   │   ├── apuracao.py         # cálculo mensal com compensação de prejuízo
│   │   └── relatorio.py        # exportação CSV
│   ├── parsers/
│   │   ├── base.py             # CorretoraPDFParser, resultado NormalizedOperacoes
│   │   ├── corretoras/
│   │   │   ├── __init__.py     # registry
│   │   │   └── itau.py         # MVP
│   │   └── b3/
│   │       ├── movimentacao.py
│   │       ├── posicao.py
│   │       └── proventos.py
│   ├── tui/
│   │   ├── app.py              # EdinvestApp (Textual App) — keymap global
│   │   ├── widgets/
│   │   │   ├── status_bar.py
│   │   │   ├── tabela_ativos.py
│   │   │   └── barra_alocacao.py
│   │   └── screens/
│   │       ├── home.py
│   │       ├── portfolio.py
│   │       ├── importar.py
│   │       ├── imposto.py
│   │       └── config.py
│   └── utils/
│       ├── moeda.py            # Decimal com quantização BRL
│       └── datas.py
└── tests/
    ├── conftest.py             # fixtures (portfólio-exemplo, CSVs temporários)
    ├── domain/
    ├── storage/
    ├── services/
    ├── cotacoes/
    ├── imposto/
    ├── parsers/
    │   └── fixtures/           # PDFs/CSVs de exemplo (anonimizados)
    └── tui/                    # testes via Textual Pilot
```

Usar **Decimal** (não float) para todos os valores monetários. Usar **datetime.date** para datas de operação.

---

## Fase 1 — Fundação do projeto ✅ CONCLUÍDA

**Objetivo:** repositório executável, com ambiente instalável em 1 comando e CI local (lint + testes) verde.

**Passos:**
1. Criar `pyproject.toml` (metadados, configuração de `black`, `flake8`, `pytest`, `coverage`).
2. Criar `requirements.txt` inicial (vazio — será preenchido nas fases seguintes) e `requirements-dev.txt` com `black`, `flake8`, `pytest`, `pytest-cov`.
3. Estrutura `src/edinvest/` com `__init__.py`, `__main__.py` (stub que imprime "edinvest v0.1").
4. Instalar deps de dev no `.venv` existente: `pip install -r requirements-dev.txt`.
5. Criar `tests/test_smoke.py` com `def test_import(): import edinvest`.
6. Criar `README.md` mínimo com: requisitos, instalação, execução, rodar testes.
7. Criar `.gitignore` (Python padrão + `data/`, `.venv/`, `__pycache__/`).
8. Configurar `Makefile` com alvos: `install`, `lint`, `fmt`, `test`, `run`.

**Entrega:** `make test` passa; `python -m edinvest` roda.

---

## Fase 2 — Domínio e persistência CSV ✅ CONCLUÍDA

**Objetivo:** modelo de domínio puro + camada de persistência CSV idempotente. Sem UI ainda.

**Passos:**
1. Definir enums e dataclasses em `src/edinvest/domain/` (imutáveis via `@dataclass(frozen=True)` onde fizer sentido).
   - `ClasseAtivo`: ACAO, FII, ETF_RV, ETF_RF, TESOURO, RF_PRIVADA
   - `TipoOperacao`: COMPRA, VENDA, BONIFICACAO, DESDOBRAMENTO, GRUPAMENTO
   - `TipoProvento`: DIVIDENDO, JCP, RENDIMENTO
2. Implementar `storage/csv_repo.py` com helper genérico (leitura streaming, escrita atômica via arquivo temporário + rename, detecção de schema pelo header).
3. Repos específicos para cada CSV da seção 8.1 do PRD:
   - `portfolios.csv`, `portfolio_metas.csv`, `ativos.csv`, `operacoes.csv`, `proventos.csv`, `cotacoes_cache.csv`, `prejuizos_acumulados.csv`
4. Regra de negócio no repo de `portfolio_metas`: validação de que a soma das metas = 100% (UC-01 passo 3).
5. Testes: criar/ler/atualizar cada entidade; concorrência simples (dois writes em série); arquivo inexistente → criado com header.

**Entrega:** `pytest tests/storage/` verde; é possível criar um portfólio + metas via script.

---

## Fase 3 — Operações, preço médio e proventos ✅ CONCLUÍDA

**Objetivo:** cálculos fiscais/contábeis corretos para compras, vendas, bonificações e proventos.

**Passos:**
1. `services/preco_medio.py` — implementa regra 7.1 do PRD:
   - Compra: `PM = (PM_ant × Qtd_ant + Preço_compra × Qtd_nova + Taxas) / (Qtd_ant + Qtd_nova)`
   - Venda: só reduz quantidade; calcula lucro/prejuízo realizado = `(Preço_venda - PM) × Qtd_vendida - Taxas_venda`
   - Bonificação: ajusta quantidade sem alterar PM (segundo regra CVM — quando aplicável, manter custo total e diluir PM).
   - Desdobramento/grupamento: ajusta quantidade e PM preservando custo total.
2. `services/rentabilidade.py` — retorno por ativo, por classe, por portfólio, por período.
3. Módulo de eventos corporativos simples (bonificação/desdobramento entram como `Operacao` com tipo próprio).
4. Registro de proventos (regra 7.5: dividendos isentos, JCP com retenção na fonte).
5. Testes com cenários do PRD: compra→compra→venda parcial; venda total; bonificação; desdobramento.

**Entrega:** dada uma sequência de operações, o sistema retorna posição atual, PM e L/P realizado coerentes com planilha manual de referência.

---

## Fase 4 — Cotações (BRAPI + cache + fallback) ✅ CONCLUÍDA

**Objetivo:** atualização automática de cotações com resiliência a falha de API.

**Passos:**
1. `cotacoes/base.py` define `ProviderCotacoes` com `fetch(tickers: list[str]) -> dict[str, Cotacao]`.
2. `cotacoes/brapi.py` — cliente HTTP para `brapi.dev` (lê token opcional de variável de ambiente).
3. `cotacoes/yfinance_provider.py` — fallback usando `yfinance`.
4. `cotacoes/service.py` — orquestra: tenta BRAPI → em erro cai para yfinance → em erro usa último cache válido.
5. `cotacoes_cache.csv` guarda (ticker, preço, timestamp, fonte). TTL configurável (default 15 min).
6. Endpoints específicos: IBOV e IPCA para os gráficos comparativos (UC-05).
7. Dependências adicionadas em `requirements.txt`: `requests`, `yfinance`.
8. Testes: mock de HTTP; cenário de fallback; cenário offline usando só cache.

**Entrega:** `edinvest cotacoes refresh` (comando CLI temporário) atualiza o cache.

---

## Fase 5 — TUI skeleton (Textual) ✅ CONCLUÍDA

**Objetivo:** navegação funcional entre telas com dados já existentes; cada tela ainda pode ser stub, mas o chassi roda.

**Passos:**
1. Adicionar `textual` e `rich` em `requirements.txt`.
2. `tui/app.py` com `EdinvestApp(App)`:
   - Bindings globais: `1` Home, `2`–`9` Portfólio N, `i` Importar, `r` IR, `s` Config, `u` Atualizar cotações, `q` Sair.
   - `StatusBar` no rodapé com última atualização de cotações e hora.
3. Telas (cada uma em arquivo próprio):
   - `home.py` — patrimônio total, distribuição por portfólio e por classe; placeholder do gráfico IBOV/IPCA.
   - `portfolio.py` — tabela de ativos (ticker, classe, qtd, PM, cotação, variação %, valor, peso real, meta, desvio) via `DataTable`; widget `BarraAlocacao` real vs meta.
   - `importar.py` — seletor de portfólio + tipo de arquivo + caminho + prévia + confirmação.
   - `imposto.py` — seletor mês/ano/portfólio + tabela de vendas + resumo de IR + botão exportar CSV.
   - `config.py` — CRUD de portfólios e metas, pasta de dados, parsers disponíveis.
4. `__main__.py` passa a rodar `EdinvestApp.run()`.
5. Testes usando `textual.pilot` para navegação e atalhos globais.

**Entrega:** `python -m edinvest` abre a TUI; dá para navegar entre todas as telas; Home mostra patrimônio real calculado em memória a partir dos CSVs.

---

## Fase 6 — Importadores (B3 CSV + Itaú PDF) ✅ CONCLUÍDA

**Objetivo:** ingestão automatizada de dados reais, com revisão antes de persistir.

**Passos:**
1. `parsers/base.py` define `CorretoraPDFParser` com:
   - `pode_processar(pdf_path: Path) -> bool` (heurística: texto do cabeçalho)
   - `extrair(pdf_path: Path) -> NotaCorretagem` (dataclass com operações + taxas + data)
2. `parsers/corretoras/itau.py` — MVP: usa `pdfplumber` para extrair texto; regex para data do pregão, ticker, Q/C, quantidade, preço, taxas (corretagem, emolumentos, liquidação, taxa B3). Testes com PDFs de exemplo anonimizados em `tests/parsers/fixtures/`.
3. `parsers/corretoras/__init__.py` — registry que itera parsers instalados e seleciona pelo `pode_processar`.
4. `parsers/b3/` — três parsers para os CSVs oficiais da B3:
   - `movimentacao.py` (compras/vendas/eventos)
   - `posicao.py` (snapshot da carteira)
   - `proventos.py` (rendimentos recebidos)
5. Dependências: `pdfplumber`, `pandas`.
6. Tela `importar.py` integrada: upload → detecção → prévia em `DataTable` editável → confirma → persiste via repos.
7. Fluxo alternativo (UC-02): quando nenhum parser reconhece o PDF, abrir formulário manual pré-preenchido com o texto extraído.
8. Testes de integração: importar fixture → ler CSVs → conferir operações.

**Entrega:** usuário importa nota Itaú real e extrato B3; operações aparecem no portfólio com preços médios calculados.

---

## Fase 7 — Imposto de Renda ✅ CONCLUÍDA

**Objetivo:** apuração mensal fiel às regras 7.2–7.5 do PRD, com relatório CSV pronto para base de DARF.

**Passos:**
1. `imposto/regras.py` — tabelas versionadas (constantes com data de vigência) para:
   - Ações swing: 15%, isenção ≤ R$20k/mês em vendas
   - Ações day trade: 20% (sem isenção)
   - FII: 20%
   - ETF RV: 15%
   - ETF RF / RF privada / Tesouro: tabela regressiva (22,5% / 20% / 17,5% / 15% conforme prazo)
   - BDR: 15%/20%
2. `imposto/apuracao.py`:
   - Agrega vendas do mês por categoria tributária.
   - Aplica alíquota correta por ativo.
   - Aplica isenção de R$20k em ações swing trade.
   - Consome e atualiza `prejuizos_acumulados.csv` (pools separados: swing, day, FII, RF).
   - Retorna `ApuracaoMensal` com imposto devido por categoria.
3. `imposto/relatorio.py` — gera CSV com: data, ativo, classe, qtd, PM, preço venda, lucro bruto, alíquota aplicada, IR devido, prejuízo usado.
4. Tela `imposto.py` integrada: seleciona mês/portfólio → lista vendas → mostra cálculo → exporta CSV.
5. Testes com cenários reais documentados (um caso por regra tributária + compensação de prejuízos).

**Entrega:** dado um conjunto de vendas do mês, o CSV gerado tem os mesmos valores que uma apuração manual de referência.

---

## Fase 8 — Rebalanceamento, comparativos e packaging ✅ CONCLUÍDA

**Objetivo:** fechar o MVP com dashboards completos e executável distribuível.

**Passos:**
1. `services/rebalanceamento.py` — dado patrimônio atual, alocação real por classe e metas, calcula quanto comprar/vender por classe; sugere quais ativos dentro da classe priorizar (menor peso relativo).
2. `services/consolidacao.py` — soma de patrimônio entre portfólios; série histórica diária (derivada do histórico de cotações em cache + operações).
3. Gráficos ASCII na Home usando `rich`:
   - Sparkline de evolução patrimonial vs IBOV (mesmo período, base 100).
   - Barras mensais de rendimento vs IPCA.
4. Ligar sugestões de rebalanceamento na tela `portfolio.py`.
5. Packaging com PyInstaller:
   - Spec file que empacota templates/assets do Textual.
   - Build target no `Makefile`: `make dist` → `dist/edinvest`.
   - Documentar no README.
6. README final com: instalação do binário, estrutura de `/data`, como adicionar parser novo.

**Entrega:** binário único `dist/edinvest` que roda sem Python instalado e cobre todo o escopo MVP do PRD.

---

## Arquivos críticos a serem criados/modificados

| Caminho | Quando | Propósito |
|---|---|---|
| `pyproject.toml` | Fase 1 | Configuração de toolchain |
| `requirements.txt`, `requirements-dev.txt` | Fase 1 (atualizado em todas) | Dependências |
| `src/edinvest/domain/*.py` | Fase 2 | Modelo de domínio |
| `src/edinvest/storage/*.py` | Fase 2 | Persistência CSV |
| `src/edinvest/services/preco_medio.py` | Fase 3 | Regra 7.1 |
| `src/edinvest/cotacoes/service.py` | Fase 4 | BRAPI + fallback |
| `src/edinvest/tui/app.py` | Fase 5 | Chassi Textual |
| `src/edinvest/parsers/corretoras/itau.py` | Fase 6 | Parser MVP |
| `src/edinvest/imposto/apuracao.py` | Fase 7 | Cálculo IR |
| `src/edinvest/services/rebalanceamento.py` | Fase 8 | Sugestões |
| Spec PyInstaller | Fase 8 | Build final |

## Verificação (como testar cada fase end-to-end)

- **Fase 1:** `make install && make test && python -m edinvest` — imprime versão.
- **Fase 2:** script `tests/manual/cria_portfolio_exemplo.py` cria portfólio em `./data/` e lê de volta.
- **Fase 3:** `pytest tests/services/test_preco_medio.py` cobre 6 cenários (duas compras, venda parcial, venda total, bonificação, desdobramento).
- **Fase 4:** `python -m edinvest cotacoes refresh` e inspecionar `data/cotacoes_cache.csv`; desligar internet e confirmar que o cache é usado.
- **Fase 5:** abrir a TUI, navegar pelas teclas 1–9, `i`, `r`, `s`, `u`, `q`.
- **Fase 6:** importar uma nota Itaú real e um extrato B3; conferir operações salvas.
- **Fase 7:** rodar apuração de um mês com venda de FII e de ação abaixo/acima de R$20k; comparar CSV com cálculo manual.
- **Fase 8:** `make dist && ./dist/edinvest` em máquina sem Python global.

## Dependências finais esperadas em `requirements.txt`

```
textual
rich
pdfplumber
pandas
requests
yfinance
```

Dev:
```
black
flake8
pytest
pytest-cov
pyinstaller
```

## Riscos explicitamente não endereçados no MVP (do PRD §11)

- Mudanças legais nas alíquotas: mitigadas parcialmente pelo `regras.py` centralizado e versionado.
- Quebra de layout do PDF Itaú: parser tem fallback para entrada manual (UC-02 fluxo alternativo).
- BRAPI fora do ar: coberto pelo fallback yfinance + cache.
- Performance dos CSVs com histórico longo: aceito como dívida técnica; a migração para SQLite está em §12 (v1.2).
