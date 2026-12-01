# A pilha das difíceis — sistema ESTACIONA E SEGUE

Aprovado pelo Fabricio em 2026-12-01 ("Faça então, acho que
ficaremos mais ágeis"). Desenho do Jarbas, sobre a ideia dele.

## O problema

Uma estação difícil comia o turno inteiro: o robô moía nela
(site fora do ar, PDF ilegível, informação em anexo, olhos
divergindo) enquanto estações fáceis ficavam sem leitura.

## A regra

Cada estação tem **orçamento de chamadas de olho** na leitura
funda: **12** na passada normal (uma leitura funda típica usa
5–6 — o dobro, generoso de propósito) e **24** na passada de
refazer. Ajustável por ambiente (`DIFICEIS_ORCAMENTO`,
`DIFICEIS_ORCAMENTO_REFAZ`).

Estourou o orçamento **sem completar a leitura** → o robô
**estaciona** a estação na pilha (`dificeis.json`) com o motivo,
e **segue pra próxima**. O que já foi lido fica na biblioteca
(entrega parcial, como sempre).

## A distinção que NÃO se quebra

- **NÃO DIZ é veredito completo.** A página oficial foi lida e
  não diz. Leitura concluída **NUNCA** é estacionada — nem a
  leitura em que TODAS as respostas são NÃO DIZ.
- **Estacionar é só pra "não consegui LER"**: leitura que não
  completou (sem lugares lidos, erro, parcial, orçamento).
- **Cota do olho esgotada também NÃO estaciona**: é problema da
  frota, não da estação — o próximo turno tenta de novo.

## Motivos (códigos de `dificeis.json`)

| Código | Significa |
|---|---|
| `SITE_FORA` | site oficial inacessível/fora do ar, ou a página do cadastro caiu |
| `PDF_ILEGIVEL` | a informação mora num PDF que não deu pra ler |
| `ANEXO` | a informação mora num anexo/subpágina que a leitura perseguiu e não capturou |
| `DIVERGENCIA` | os olhos (ou olho × parser/molde) divergiram nesta estação |
| `TEMPO` | o orçamento de chamadas de olho estourou |
| `OUTRO` | outro motivo — a nota diz qual |

## A conta do turno

No fim de cada turno de caça, o robô grava em
`dificeis-resumo.json` (e escreve no log da corrida):
**lidas OK · NÃO DIZ concluídas · estacionadas (por motivo) ·
tamanho da pilha**. É o número que o Fabricio pediu pra ver.

## A passada de refazer

`refaz-dificeis.yml` — domingo 20:00 JST + push em
`dificeis.json` + manual. Processa **só a pilha**, na ordem
dela, com orçamento **24** e o livro de lições aplicado (o
hunter já injeta `licoes/ativas.md` no olho). Quem completa
sai da pilha; quem continua difícil fica com `tentativas + 1`
e o motivo atualizado.

## No diretório

Estação estacionada aparece como **LEITURA PENDENTE**
(`montagem.py` lê `dificeis.json`): com ficha antiga, a ficha
ganha a marca e os vereditos antigos seguem; sem ficha, nasce
a ficha mínima pendente — **nenhum veredito inventado, nunca
NÃO DIZ fingido**.

## Peças

- `dificeis.py` — a pilha, a classificação, a conta (puro, testado)
- `hunter.py` — orçamento na `hunt_fact`, `_dificeis_sync` no
  `main`, filtro `DIFICEIS_REFAZ`, conta do turno
- `montagem.py` — o estado pendente na ficha e na página
- `test_dificeis.py` — a suíte do sistema
