# Learnings

Registro de tudo que o agente precisou consertar, desfazer ou corrigir (por
exemplo: um fix, um rollback ou uma correção), seja por intervenção humana ou
por conta própria. O objetivo é não repetir o mesmo erro:
leia este arquivo antes de começar qualquer tarefa e acrescente uma entrada
sempre que algo precisar ser corrigido ou desfeito.

## Formato de entrada

Adicione entradas novas no topo da lista, uma por correção:

```
### AAAA-MM-DD — título curto
- **Origem:** humano | agente
- **O que aconteceu:** descrição do erro ou problema
- **Correção:** o que foi feito para resolver
- **Lição:** o que fazer (ou evitar) daqui em diante
```

## Entradas

### 2026-12-12 — AGENTS.md sem descrição do projeto
- **Origem:** humano (revisão do PR 1)
- **O que aconteceu:** o AGENTS.md foi criado só com a linha que manda ler o
  learnings.md, sem explicar ao agente do que se trata o projeto.
- **Correção:** AGENTS.md passou a descrever o Edinvest, o modo de construção
  e as restrições que não se negociam.
- **Lição:** um AGENTS.md precisa dar ao agente o contexto do projeto, não só
  regras de processo.

### 2026-12-12 — Exemplos tratados como lista fechada
- **Origem:** humano (revisão do PR 1)
- **O que aconteceu:** "fix, rollback e correção" eram exemplos, mas o
  learnings.md os transformou num campo "Tipo" com valores fixos.
- **Correção:** o campo "Tipo" foi removido e o cabeçalho passou a citá-los
  como exemplos.
- **Lição:** quando o Edi lista itens, confirmar se são exemplos ou uma lista
  exaustiva antes de transformá-los em regra ou enumeração.
