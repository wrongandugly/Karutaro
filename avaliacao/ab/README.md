# Experimento A/B — contexto Places × contexto Againdex (INTERNO)

Teste da **condição falseável nº 2** do estudo de mercado da
Againdex: responder com o banco verificado erra menos do que
responder com a ficha do lugar no Places? Desenho: **o mesmo
modelo, a mesma pergunta, três braços** — só o contexto muda.

| Braço | Contexto que o modelo vê |
|---|---|
| 0 (controle) | nenhum — o prompt original do avaliador; respostas da corrida existente são reaproveitadas quando modelo e pergunta coincidem |
| P (Places) | só a ficha do lugar no Places (nome, endereço, tipos, horários, faixa de preço, avaliação, fechamento) |
| A (Againdex) | só o nosso fato verificado (veredito + citação + fonte + data de verificação) |

O gabarito **nunca** entra em prompt nenhum — os contextos são
montados de campos declarados e o julgamento é o
`corretor.py` da casa, determinístico: veredito inventado
sobre NÃO DIZ = **alucinação**; política errada = **erro**;
NAO_DIZ quando o contexto não traz a informação = **abstenção
honesta** (não é erro).

## A amostra (`amostra.json`)

40 perguntas do benchmark Japan Ground Truth v1, seleção
determinística por `pergunta_id` (sha1 da pergunta):

- **Política (30)** — `politica_local` (20) + `nao_diz` (10),
  temas pet/pernoite/criança/tatuagem por palavra-chave na
  pergunta: o território onde o Places **não tem campo**.
- **Controle (10)** — `fato_estacao` com critério de
  serviço/horário/presença (funcionamento, horário, fechamento,
  banho no local): onde uma ficha de Places costuma ser forte.
  Justiça metodológica: o teste também mede onde o Places ganha.

Entra quem tem ficha confirmada no Places; quem não tem é
listado em `nao_encontrados` e substituído pelo próximo da
fila. O critério completo está gravado dentro de
`amostra.json`.

## O fixture (`fixture-places.json`) — retrato único, com data

Buscado **uma vez** em 2026-12-03 pelo conector Places do
ambiente (local-search + `places details --summary`), via
`monta_fixture.py`. Casamento lugar↔ficha: por nome-núcleo;
casamento aproximado (1º resultado) só entra com **adjudicação
humana registrada** no próprio `monta_fixture.py` (mesmo lugar
ou sub-local dele = confirmada; lugar diferente ou incerto =
rejeitada = não encontrado).

⚠️ **Conteúdo do Places não é republicável.** Este fixture é
insumo interno do experimento: os resultados publicados são
**só placares**. **Apagar `fixture-places.json` após a
análise** (o RELATORIO guarda data da busca, fonte e o hash do
retrato; o fixture se regenera rodando `monta_fixture.py`).

## Como rodar

- **Agenda**: domingo às 02:00 JST (antes da prova principal
  das 03:00) o workflow `karutaro-avaliacao-ab` roda sozinho.
  A agenda entrou em 2026-12-03, depois de duas tentativas no
  dia abortarem por 429 — ver `RELATORIO.md`.
- **Push** que toque `avaliacao/ab/rodar-ab.json` (ou
  `workflow_dispatch`) dispara fora da agenda: testes
  offline → corrida → commit dos resultados em
  `avaliacao/ab/resultados/`.
- Um modelo só: smoke nos candidatos da casa
  (`executor.CANDIDATOS`), o primeiro que responde roda os
  três braços. Tetos/pausas do avaliador; primeiro 429 =
  corrida parcial declarada. Cota gratuita compartilhada com
  os olhos das caças — a corrida é pequena (~120 chamadas).

## Arquivos

- `executor_ab.py` — a corrida dos três braços + placar.
- `teste_ab.py` — testes offline (vazamento de gabarito,
  lista branca da ficha, desfechos, placar).
- `monta_fixture.py` — como o retrato do Places foi montado
  (roda local, no ambiente do Jarbas; nunca no Actions).
- `amostra.json` — a amostra declarada.
- `fixture-places.json` — o retrato (apagar pós-análise).
- `resultados/` — um JSON por corrida, com respostas cruas.
- `RELATORIO.md` — placares e veredito da análise.
