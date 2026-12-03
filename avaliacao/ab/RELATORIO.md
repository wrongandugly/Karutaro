# RELATORIO — Experimento A/B: contexto Places × contexto Againdex (INTERNO)

**Status em 2026-12-03: corrida válida AGENDADA — placar final
ainda não existe.** O experimento está montado e testado; as
duas tentativas de corrida no dia abortaram por cota gratuita
(429) antes de completar a amostra, e a corrida válida ficou
agendada para **domingo às 02:00 JST** no workflow
`karutaro-avaliacao-ab` (janela morta, antes da prova
principal, ordem cheia de provedores). Este relatório registra
o desenho executado, a amostra, o retrato do Places e as
tentativas — e será completado com os placares quando a
corrida agendada terminar. **Não publicar sem decisão do
Fabricio.**

## A pergunta

Condição falseável nº 2 do estudo de mercado: com o **mesmo
modelo** e a **mesma pergunta**, responder vendo o nosso fato
verificado (braço A) erra menos do que responder vendo a ficha
do lugar no Places (braço P)? O braço 0 (sem contexto) é o
controle. Julgamento: o corretor determinístico da casa —
veredito inventado sobre NÃO DIZ = **alucinação**, política
errada = **erro**, NAO_DIZ quando o contexto não traz a
informação = **abstenção honesta** (não é erro). O gabarito
nunca entra em prompt nenhum (provado em `teste_ab.py`).

## A amostra (declarada, determinística)

40 perguntas do benchmark Japan Ground Truth v1, por
`pergunta_id` (sha1), com o critério completo gravado em
`amostra.json`:

- **Política — 30**: `politica_local` 20 + `nao_diz` 10.
  Temas que entraram: **pet 17, pernoite 13**. Tatuagem e
  criança **não entraram**: o benchmark v1 inteiro só tem 3
  perguntas nesses dois temas e nenhuma passou pelo funil
  (ordem determinística + ficha confirmada) — limite da
  amostra, declarado.
- **Controle — 10**: `fato_estacao` de serviço/horário
  (funcionamento/horário 6, fechamento 3, banho no local 1) —
  onde a ficha do Places costuma ser forte.

## O retrato do Places (fixture)

- Buscado **uma vez, em 2026-12-03**, pelo conector Places do
  ambiente (local-search + `places details --summary`), via
  `monta_fixture.py`. Hash do arquivo: `838d8484f3c1277a`.
- **40 fichas** (36 lugares únicos; duas perguntas dividem o
  mesmo lugar em dois casos). Casamento lugar↔ficha: por
  nome **25**; aproximado **confirmado por adjudicação
  humana registrada** 15 (mesmo lugar ou sub-local dele —
  ex.: o restaurante ou a fonte termal da própria estação).
- **15 candidatos não entraram**: sem resultado no Places ou
  com casamento rejeitado na adjudicação (o 1º resultado era
  outro lugar — ex.: uma clínica, outra estação); todos
  listados em `amostra.json` e substituídos pelo próximo da
  fila. Cobertura do Places sobre esta amostra: 40 de 55
  candidatos tentados (73%).
- Campos por construção: nome, endereço, tipos, horários,
  faixa de preço, avaliação, fechamento — **nenhum campo de
  política** (a ficha simplesmente não tem onde tatuagem,
  pet ou pernoite morariam). Das 40 fichas: 29 têm horários,
  16 têm faixa de preço, 9 têm avaliação.
- O fixture **fica no repo até a análise final** (a corrida
  agendada precisa dele) e será **apagado** no fechamento —
  conteúdo do Places não é republicável; o que se publica é
  só placar.

## As tentativas de 2026-12-03 (as duas parciais, declaradas)

| Corrida | Modelo (smoke) | Chamadas | Desfecho |
|---|---|---|---|
| `ab-20261203-131552` | groq/openai/gpt-oss-120b | 9 | **parcial — 429** (limite de tokens/minuto do Groq, com a cota do dia já gasta pelas caças) |
| `ab-20261203-131741` | gemini/gemini-3.1-flash-lite | 2 | **parcial — 429** (cota diária gratuita do Gemini excedida) |

Os outros dois provedores não completam esta corrida por
desenho: OpenRouter e Cloudflare têm teto de 40 chamadas por
corrida (proteção da cota compartilhada com os olhos) e a
corrida precisa de ~115. Forçar = brigar com a caça, cuja
prioridade é regra da casa. **Os registros brutos das
tentativas (3 perguntas executadas na 1ª) não são placar** —
ficam em `resultados/` como histórico, sem conclusão.

## O que falta

1. A corrida agendada de domingo 02:00 JST completar os três
   braços nas 40 perguntas (ordem cheia: o smoke escolhe o
   modelo; braço 0 reaproveita a corrida existente quando o
   modelo coincide).
2. Este relatório ganhar a tabela de placares (acerto · erro
   · alucinação · abstenção, por braço × categoria) e o
   veredito — inclusive se o Places ganhar nas de controle.
3. Apagar `fixture-places.json` no commit de fechamento.

## Limites (valem também para a corrida agendada)

- **Um modelo só** por corrida (o que o smoke aprovar no
  dia) — o placar é daquele modelo, não de "as IAs".
- **Amostra de 40** perguntas de um benchmark de 249, com o
  viés declarado acima (pet/pernoite dominam; tatuagem e
  criança fora).
- **Retrato do Places de um dia só** (2026-12-03): ficha de
  lugar muda; o experimento compara contextos, não cadastros
  eternos.
- Parte das fichas é de **sub-local** da estação (restaurante,
  loja, fonte termal do próprio complexo) — é a ficha que o
  Places oferece para esses lugares, e isso faz parte do que
  está sendo medido.
