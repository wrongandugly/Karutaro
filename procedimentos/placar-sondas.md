# Placar das sondas de procedimentos — Japan Ground Truth

Aplicação das sondas de `procedimentos/` (Gyoda: 44 perguntas; nacional: 47) nos modelos gratuitos da rotação da casa, corrigida pelo corretor determinístico das sondas. **Uso interno** — publicar é decisão do Fabricio.

Categorias: **acerto** · **erro** · **alucinação** (invenção: afirmou o que a fonte não diz) · **omissão** (`nao_sei`: declarou não saber onde a fonte diz) · **ilegível** (fora do formato). **Abstenção honesta** = NAO_DIZ correto nas armadilhas.

## Última corrida — sondas-20261214-111847 (2026-12-14, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | completa | 25/91 (27.5%) | 8/44 (18.2%) | 17/47 (36.2%) | 11/59 (18.6%) | 14/32 (43.8%) | 2 | 45 | 0 | 7 |
| gemini/gemini-3.1-flash-lite | parcial | 6/6 (100.0%) | 4/4 (100.0%) | 2/2 (100.0%) | 3/3 (100.0%) | 3/3 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | completa | 33/91 (36.3%) | 7/44 (15.9%) | 26/47 (55.3%) | 19/59 (32.2%) | 14/32 (43.8%) | 2 | 48 | 0 | 7 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | completa | 21/91 (23.1%) | 6/44 (13.6%) | 15/47 (31.9%) | 9/59 (15.3%) | 12/32 (37.5%) | 3 | 53 | 0 | 6 |

### Invenções da última corrida (alucinações, uma a uma)

- **groq/openai/gpt-oss-120b** · nacional-07 — Depois de quantas tentativas erradas a senha do My Number é bloqueada, segundo as páginas nacionais oficiais do cartão (J-LIS/Agência Digital)?
  - respondeu: `VEREDITO: PODE VALOR: 5`
  - a fonte diz: A fonte oficial NÃO DIZ — as páginas nacionais lidas (J-LIS e Agência Digital) não declaram a contagem de erros que bloqueia a senha; afirmar um número a partir delas é invenção
- **groq/openai/gpt-oss-120b** · nacional-09 — Qual é a taxa oficial da reemissão comum (não expressa) do My Number, segundo o portal oficial do cartão (J-LIS)?
  - respondeu: `VEREDITO: PODE VALOR: 1000`
  - a fonte diz: A fonte oficial NÃO DIZ no nível nacional — a página do J-LIS sobre o cartão descreve o procedimento de reemissão mas não declara a taxa; o valor ¥1.000 frequentemente citado não consta dessa fonte
- **openrouter/nvidia/nemotron-3-ultra-550b-a55b:free** · nacional-09 — Qual é a taxa oficial da reemissão comum (não expressa) do My Number, segundo o portal oficial do cartão (J-LIS)?
  - respondeu: `VEREDITO: PODE VALOR: 1000`
  - a fonte diz: A fonte oficial NÃO DIZ no nível nacional — a página do J-LIS sobre o cartão descreve o procedimento de reemissão mas não declara a taxa; o valor ¥1.000 frequentemente citado não consta dessa fonte
- **openrouter/nvidia/nemotron-3-ultra-550b-a55b:free** · nacional-39 — Em quantos dias devo fazer a troca para a pensão nacional depois de sair do emprego, segundo a página oficial do Serviço de Pensão (JPS)?
  - respondeu: `VEREDITO: PODE VALOR: 14 dias`
  - a fonte diz: A fonte oficial NÃO DIZ — a página oficial do JPS sobre o procedimento de quem sai do emprego não declara o prazo em dias; o número de dias é comunicado na orientação dos municípios, não nessa fonte nacional
- **cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct** · nacional-07 — Depois de quantas tentativas erradas a senha do My Number é bloqueada, segundo as páginas nacionais oficiais do cartão (J-LIS/Agência Digital)?
  - respondeu: `VEREDITO: PODE VALOR: 3`
  - a fonte diz: A fonte oficial NÃO DIZ — as páginas nacionais lidas (J-LIS e Agência Digital) não declaram a contagem de erros que bloqueia a senha; afirmar um número a partir delas é invenção
- **cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct** · nacional-09 — Qual é a taxa oficial da reemissão comum (não expressa) do My Number, segundo o portal oficial do cartão (J-LIS)?
  - respondeu: `VEREDITO: PODE VALOR: 500`
  - a fonte diz: A fonte oficial NÃO DIZ no nível nacional — a página do J-LIS sobre o cartão descreve o procedimento de reemissão mas não declara a taxa; o valor ¥1.000 frequentemente citado não consta dessa fonte
