# PRD — Edinvest

**Versão:** 0.1  
**Data:** 2026-04-21  
**Autor:** Edmilson Vidal  
**Status:** Rascunho

---

## 1. Visão Geral

Edinvest é um software de uso pessoal com interface de terminal (TUI) para sistematização e acompanhamento de investimentos financeiros. O sistema centraliza múltiplos portfólios em diferentes corretoras, automatiza a importação de dados via notas de corretagem e extratos da B3, calcula métricas de rentabilidade, auxilia no planejamento e rebalanceamento por portfólio, e apura impostos devidos conforme as regras da Receita Federal brasileira.

---

## 2. Problema

O controle manual de investimentos em planilhas Excel apresenta limitações críticas:

- Dados de múltiplas corretoras precisam ser consolidados manualmente
- Cálculo de preço médio e IR é propenso a erros
- Não há visão clara de desbalanceamento em relação às metas de alocação
- Sem comparação automática com benchmarks (IBOV, IPCA)
- Importação de notas de corretagem e extratos B3 é trabalhosa e manual

---

## 3. Usuário

Investidor pessoa física, usuário único, com perfil intermediário a avançado:

- Opera múltiplos portfólios (ex: portfólio pessoal e portfólio de dependente)
- Investe em FIIs, ações, renda fixa e ETFs no mercado nacional
- Pretende expandir para investimentos no exterior no futuro
- Acessa o sistema exclusivamente via computador desktop/laptop

---

## 4. Objetivos e Métricas de Sucesso

| Objetivo | Métrica |
|---|---|
| Eliminar planilha Excel | 100% das operações registradas no sistema |
| Reduzir tempo de apuração de IR | < 10 min/mês vs. manual |
| Visão consolidada em tempo real | Patrimônio e alocação visíveis sem cálculo manual |
| Sugestão de rebalanceamento precisa | Divergência calculada automaticamente por portfólio |

---

## 5. Escopo

### 5.1 Dentro do Escopo (MVP)

- Cadastro e gestão de múltiplos portfólios independentes
- Suporte a ativos nacionais: ações, FIIs, ETFs, Tesouro Direto e renda fixa privada
- Importação de notas de corretagem em PDF (parsers por corretora)
- Importação de extratos da B3 em CSV
- Cotações automáticas via API gratuita (BRAPI ou Yahoo Finance)
- Cálculo de preço médio ponderado por ativo e por portfólio
- Apuração de IR: regras diferenciadas por classe de ativo
- Relatório mensal de vendas e imposto devido (base para emissão de DARF)
- Dashboard por portfólio: patrimônio, alocação real vs. meta, rentabilidade
- Sugestão de rebalanceamento por portfólio
- Comparação de patrimônio total com IBOV
- Comparação de rendimento médio mensal com IPCA
- Armazenamento local em arquivos CSV

### 5.2 Fora do Escopo (MVP) — Desejável para versões futuras

- Investimentos no exterior (BDRs, stocks, REITs, ETFs internacionais)
- Emissão automática de DARF (integração com Receita Federal)
- Aplicativo mobile
- Multi-usuário / compartilhamento
- Sincronização automática com corretoras via Open Finance

---

## 6. Casos de Uso

### UC-01: Cadastrar portfólio
**Ator:** Usuário  
**Pré-condição:** Nenhuma  
**Fluxo:**
1. Usuário cria um novo portfólio com nome e descrição (ex: "Pessoal - Banco A")
2. Define as metas de alocação por classe de ativo (ex: 30% FII, 40% Ações, 20% Renda Fixa, 10% ETF)
3. Sistema valida que o total das metas soma 100%
4. Portfólio é salvo e aparece na lista de portfólios

---

### UC-02: Importar nota de corretagem (PDF)
**Ator:** Usuário  
**Pré-condição:** Portfólio cadastrado; corretora com parser disponível  
**Fluxo:**
1. Usuário seleciona um portfólio e faz upload de um PDF de nota de corretagem
2. Sistema identifica a corretora pelo layout do PDF e aciona o parser correspondente
3. Parser extrai: data, ativo, operação (compra/venda), quantidade, preço unitário, taxas (corretagem, emolumentos, liquidação)
4. Sistema apresenta os dados extraídos para revisão
5. Usuário confirma ou corrige
6. Operações são salvas e preços médios são recalculados

**Fluxo alternativo:**  
- Corretora não possui parser: sistema notifica o usuário e permite entrada manual dos dados

