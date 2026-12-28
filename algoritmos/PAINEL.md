# Painel semanal dos algoritmos — retrato de 2026-12-28

Código puro × olho, chamadas por tarefa e divergência código×olho,
só de evidência gravada no repo. Fonte ausente ou denominador zero
= **NÃO DIZ**. Gerado por `algoritmos/painel.py` (determinístico, zero LLM).

## Código puro × olho

- % global de produção: **NÃO DIZ** (NÃO DIZ — não há contador global de produção código x olho no repo; o mensurável é fatia a fatia)
- Fatias medidas em sombra (fases 1–3): **0/5 promovidas a código puro (0.0%)**
- Leitor texto-primeiro: **None/None critérios resolvidos só por texto (NÃO DIZ%)**; estações concluídas só por texto: None/None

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
| **fase3_gramatica (agregado)** | 0/0 promovidas | | 0 | 0 | NÃO DIZ% | 0 | 0 |

## Chamadas de olho por tarefa

- Leitor (por estação, None estações, None): base **None chamadas (None/estação)**; texto-primeiro estimado None (None/estação), economia estimada None%. Concordância código×olho: **NÃO DIZ** (ambos responderam em None critérios — % gravada sem denominador não vale).
- Visão (fotos): **None evidências gravadas** em None estações (None/estação), por olho_usado: None. Chamadas: **NÃO DIZ** (None). Atualizado em None.
- Demais tarefas: **NÃO DIZ** — sem contador gravado no repo.

## Contexto

- Dataset: 7627 fatos, 44.1% com citação verbatim (`dados/metricas.json`; não mede código × olho).

## Limites honestos

- Sem contador global de produção, o % código puro × olho da casa é NÃO DIZ;
  o painel mede fatias promovidas e amostras em sombra, que é o que existe.
- Amostras das fases são de datas e universos diferentes: agregado só dentro
  de cada fase, nunca somando fases.
- Evidência de visão ≠ chamada de olho; economia do leitor é estimada no piloto.
