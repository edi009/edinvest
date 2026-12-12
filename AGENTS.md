# AGENTS.md

Sempre leia o arquivo learnings.md

## O projeto

Edinvest é um sistema de uso pessoal para acompanhar investimentos de um único
investidor pessoa física, espalhados por várias corretoras e organizados em
vários portfólios (que podem pertencer a CPFs diferentes). Ele substitui uma
planilha Excel mantida à mão.

O sistema:

- importa notas de corretagem em PDF (uma corretora por vez) e extratos da B3;
- aceita entrada manual, edição e exclusão de operações, eventos corporativos,
  transferências de custódia e proventos;
- calcula preço médio em dois livros: fiscal (por CPF e ativo) e de gestão (por
  portfólio e ativo);
- apura o imposto de renda mensal por CPF (operações comuns, day trade e FII),
  com compensação de prejuízos, IR retido na fonte e DARF mínimo;
- mostra patrimônio, alocação contra a meta, desvios e rentabilidade de cada
  portfólio e da visão consolidada, comparando com IBOV e IPCA.

Classes de ativo no MVP: ações, FIIs, ETFs de renda variável, BDRs negociados
na B3 e Tesouro Direto. Renda fixa privada, exterior, derivativos e cripto
ficam fora.

## Como o projeto é construído

O Edinvest é uma *dark factory*: agentes escrevem, testam e verificam o código;
o Edi escreve a intenção, aprova especificações e cenários Gherkin e testa o
produto manualmente. Ninguém revisa o código linha a linha, então a confiança
vem das verificações automáticas.

## Restrições que não se negociam

- **Stack:** backend em Python 3.11+; frontend em TypeScript estrito, num
  framework popular. Roda localmente e é usado pelo browser.
- **Rede:** o servidor só é acessível pela própria máquina (`127.0.0.1` por
  padrão; num container, porta publicada só no loopback do host).
- **Dinheiro:** valores monetários e quantidades nunca usam ponto flutuante
  binário (`Decimal` no Python). Nenhum cálculo de dinheiro no frontend. Na
  API, dinheiro trafega como texto decimal (`"1234.56"`).
- **Lógica fiscal pura:** testável sem disco, rede ou relógio.
- **Dados do usuário:** texto plano, um registro por linha, editável à mão,
  num repositório git próprio e separado do código. Cada alteração feita pelo
  sistema gera um commit descritivo; gravação atômica; versão de esquema nos
  dados; validação completa ao abrir.
- **Dados reais nunca entram neste repositório.** Testes usam só dados
  sintéticos.
- **Verificações:** é proibido silenciar verificações (`noqa`, `type: ignore`,
  `@ts-ignore`, `eslint-disable`, `pragma: no cover` e similares). Arquivos
  `.feature`, configurações das ferramentas de verificação e a lista de
  dependências aprovadas só mudam com aprovação do Edi. Nenhuma tarefa está
  concluída com a verificação completa falhando.
- **Fontes externas:** gratuitas e sem chave paga; falha de uma fonte não pode
  impedir o uso com dados em cache.

## Idioma

A interface e a documentação são em português do Brasil. Identificadores de
código podem ser em inglês.