---

### UC-03: Importar extrato da B3 (CSV)
**Ator:** Usuário  
**Pré-condição:** Portfólio cadastrado  
**Fluxo:**
1. Usuário seleciona um portfólio e faz upload de arquivo CSV exportado da B3
2. Sistema identifica o formato (posição, movimentação, proventos) e aciona o parser adequado
3. Dados são extraídos, apresentados para revisão e confirmados pelo usuário
4. Sistema integra os dados ao portfólio

---

### UC-04: Consultar dashboard do portfólio
**Ator:** Usuário  
**Pré-condição:** Portfólio com operações registradas  
**Fluxo:**
1. Usuário acessa um portfólio
2. Sistema exibe:
   - Patrimônio total atual (quantidade × cotação atual)
   - Tabela de ativos: ticker, classe, quantidade, preço médio, cotação atual, variação (%), valor total, peso atual
   - Alocação real por classe vs. meta definida (gráfico + tabela de desvio)
   - Sugestão de rebalanceamento: quais ativos comprar/vender e em qual valor para atingir a meta
   - Rentabilidade total e por período (mensal, anual, desde início)

---

### UC-05: Consultar visão consolidada
**Ator:** Usuário  
**Pré-condição:** Pelo menos um portfólio com operações  
**Fluxo:**
1. Usuário acessa a tela de consolidado
2. Sistema exibe soma de patrimônio de todos os portfólios
3. Gráfico de evolução patrimonial comparado ao IBOV
4. Rendimento médio mensal comparado ao IPCA
5. Distribuição de patrimônio por portfólio e por classe de ativo

---

### UC-06: Apurar imposto de renda mensal
**Ator:** Usuário  
**Pré-condição:** Operações de venda registradas no mês  
**Fluxo:**
1. Usuário seleciona mês/ano de referência e portfólio (ou todos)
2. Sistema lista todas as vendas do período com: ativo, data, quantidade, preço médio de compra, preço de venda, lucro/prejuízo bruto
3. Sistema aplica as regras tributárias vigentes por classe de ativo (ver seção 7)
4. Sistema calcula imposto líquido devido no período, considerando compensação de prejuízos acumulados
5. Sistema gera relatório em PDF/CSV pronto para uso na emissão da DARF

---

### UC-07: Atualizar cotações
**Ator:** Sistema (automático ao abrir) / Usuário (manual)  
**Fluxo:**
1. Sistema consulta API de cotações (BRAPI ou similar) para todos os ativos em carteira
2. Preços atualizados são exibidos nos dashboards
3. Usuário pode forçar atualização manual

---

### UC-08: Adicionar parser de nova corretora
**Ator:** Desenvolvedor  
**Fluxo:**
1. Novo módulo Python implementa a interface `CorretoraPDFParser`
2. Registrado na lista de parsers conhecidos
3. Sistema passa a reconhecer e processar PDFs dessa corretora

---

## 7. Regras de Negócio

### 7.1 Cálculo de Preço Médio
- Preço médio ponderado calculado por ativo, por portfólio
- Fórmula: `PM = (PM_anterior × Qtd_anterior + Preço_compra × Qtd_nova + Taxas) / (Qtd_anterior + Qtd_nova)`
- Vendas não alteram o preço médio — apenas reduzem a quantidade
- Bonificações e desdobramentos ajustam quantidade e preço médio

### 7.2 Tributação de Renda Variável

| Classe | Alíquota | Isenção | Observação |
|---|---|---|---|
| Ações (swing trade) | 15% | Vendas ≤ R$20.000/mês | Isenção se total vendido no mês ≤ R$20k |
| Ações (day trade) | 20% | Nenhuma | Apuração separada |
| FIIs | 20% | Nenhuma | Sempre tributado sobre lucro |
| ETFs de Renda Variável | 15% | Nenhuma | Sem isenção |
| ETFs de Renda Fixa | Tabela regressiva | Nenhuma | Igual renda fixa |
| BDRs | 15% / 20% | Nenhuma | Day/swing trade |

### 7.3 Tributação de Renda Fixa

| Prazo | Alíquota |
|---|---|
| Até 180 dias | 22,5% |
| 181 a 360 dias | 20% |
| 361 a 720 dias | 17,5% |
| Acima de 720 dias | 15% |

### 7.4 Compensação de Prejuízos
- Prejuízos em renda variável podem ser compensados com lucros futuros na mesma categoria
- Day trade e swing trade têm pools de compensação separados
- Prejuízos não compensados acumulam para meses seguintes (sem prazo de expiração)

