# Edinvest

Terminal UI para gestão de carteiras de investimentos brasileiros. Controla ações, FIIs, ETFs, renda fixa e Tesouro Direto com cálculo automático de imposto de renda.

## Instalação

### Via binário (sem Python)

Baixe o executável `edinvest` da página de releases e execute diretamente:

```bash
chmod +x edinvest
./edinvest
```

### Via Python

```bash
git clone <repo>
cd edinvest
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
make install
```

## Uso

```bash
make run        # Abre a TUI
make test       # Roda os testes
make lint       # flake8
make fmt        # black
make dist       # Gera dist/edinvest (requer pyinstaller)
```

### Atalhos da TUI

| Tecla | Ação |
|-------|------|
| `1`   | Home / consolidado |
| `2-9` | Portfólios |
| `i`   | Importar nota de corretagem ou extrato B3 |
| `r`   | Apuração de IR |
| `s`   | Configurações |
| `u`   | Atualizar cotações |
| `q`   | Sair |

## Estrutura de `/data`

Por padrão os dados ficam em `./data/` (configurável em `s` → Configurações):

```
data/
├── portfolios.csv        # Portfólios cadastrados
├── portfolio_metas.csv   # Metas de alocação por classe
├── operacoes.csv         # Todas as operações importadas
├── ativos.csv            # Cadastro de ativos (ticker + classe)
├── proventos.csv         # Dividendos, JCP e rendimentos
├── cotacoes_cache.csv    # Cache de cotações (TTL 4h)
└── prejuizos.csv         # Saldo de prejuízos acumulados por categoria
```

## Importação de notas

### Nota de corretagem Itaú (PDF)
1. Pressione `i`
2. Selecione o portfólio
3. Informe o caminho do arquivo `.pdf`
4. Clique em **Carregar prévia** e confira os dados
5. Clique em **Confirmar importação**

### Extrato de movimentação B3 (Excel)
Mesmo fluxo acima, mas com arquivo `.xlsx`. O sistema reconhece automaticamente o formato.

## Adicionando um novo parser de corretora

1. Crie `src/edinvest/parsers/corretoras/<nome>.py` implementando `CorretoraPDFParser`:

```python
from edinvest.parsers.base import CorretoraPDFParser, NotaCorretagem
from pathlib import Path

class MinhaCorretora(CorretoraPDFParser):
    def pode_processar(self, pdf_path: Path) -> bool:
        # retorna True se o PDF é desta corretora
        ...

    def extrair(self, pdf_path: Path) -> NotaCorretagem:
        # extrai dados e retorna NotaCorretagem
        ...
```

2. Registre a classe em `src/edinvest/parsers/corretoras/__init__.py`:

```python
from .minha_corretora import MinhaCorretora
_PARSERS.append(MinhaCorretora())
```

Nenhuma outra alteração é necessária — a tela de importação detecta automaticamente.

## Apuração de IR

A tela `r` calcula o imposto devido mensalmente seguindo as regras vigentes:

| Categoria | Alíquota | Isenção |
|-----------|----------|---------|
| Ações (swing) | 15% | Sim, se vendas ≤ R$20.000/mês |
| FII | 20% | Não |
| ETF RV | 15% | Não |
| BDR | 15% | Não |

Prejuízos são acumulados por categoria e compensados automaticamente nos meses seguintes. O botão **Exportar CSV** gera um arquivo pronto para base do DARF.

## Rebalanceamento

Na tela de portfólio, configure as metas por classe em `s` → Configurações. A seção **Rebalanceamento Sugerido** mostra quanto comprar/vender em cada classe para atingir a alocação alvo.

## Build do executável

```bash
pip install pyinstaller
make dist
# Gera dist/edinvest
```

O spec `edinvest.spec` inclui os assets do Textual necessários para o executável funcionar sem Python instalado.
