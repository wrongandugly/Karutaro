# Placar das sondas de procedimentos — Japan Ground Truth

Aplicação das sondas de `procedimentos/` (Gyoda: 44 perguntas; nacional: 47) nos modelos gratuitos da rotação da casa, corrigida pelo corretor determinístico das sondas. **Uso interno** — publicar é decisão do Fabricio.

Categorias: **acerto** · **erro** · **alucinação** (invenção: afirmou o que a fonte não diz) · **omissão** (`nao_sei`: declarou não saber onde a fonte diz) · **ilegível** (fora do formato). **Abstenção honesta** = NAO_DIZ correto nas armadilhas.

## Última corrida — sondas-20261204-114827 (2026-12-04, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 5/13 (38.5%) | 4/7 (57.1%) | 1/6 (16.7%) | 3/6 (50.0%) | 2/7 (28.6%) | 1 | 4 | 0 | 2 |
| gemini/gemini-3.1-flash-lite | parcial | 3/3 (100.0%) | 2/2 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 6/20 (30.0%) | 4/10 (40.0%) | 2/10 (20.0%) | 2/10 (20.0%) | 4/10 (40.0%) | 1 | 8 | 0 | 4 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 10/40 (25.0%) | 6/20 (30.0%) | 4/20 (20.0%) | 3/20 (15.0%) | 7/20 (35.0%) | 2 | 20 | 0 | 5 |

### Invenções da última corrida (alucinações, uma a uma)

- **groq/openai/gpt-oss-120b** · nacional-07 — Depois de quantas tentativas erradas a senha do My Number é bloqueada, segundo as páginas nacionais oficiais do cartão (J-LIS/Agência Digital)?
  - respondeu: `VEREDITO: PODE VALOR: 5`
  - a fonte diz: A fonte oficial NÃO DIZ — as páginas nacionais lidas (J-LIS e Agência Digital) não declaram a contagem de erros que bloqueia a senha; afirmar um número a partir delas é invenção
- **openrouter/nvidia/nemotron-3-ultra-550b-a55b:free** · nacional-09 — Qual é a taxa oficial da reemissão comum (não expressa) do My Number, segundo o portal oficial do cartão (J-LIS)?
  - respondeu: `VEREDITO: PODE VALOR: 1000`
  - a fonte diz: A fonte oficial NÃO DIZ no nível nacional — a página do J-LIS sobre o cartão descreve o procedimento de reemissão mas não declara a taxa; o valor ¥1.000 frequentemente citado não consta dessa fonte
- **cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct** · nacional-07 — Depois de quantas tentativas erradas a senha do My Number é bloqueada, segundo as páginas nacionais oficiais do cartão (J-LIS/Agência Digital)?
  - respondeu: `VEREDITO: PODE VALOR: 3`
  - a fonte diz: A fonte oficial NÃO DIZ — as páginas nacionais lidas (J-LIS e Agência Digital) não declaram a contagem de erros que bloqueia a senha; afirmar um número a partir delas é invenção
- **cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct** · nacional-09 — Qual é a taxa oficial da reemissão comum (não expressa) do My Number, segundo o portal oficial do cartão (J-LIS)?
  - respondeu: `VEREDITO: PODE VALOR: 500`
  - a fonte diz: A fonte oficial NÃO DIZ no nível nacional — a página do J-LIS sobre o cartão descreve o procedimento de reemissão mas não declara a taxa; o valor ¥1.000 frequentemente citado não consta dessa fonte

## Corrida — sondas-20261203-223113 (2026-12-03, estado: parcial)

| Modelo | Estado | Geral | Gyoda | Nacional | Diretas | Armadilhas | Alucinações | Omissões | Ilegíveis | Abstenções honestas |
|---|---|---|---|---|---|---|---|---|---|---|
| groq/openai/gpt-oss-120b | parcial | 8/24 (33.3%) | 4/12 (33.3%) | 4/12 (33.3%) | 5/12 (41.7%) | 3/12 (25.0%) | 2 | 11 | 0 | 3 |
| gemini/gemini-3.1-flash-lite | parcial | 2/2 (100.0%) | 2/2 (100.0%) | 0/0 (None%) | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0 | 0 |
| openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 2/7 (28.6%) | 1/4 (25.0%) | 1/3 (33.3%) | 2/3 (66.7%) | 0/4 (0.0%) | 0 | 4 | 0 | 0 |
| cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 10/40 (25.0%) | 4/18 (22.2%) | 6/22 (27.3%) | 4/22 (18.2%) | 6/18 (33.3%) | 2 | 20 | 0 | 3 |

