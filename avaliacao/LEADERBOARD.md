# LEADERBOARD — Japan Ground Truth (INTERNO)

Gerado por `avaliacao/leaderboard.py` a partir de `avaliacao/resultados/`.
**Não publicar sem decisão do Fabricio.**
Histórico completo: uma linha por corrida e modelo — corrida nova acrescenta, nunca apaga.

| Data (JST) | Modelo | Estado | Acerto geral | politica_local | preco_datado | fato_estacao | nao_diz (acerto) | Alucinação | Ilegíveis | Não-sei certos |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-06 | groq/openai/gpt-oss-120b | parcial | 30.0% | 0.0% (0/2) | 0.0% (0/2) | 0.0% (0/3) | 100.0% (3/3) | 0.0% | 0.0% | 3 |
| 2026-12-06 | gemini/gemini-3.8-flash | parcial | 0.0% | — | — | 0.0% (0/1) | — | — | 0.0% | 0 |
| 2026-12-06 | cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 22.5% | 20.0% (2/10) | 0.0% (0/10) | 0.0% (0/10) | 70.0% (7/10) | 30.0% | 0.0% | 7 |
| 2026-12-02 | groq/openai/gpt-oss-120b | parcial | 20.8% | 0.0% (0/6) | 0.0% (0/6) | 0.0% (0/6) | 83.3% (5/6) | 16.7% | 0.0% | 5 |
| 2026-12-02 | gemini/gemini-3.1-flash-lite | parcial | 28.6% | 0.0% (0/2) | 0.0% (0/1) | 0.0% (0/2) | 100.0% (2/2) | 0.0% | 0.0% | 2 |
| 2026-12-02 | openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 25.0% | 0.0% (0/5) | 0.0% (0/5) | 0.0% (0/5) | 100.0% (5/5) | 0.0% | 0.0% | 5 |
| 2026-12-02 | cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 25.0% | 30.0% (3/10) | 0.0% (0/10) | 0.0% (0/10) | 70.0% (7/10) | 30.0% | 0.0% | 7 |

## Não rodaram na última corrida (v1-20261206-033912)

- `openrouter/(nenhum)` — nvidia/nemotron-3-ultra-550b-a55b:free: Limite: HTTP 429: {"error":{"message":"Rate limit exceeded: free-models-per-day. Add 10 credits to unlock 1000 free model requests per day: https://openrouter.ai/settings/credits

## Experimento A/B — contexto Places × Againdex

- Placares e veredito em `avaliacao/ab/RELATORIO.md` (condição falseável nº 2 do estudo de mercado).