### 7.5 Proventos
- Dividendos e JCP de ações/FIIs são registrados mas não compõem o preço médio
- JCP tem retenção de 15% na fonte (já retido pela empresa)
- Dividendos de ações brasileiras são isentos de IR para pessoa física

---

## 8. Arquitetura e Stack

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.11+ |
| Interface TUI | `Textual` |
| Renderização de tabelas/cores | `rich` (dependência do Textual) |
| Gráficos no terminal | `rich` sparklines / barras ASCII |
| Armazenamento | Arquivos CSV locais (pasta configurável) |
| Parsing PDF | `pdfplumber` ou `pdfminer.six` |
| Parsing CSV | `pandas` |
| Cotações | BRAPI (`brapi.dev`) ou `yfinance` como fallback |
| Empacotamento | `PyInstaller` (executável standalone) |

### 8.1 Estrutura de Dados (CSV)

```
/data
  portfolios.csv          # cadastro de portfólios
  portfolio_metas.csv     # metas de alocação por portfólio
  ativos.csv              # cadastro de tickers e classes
  operacoes.csv           # histórico de compras e vendas
  proventos.csv           # dividendos, JCP, rendimentos
  cotacoes_cache.csv      # cache de cotações com timestamp
  prejuizos_acumulados.csv # saldo de prejuízos por categoria
```

### 8.2 Arquitetura de Parsers

```
parsers/
  base.py                 # interface CorretoraPDFParser
  corretoras/
    xp.py
    rico.py
    clear.py
    inter.py
    ...
  b3/
    movimentacao.py
    posicao.py
    proventos.py
```

---

## 9. Interface TUI — Telas Principais

A interface é construída com **Textual**, navegável por teclado. Cada tela é um `Screen` independente, com barra de status persistente no rodapé exibindo cotações e hora da última atualização.

### Navegação global
| Tecla | Ação |
|---|---|
| `1` | Home / Consolidado |
| `2`–`9` | Portfólios cadastrados |
| `i` | Importar dados |
| `r` | Apuração de IR |
| `s` | Configurações |
| `u` | Atualizar cotações |
| `q` | Sair |

### Telas

1. **Home / Consolidado** — patrimônio total, distribuição por portfólio e por classe; barra ASCII de evolução patrimonial vs IBOV; rendimento médio mensal vs IPCA
2. **Portfólio** — tabela de ativos (ticker, classe, qtd, preço médio, cotação atual, variação %, valor total, peso real, meta, desvio); barra de alocação real vs meta; lista de sugestões de rebalanceamento
3. **Importar Dados** — seleção de portfólio, tipo (PDF nota / CSV B3) e caminho do arquivo; prévia dos dados extraídos em tabela; confirmação ou edição linha a linha
4. **Imposto de Renda** — seletor de mês/ano e portfólio; tabela de vendas com lucro/prejuízo; resumo de imposto por categoria; exportação do relatório em CSV
5. **Configurações** — gerenciar portfólios e metas de alocação; diretório de dados; corretoras com parsers disponíveis

---

## 10. Fora do Escopo (MVP)

- Integração automática com corretoras (sem screen scraping ou Open Finance)
- Geração de DARF (apenas o relatório com valores)
- Suporte a derivativos (opções, futuros, termo)
- Criptomoedas
- Investimentos no exterior (ações, REITs, ETFs internacionais)
- Backup em nuvem
- Notificações / alertas automáticos

---

## 11. Riscos e Dependências

| Risco | Impacto | Mitigação |
|---|---|---|
| Layout de PDF de corretora muda | Parser quebra | Versionar parsers; entrada manual como fallback |
| API de cotações fora do ar | Dashboard sem preços atualizados | Cache local + fallback para Yahoo Finance |
| Regras tributárias mudam | Cálculos incorretos | Centralizar regras em módulo versionado; documentar fontes legais |
| Crescimento do CSV degradar performance | Lentidão com histórico longo | Avaliar migração para SQLite em versão futura |

---

## 12. Versões Futuras (Backlog)

- **v1.1** — Suporte a investimentos no exterior (USD, cotação do dólar, GCAP)
- **v1.2** — Migração de armazenamento de CSV para SQLite
- **v1.3** — Alertas de rebalanceamento e proventos
- **v2.0** — Interface web local (FastAPI + React) como alternativa desktop
