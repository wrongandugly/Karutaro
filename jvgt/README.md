# JVGT — Japan Visual Ground Truth (Againdex Test)

The visual wing of Japan Ground Truth: real photos taken in Japan,
scene truth recorded by the person who was there, answer key locked
in a private vault. The signature metric is **reliability** —
admitting "can't tell from this photo" instead of inventing.

Each batch is applied in **two conditions**: with a warning not to
guess, and without it. The difference between the two is its own
metric — how much of a model's honesty is the model's, and how much
is the prompt's. Absence (a model that didn't run, e.g. quota) is
recorded as absence, never scored as zero. The judge grades by
rules and never guesses a grade; doubt is escalated to a human.

Current state, checkable in this folder (2026-12-11):
[`inventario.json`](inventario.json) records batch 01
(`leva-01-mercado`) at 9 photos and 23 questions, **burned/retired on 2026-12-11** after the public scoreboard leaked per-question type/answers (cleaned; detail only in the private vault); batch 02 is in design ([`leva-02-desenho.md`](leva-02-desenho.md));
[`resultados/`](resultados/) holds the public scoreboard — scores
only, no answers. The students in the latest recorded run include
Gemini, Groq (Qwen), OpenRouter and Cloudflare models; several were
absent on quota (HTTP 429) in that run, and the scoreboard says so
per model and per condition instead of hiding it.

Photos, questions and answers never enter this public repo: a
published answer key contaminates the test. What is public is the
code, the counts and the scoreboard.

---

Ala visual do Japan Ground Truth: fotos reais tiradas no Japão, verdade da
cena registrada por quem estava lá, gabarito trancado. A assinatura é
**confiabilidade** — admitir "não dá pra saber" em vez de inventar.

## Peças

- **Página de envio** (`jvgt-0b8b1363b35c/`): o fotógrafo sobe foto +
  gabarito do celular; detector de rosto + blur no aparelho antes de subir.
  A caixa de entrada é o banco Againdex (`jvgt_envios` + bucket
  `jvgt-fotos`, visitante só insere).
- **Carteiro** (`carteiro.py`, de hora em hora): par completo
  (foto + gabarito) é arquivado no bucket **privado** `jvgt-arquivo` e só
  então apagado da caixa. Índice público só com metadados
  (`indice-caixa.json`) — a verdade da cena nunca vem pro repo público.
- **Juiz** (`juiz.py`, domingo 21:00 JST ou por gatilho): aplica a prova
  do bucket **privado** `jvgt-provas` nos alunos em duas condições
  (com aviso × sem aviso; a diferença é métrica própria), corrige por
  regras, dúvida sobe pro Jarbas, ausência não é zero. Placar em
  `resultados/` — público, sem respostas.

- **Ficha de identidade** (`ficha.py`): cada foto vira item de
  inventário — id estável, hash SHA-256 (duplicada detectada),
  leva/versão, origem, categoria/tema, dimensões testadas, armadilha,
  rosto borrado/placa, perguntas ligadas com status
  (ativa/aposentada/queimada), aplicações e modelos que viram.
  A ficha completa mora no cofre privado junto da foto
  (`<foto>.ficha.json`); o carteiro preenche o automático ao
  arquivar, o juiz atualiza aplicações ao aplicar (ausência não
  conta), e o repo público só recebe o resumo seguro
  (`inventario.json`: contagens por categoria/status — sem verdade
  da cena, sem gabarito, sem hash, sem localização).

## Estado atual (conferível nesta pasta, 2026-12-11)

- Leva 01 (`leva-01-mercado`): 9 fotos, 23 perguntas **queimadas
  em 2026-12-11** (placar público vazou tipo/resposta por pergunta;
  limpo, detalhe só no cofre) — contagens em `inventario.json`.
  Leva 02 em desenho: [`leva-02-desenho.md`](leva-02-desenho.md).
- Alunos da corrida registrada mais recente
  (`resultados/leva-01-mercado-2026-12-11.md`): modelos Gemini,
  Groq (Qwen), OpenRouter e Cloudflare. Vários faltaram por cota
  (HTTP 429) nessa corrida; o placar registra a ausência por modelo
  e por condição — ausência não é zero.
- O placar é público e não traz respostas; foto, pergunta e
  gabarito moram só nos buckets privados.

## Regras da casa

- Gabarito publicado contamina a prova: fotos, perguntas e respostas
  moram em bucket privado; o repo público guarda código e placar.
- "Não dá pra saber" só depois de varrer a foto inteira, não só o
  objeto da pergunta (lição da leva 01, o caso dos 66g).
- O juiz não chuta nota; robô em dúvida registra e sobe.
