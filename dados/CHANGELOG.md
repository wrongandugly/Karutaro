# Changelog — dataset Againdex (braço de dados)

## v1.0 — 2026-12-03

- 3548 fatos verificados exportados do banco da frota (facts.json, ondas do diretório, preços oficiais e-Stat/MAFF/ANRE, fichas de hotel da análise).
- Com citação verbatim: 1751 (49.4%).
- politica_local: 89 fatos.
- fato_estacao: 1227 fatos.
- preco_datado: 440 fatos.
- nao_diz: 1771 fatos.
- procedimento: 21 fatos.
- NÃO DIZ (a fonte oficial não diz): 1771 — categoria deliberada, mede a honestidade do banco e vira a categoria-armadilha do benchmark.
- Excluídos por falta de citação verbatim no banco: 2 (contados, nunca maquiados).
- Quarentena de nomes-lixo (erro de página/domínio/token no lugar do nome do lugar): 158 linhas excluídas, nomes listados em metricas.json — guarda `nome_lixo` (dados/nomes.py), lição de 2026-12-02.
