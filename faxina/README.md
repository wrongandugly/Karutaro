# FAXINA — o robô de limpeza e manutenção da frota

Família criada por ordem do Fabricio em **2026-12-03**: em vez de
despachar uma limpeza por vez, a frota ganha um robô próprio de
manutenção, com ronda fixa e agenda própria. Determinístico —
**zero olho, zero LLM**, biblioteca padrão apenas.

## A REGRA DE OURO

**O faxineiro NUNCA apaga nada.** Não há nenhuma primitiva de
remoção no código (provado em teste, no fonte e no comportamento).
Toda ação dele é uma de três:

1. **Quarentena marcada** — o item suspeito entra em
   `faxina/quarentena.json` com motivo e data. O fato de origem
   **não** é alterado; quem corrige é a releitura.
2. **Fila** — pedido de releitura em `faxina/fila-releitura.json`.
3. **Relatório** — `faxina/RELATORIO.md`, regenerado a cada ronda.

Entrada resolvida não some: muda de estado para `resolvido`, com
data. **Deleção é decisão humana**, fora do alcance deste robô.

## A ronda (checklist fixo)

| # | Item | O que faz | Saída |
|---|---|---|---|
| 1 | Texto quebrado | varre as citações guardadas (dataset, benchmark, amostra, `facts.json`, fichas das ondas, fatos de procedimentos) atrás de mojibake — regras de alta precisão: japonês/português legítimos nunca disparam | quarentena + fila (origem `mojibake`) |
| 2 | Órfãos | lê `dados/torre.json` (a lista da torre de controle) e publica os órfãos com idade medida pelo histórico do faxineiro | relatório + `registro.json` |
| 3 | Impacto com leitor | consome `dados/relatorio-impacto.json`: cada sinal de mudança vira pedido de releitura dos lugares afetados | fila (origem `impacto`) — o relatório de impacto ganha um consumidor com trabalho e deixa de ser órfão na prática |
| 4 | Conferência de contas | recalcula os totais do diretório das fichas (`diretorio/wave-*.json`), por caminho independente do montador, e compara com `diretorio/resumo.json` | divergência apontada com os dois números — nunca corrigida à força |
| 5 | Pilha velha + duplicatas | idade dos estacionados (`dificeis.json`, `procedimentos/estacionados.json`); acima de 7 dias = atenção. Duplicatas do dataset pela chave `(fato, url)` do empacotador | relatório |

**A fila não é consumida automaticamente pelas ondas** (o caminho
menos invasivo, declarado): `faxina/fila-releitura.json` é a lista
publicada; quem enfileira os pedidos nas ondas é o Jarbas.

**Registro de mantidos:** a ronda lê `dados/mantidos.json` — os
lugares mantidos por decisão registrada do Fabricio (critério
destino, 2026-12-03). Lugar mantido **não** entra em lista de
candidatos a aposentadoria nem de órfãos de coleção: no relatório
ele aparece como "mantido por decisão", não como achado de
coleção. A decisão trava a candidatura, não o achado de
qualidade — uma citação quebrada num lugar mantido continua
indo pra quarentena e pra fila, como qualquer outra.

## A agenda — a cada 2 dias

Escolha do Fabricio: ronda **a cada 2 dias** (não semanal).
Mecanismo no GitHub Actions: `cron: '0 0 */2 * *'` — 00:00 UTC =
**09:00 JST**, nos dias ímpares do mês (1, 3, 5, …, 31).

Efeito prático, declarado: são ~15–16 rondas por mês, com
intervalo de **1 a 2 dias** entre elas — nunca mais que 2 dias
(o único encurtamento é na virada de mês de 31 dias: dia 31 e
dia 1 rodam em dias seguidos). Além da agenda, a ronda roda por
push que toque no código da família (`faxina/**/*.py`) e por
`workflow_dispatch`.

## Arquivos da família

- `faxina.py` — o robô (a ronda inteira).
- `teste_faxina.py` — os testes (regra de ouro no código e no
  comportamento, mojibake sem falso positivo, impacto→fila,
  contas, órfãos, pilha e duplicatas).
- `RELATORIO.md` — o relatório da última ronda (gerado).
- `fila-releitura.json` — a fila acumulada, com estados (gerado).
- `quarentena.json` — as citações suspeitas, com estados (gerado).
- `registro.json` — histórico das rondas e dos órfãos (gerado).

## Limites declarados

- A conferência de contas compara os campos `montadas` e
  `por_pref` (os que as fichas sustentam); os demais campos do
  resumo (relatos, prioridades) dependem de fontes fora das
  fichas e ficam fora desta ronda.
- Estacionados de procedimentos não têm data gravada — a idade
  deles é declarada **não calculável**, nunca estimada.
- O faxineiro não corrige fato, resumo nem ficha: ele aponta,
  enfileira e marca. Correção é releitura (frota) ou decisão
  (humano).
