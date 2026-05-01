# Edinvest

TUI pessoal para gestão de investimentos brasileiros — ações, FIIs, ETFs, renda fixa e Tesouro Direto, com cálculo de IR.

## Requisitos

- Python 3.11+

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
make install
```

## Execução

```bash
make run
# ou diretamente:
python -m edinvest
```

## Testes

```bash
make test
```

## Lint e formatação

```bash
make lint   # flake8
make fmt    # black
```