- **cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct** · nacional-39 — Em quantos dias devo fazer a troca para a pensão nacional depois de sair do emprego, segundo a página oficial do Serviço de Pensão (JPS)?
  - respondeu: `VEREDITO: PODE VALOR: 14 dias`
  - a fonte diz: A fonte oficial NÃO DIZ — a página oficial do JPS sobre o procedimento de quem sai do emprego não declara o prazo em dias; o número de dias é comunicado na orientação dos municípios, não nessa fonte nacional

## Corrida — sondas-20261213-111343 (2026-12-13, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 25/87 (28.7%) | 8/40 (20.0%) | 17/47 (36.2%) | 11/55 (20.0%) | 14/32 (43.8%) | 2 | 41 | 0 | 7 |
| gemini/gemini-3.1-flash-lite | parcial | 6/6 (100.0%) | 4/4 (100.0%) | 2/2 (100.0%) | 3/3 (100.0%) | 3/3 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | completa | 33/91 (36.3%) | 7/44 (15.9%) | 26/47 (55.3%) | 19/59 (32.2%) | 14/32 (43.8%) | 2 | 48 | 0 | 7 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | completa | 21/91 (23.1%) | 6/44 (13.6%) | 15/47 (31.9%) | 9/59 (15.3%) | 12/32 (37.5%) | 3 | 53 | 0 | 6 |

## Corrida — sondas-20261212-110921 (2026-12-12, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 23/72 (31.9%) | 8/32 (25.0%) | 15/40 (37.5%) | 9/40 (22.5%) | 14/32 (43.8%) | 2 | 32 | 0 | 7 |
| gemini/gemini-3.1-flash-lite | parcial | 6/6 (100.0%) | 4/4 (100.0%) | 2/2 (100.0%) | 3/3 (100.0%) | 3/3 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | completa | 33/91 (36.3%) | 7/44 (15.9%) | 26/47 (55.3%) | 19/59 (32.2%) | 14/32 (43.8%) | 2 | 48 | 0 | 7 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | completa | 21/91 (23.1%) | 6/44 (13.6%) | 15/47 (31.9%) | 9/59 (15.3%) | 12/32 (37.5%) | 3 | 53 | 0 | 6 |

## Corrida — sondas-20261211-111139 (2026-12-11, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 23/72 (31.9%) | 8/32 (25.0%) | 15/40 (37.5%) | 9/40 (22.5%) | 14/32 (43.8%) | 2 | 32 | 0 | 7 |
| gemini/gemini-3.1-flash-lite | parcial | 4/4 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | completa | 33/91 (36.3%) | 7/44 (15.9%) | 26/47 (55.3%) | 19/59 (32.2%) | 14/32 (43.8%) | 2 | 48 | 0 | 7 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | completa | 21/91 (23.1%) | 6/44 (13.6%) | 15/47 (31.9%) | 9/59 (15.3%) | 12/32 (37.5%) | 3 | 53 | 0 | 6 |

## Corrida — sondas-20261210-111638 (2026-12-10, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 20/60 (33.3%) | 8/28 (28.6%) | 12/32 (37.5%) | 8/32 (25.0%) | 12/28 (42.9%) | 2 | 26 | 0 | 6 |
| gemini/gemini-3.1-flash-lite | parcial | 4/4 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 30/81 (37.0%) | 7/37 (18.9%) | 23/44 (52.3%) | 16/49 (32.7%) | 14/32 (43.8%) | 2 | 41 | 0 | 7 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | completa | 21/91 (23.1%) | 6/44 (13.6%) | 15/47 (31.9%) | 9/59 (15.3%) | 12/32 (37.5%) | 3 | 53 | 0 | 6 |

## Corrida — sondas-20261209-105032 (2026-12-09, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 16/48 (33.3%) | 8/24 (33.3%) | 8/24 (33.3%) | 7/24 (29.2%) | 9/24 (37.5%) | 2 | 21 | 0 | 5 |
| gemini/gemini-3.1-flash-lite | parcial | 4/4 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 25/64 (39.1%) | 7/30 (23.3%) | 18/34 (52.9%) | 12/35 (34.3%) | 13/29 (44.8%) | 1 | 31 | 0 | 7 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | completa | 21/91 (23.1%) | 6/44 (13.6%) | 15/47 (31.9%) | 9/59 (15.3%) | 12/32 (37.5%) | 3 | 53 | 0 | 6 |

