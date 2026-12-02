# Changelog — dataset Againdex (braço de dados)

## v1.0 — 2026-12-02

- 3002 fatos verificados exportados do banco da frota (facts.json, ondas do diretório, preços oficiais e-Stat/MAFF/ANRE, fichas de hotel da análise).
- Com citação verbatim: 1619 (53.9%).
- politica_local: 80 fatos.
- fato_estacao: 1124 fatos.
- preco_datado: 441 fatos.
- nao_diz: 1357 fatos.
- NÃO DIZ (a fonte oficial não diz): 1357 — categoria deliberada, mede a honestidade do banco e vira a categoria-armadilha do benchmark.
- Excluídos por falta de citação verbatim no banco: 2 (contados, nunca maquiados).
- Quarentena de nomes-lixo (erro de página/domínio/token no lugar do nome do lugar): 162 linhas excluídas, nomes listados em metricas.json — guarda `nome_lixo` (dados/nomes.py), lição de 2026-12-02.
