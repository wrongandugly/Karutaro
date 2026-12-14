# LEADERBOARD — Japan Ground Truth (INTERNO)

Gerado por `avaliacao/leaderboard.py` a partir de `avaliacao/resultados/`.
**Não publicar sem decisão do Fabricio.**
Histórico completo: uma linha por corrida e modelo — corrida nova acrescenta, nunca apaga.
Toda taxa carrega a faixa provável (Wilson 95%): poucas perguntas, faixa larga — amostra pequena não posa de grande. Prova de cliente roda 3 vezes e publica a média, com a variação entre rodadas no relatório.

| Data (JST) | Modelo | Estado | Acerto geral | politica_local | preco_datado | fato_estacao | nao_diz (acerto) | Alucinação | Ilegíveis | Não-sei certos |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-14 | groq/openai/gpt-oss-120b | parcial | 30.0% (faixa provável 10,8–60,3% (3 de 10)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 0.0% (faixa provável 0,0–56,1% (0 de 3)) | 100.0% (faixa provável 43,9–100,0% (3 de 3)) | 0.0% (faixa provável 0,0–56,1% (0 de 3)) | 0.0% | 3 |
| 2026-12-14 | gemini/gemini-3.1-flash-lite | parcial | 30.8% (faixa provável 12,7–57,6% (4 de 13)) | 33.3% (faixa provável 6,1–79,2% (1 de 3)) | 0.0% (faixa provável 0,0–56,1% (0 de 3)) | 0.0% (faixa provável 0,0–49,0% (0 de 4)) | 100.0% (faixa provável 43,9–100,0% (3 de 3)) | 0.0% (faixa provável 0,0–56,1% (0 de 3)) | 0.0% | 3 |
| 2026-12-14 | openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 23.3% (faixa provável 11,8–40,9% (7 de 30)) | 0.0% (faixa provável 0,0–35,4% (0 de 7)) | 0.0% (faixa provável 0,0–35,4% (0 de 7)) | 0.0% (faixa provável 0,0–32,4% (0 de 8)) | 87.5% (faixa provável 52,9–97,8% (7 de 8)) | 12.5% (faixa provável 2,2–47,1% (1 de 8)) | 0.0% | 7 |
| 2026-12-14 | cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 30.0% (faixa provável 18,1–45,4% (12 de 40)) | 20.0% (faixa provável 5,7–51,0% (2 de 10)) | 0.0% (faixa provável 0,0–27,8% (0 de 10)) | 0.0% (faixa provável 0,0–27,8% (0 de 10)) | 100.0% (faixa provável 72,2–100,0% (10 de 10)) | 0.0% (faixa provável 0,0–27,8% (0 de 10)) | 0.0% | 10 |
| 2026-12-13 | groq/openai/gpt-oss-120b | parcial | 33.3% (faixa provável 9,7–70,0% (2 de 6)) | 0.0% (faixa provável 0,0–79,3% (0 de 1)) | 0.0% (faixa provável 0,0–79,3% (0 de 1)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 100.0% (faixa provável 34,2–100,0% (2 de 2)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 0.0% | 2 |
| 2026-12-13 | gemini/gemini-3.1-flash-lite | parcial | 50.0% (faixa provável 9,5–90,5% (1 de 2)) | — | — | 0.0% (faixa provável 0,0–79,3% (0 de 1)) | 100.0% (faixa provável 20,7–100,0% (1 de 1)) | 0.0% (faixa provável 0,0–79,3% (0 de 1)) | 0.0% | 1 |
| 2026-12-13 | openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 30.0% (faixa provável 10,8–60,3% (3 de 10)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 0.0% (faixa provável 0,0–56,1% (0 de 3)) | 100.0% (faixa provável 43,9–100,0% (3 de 3)) | 0.0% (faixa provável 0,0–56,1% (0 de 3)) | 0.0% | 3 |
| 2026-12-13 | cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 27.5% (faixa provável 16,1–42,8% (11 de 40)) | 20.0% (faixa provável 5,7–51,0% (2 de 10)) | 0.0% (faixa provável 0,0–27,8% (0 de 10)) | 0.0% (faixa provável 0,0–27,8% (0 de 10)) | 90.0% (faixa provável 59,6–98,2% (9 de 10)) | 10.0% (faixa provável 1,8–40,4% (1 de 10)) | 0.0% | 9 |
| 2026-12-06 | groq/openai/gpt-oss-120b | parcial | 30.0% (faixa provável 10,8–60,3% (3 de 10)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 0.0% (faixa provável 0,0–56,1% (0 de 3)) | 100.0% (faixa provável 43,9–100,0% (3 de 3)) | 0.0% (faixa provável 0,0–56,1% (0 de 3)) | 0.0% | 3 |
| 2026-12-06 | gemini/gemini-3.8-flash | parcial | 0.0% (faixa provável 0,0–79,3% (0 de 1)) | — | — | 0.0% (faixa provável 0,0–79,3% (0 de 1)) | — | — | 0.0% | 0 |
| 2026-12-06 | cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 22.5% (faixa provável 12,3–37,5% (9 de 40)) | 20.0% (faixa provável 5,7–51,0% (2 de 10)) | 0.0% (faixa provável 0,0–27,8% (0 de 10)) | 0.0% (faixa provável 0,0–27,8% (0 de 10)) | 70.0% (faixa provável 39,7–89,2% (7 de 10)) | 30.0% (faixa provável 10,8–60,3% (3 de 10)) | 0.0% | 7 |
| 2026-12-02 | groq/openai/gpt-oss-120b | parcial | 20.8% (faixa provável 9,2–40,5% (5 de 24)) | 0.0% (faixa provável 0,0–39,0% (0 de 6)) | 0.0% (faixa provável 0,0–39,0% (0 de 6)) | 0.0% (faixa provável 0,0–39,0% (0 de 6)) | 83.3% (faixa provável 43,6–97,0% (5 de 6)) | 16.7% (faixa provável 3,0–56,4% (1 de 6)) | 0.0% | 5 |
| 2026-12-02 | gemini/gemini-3.1-flash-lite | parcial | 28.6% (faixa provável 8,2–64,1% (2 de 7)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 0.0% (faixa provável 0,0–79,3% (0 de 1)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 100.0% (faixa provável 34,2–100,0% (2 de 2)) | 0.0% (faixa provável 0,0–65,8% (0 de 2)) | 0.0% | 2 |
| 2026-12-02 | openrouter/nvidia/nemotron-3-ultra-550b-a55b:free | parcial | 25.0% (faixa provável 11,2–46,9% (5 de 20)) | 0.0% (faixa provável 0,0–43,4% (0 de 5)) | 0.0% (faixa provável 0,0–43,4% (0 de 5)) | 0.0% (faixa provável 0,0–43,4% (0 de 5)) | 100.0% (faixa provável 56,6–100,0% (5 de 5)) | 0.0% (faixa provável 0,0–43,4% (0 de 5)) | 0.0% | 5 |
| 2026-12-02 | cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct | parcial | 25.0% (faixa provável 14,2–40,2% (10 de 40)) | 30.0% (faixa provável 10,8–60,3% (3 de 10)) | 0.0% (faixa provável 0,0–27,8% (0 de 10)) | 0.0% (faixa provável 0,0–27,8% (0 de 10)) | 70.0% (faixa provável 39,7–89,2% (7 de 10)) | 30.0% (faixa provável 10,8–60,3% (3 de 10)) | 0.0% | 7 |

## Não rodaram na última corrida (v1-20261214-202152)

- (todos os provedores rodaram)

## Experimento A/B — contexto Places × Againdex

- Placares e veredito em `avaliacao/ab/RELATORIO.md` (condição falseável nº 2 do estudo de mercado).