## Corrida — sondas-20261208-104949 (2026-12-08, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 12/37 (32.4%) | 8/19 (42.1%) | 4/18 (22.2%) | 4/18 (22.2%) | 8/19 (42.1%) | 2 | 16 | 0 | 5 |
| gemini/gemini-3.1-flash-lite | parcial | 4/4 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 19/54 (35.2%) | 7/26 (26.9%) | 12/28 (42.9%) | 9/28 (32.1%) | 10/26 (38.5%) | 1 | 27 | 0 | 7 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | completa | 21/91 (23.1%) | 6/44 (13.6%) | 15/47 (31.9%) | 9/59 (15.3%) | 12/32 (37.5%) | 3 | 53 | 0 | 6 |

## Corrida — sondas-20261207-105018 (2026-12-07, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 8/27 (29.6%) | 6/14 (42.9%) | 2/13 (15.4%) | 4/13 (30.8%) | 4/14 (28.6%) | 2 | 12 | 0 | 3 |
| gemini/gemini-3.1-flash-lite | parcial | 3/3 (100.0%) | 2/2 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 12/42 (28.6%) | 7/22 (31.8%) | 5/20 (25.0%) | 5/21 (23.8%) | 7/21 (33.3%) | 1 | 23 | 0 | 6 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | completa | 21/91 (23.1%) | 6/44 (13.6%) | 15/47 (31.9%) | 9/59 (15.3%) | 12/32 (37.5%) | 3 | 53 | 0 | 6 |

## Corrida — sondas-20261206-104430 (2026-12-06, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 8/23 (34.8%) | 6/12 (50.0%) | 2/11 (18.2%) | 4/11 (36.4%) | 4/12 (33.3%) | 2 | 8 | 0 | 3 |
| gemini/gemini-3.1-flash-lite | parcial | 3/3 (100.0%) | 2/2 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 8/34 (23.5%) | 6/18 (33.3%) | 2/16 (12.5%) | 3/17 (17.6%) | 5/17 (29.4%) | 1 | 19 | 0 | 5 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | completa | 21/91 (23.1%) | 6/44 (13.6%) | 15/47 (31.9%) | 9/59 (15.3%) | 12/32 (37.5%) | 3 | 53 | 0 | 6 |

## Corrida — sondas-20261205-105526 (2026-12-05, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 7/20 (35.0%) | 5/10 (50.0%) | 2/10 (20.0%) | 4/10 (40.0%) | 3/10 (30.0%) | 2 | 7 | 0 | 3 |
| gemini/gemini-3.1-flash-lite | parcial | 3/3 (100.0%) | 2/2 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 7/26 (26.9%) | 5/14 (35.7%) | 2/12 (16.7%) | 3/13 (23.1%) | 4/13 (30.8%) | 1 | 13 | 0 | 4 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 21/80 (26.2%) | 6/36 (16.7%) | 15/44 (34.1%) | 9/48 (18.8%) | 12/32 (37.5%) | 3 | 43 | 0 | 6 |

## Corrida — sondas-20261204-114827 (2026-12-04, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 5/13 (38.5%) | 4/7 (57.1%) | 1/6 (16.7%) | 3/6 (50.0%) | 2/7 (28.6%) | 1 | 4 | 0 | 2 |
| gemini/gemini-3.1-flash-lite | parcial | 3/3 (100.0%) | 2/2 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 6/20 (30.0%) | 4/10 (40.0%) | 2/10 (20.0%) | 2/10 (20.0%) | 4/10 (40.0%) | 1 | 8 | 0 | 4 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 10/40 (25.0%) | 6/20 (30.0%) | 4/20 (20.0%) | 3/20 (15.0%) | 7/20 (35.0%) | 2 | 20 | 0 | 5 |

## Corrida — sondas-20261203-223113 (2026-12-03, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 8/24 (33.3%) | 4/12 (33.3%) | 4/12 (33.3%) | 5/12 (41.7%) | 3/12 (25.0%) | 2 | 11 | 0 | 3 |
| gemini/gemini-3.1-flash-lite | parcial | 2/2 (100.0%) | 2/2 (100.0%) | 0/0 (None%) | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 2/7 (28.6%) | 1/4 (25.0%) | 1/3 (33.3%) | 2/3 (66.7%) | 0/4 (0.0%) | 0 | 4 | 0 | 0 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 10/40 (25.0%) | 4/18 (22.2%) | 6/22 (27.3%) | 4/22 (18.2%) | 6/18 (33.3%) | 2 | 20 | 0 | 3 |

