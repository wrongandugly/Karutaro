# Painel semanal dos algoritmos — retrato de 2026-12-21

Código puro × olho, chamadas por tarefa e divergência código×olho,
só de evidência gravada no repo. Fonte ausente ou denominador zero
= **NÃO DIZ**. Gerado por `algoritmos/painel.py` (determinístico, zero LLM).

## Código puro × olho

- % global de produção: **NÃO DIZ** (NÃO DIZ — não há contador global de produção código x olho no repo; o mensurável é fatia a fatia)
- Fatias medidas em sombra (fases 1–3): **0/9 promovidas a código puro (0.0%)**
- Leitor texto-primeiro: **4/84 critérios resolvidos só por texto (4.8%)**; estações concluídas só por texto: 0/28

## Divergência código × olho em amostra (por fatia, com denominador)

| fase | fatia | promovida | amostra | concorda | concordância | opostas | silêncios |
|---|---|---|---|---|---|---|---|
| fase1_molde | www.kanto-michinoeki.jp:onsen | não (sombra) | 54 | 51 | 94.4% | 3 | NÃO DIZ |
| fase1_molde | www.kanto-michinoeki.jp:shachuhaku | não (sombra) | 0 | NÃO DIZ | NÃO DIZ | 0 | NÃO DIZ |
| **fase1_molde (agregado)** | 0/2 promovidas | | 54 | 51 | 94.4% | 3 | NÃO DIZ |
| fase2_tabela | banho-ficha-oficial:horario | não (sombra) | 40 | 9 | 22.5% | 0 | 30 |
| fase2_tabela | banho-ficha-oficial:preco_banho | não (sombra) | 32 | 5 | 15.6% | 0 | 25 |
| fase2_tabela | estacao-hokkaido:horario | não (sombra) | 128 | 120 | 93.8% | 0 | 5 |
| **fase2_tabela (agregado)** | 0/3 promovidas | | 200 | 134 | 67.0% | 0 | 60 |
| fase3_gramatica | day_use | não (sombra) | 30 | 30 | 100.0% | 0 | 0 |
| fase3_gramatica | pernoite | não (sombra) | 22 | 7 | 31.8% | 1 | 14 |
| fase3_gramatica | pet | não (sombra) | 15 | 10 | 66.7% | 0 | 5 |
| fase3_gramatica | tatuagem | não (sombra) | 4 | 3 | 75.0% | 0 | 1 |
| **fase3_gramatica (agregado)** | 0/4 promovidas | | 71 | 50 | 70.4% | 1 | 20 |

## Chamadas de olho por tarefa

- Leitor (por estação, 28 estações, 2026-12-03T22:16:33+09:00): base **201 chamadas (7.18/estação)**; texto-primeiro estimado 198 (7.07/estação), economia estimada 1.5%. Concordância código×olho: **NÃO DIZ** (ambos responderam em 0 critérios — % gravada sem denominador não vale).
- Visão (fotos): **971 evidências gravadas** em 301 estações (3.23/estação), por olho_usado: {'cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct': 560, 'gemini/gemini-3.1-flash-lite': 374, 'gemini/gemini-3.8-flash': 18, 'zai/glm-4.6v-flash': 19}. Chamadas: **NÃO DIZ** (evidência gravada não é chamada: o arquivo não conta chamadas, só evidências que sobreviveram; chamadas = NÃO DIZ). Atualizado em 2026-12-20T21:19:23+09:00.
- Demais tarefas: **NÃO DIZ** — sem contador gravado no repo.

## Contexto

- Dataset: 6787 fatos, 41.5% com citação verbatim (`dados/metricas.json`; não mede código × olho).

## Limites honestos

- Sem contador global de produção, o % código puro × olho da casa é NÃO DIZ;
  o painel mede fatias promovidas e amostras em sombra, que é o que existe.
- Amostras das fases são de datas e universos diferentes: agregado só dentro
  de cada fase, nunca somando fases.
- Evidência de visão ≠ chamada de olho; economia do leitor é estimada no piloto.
