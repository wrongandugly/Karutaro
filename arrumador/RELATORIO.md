# ARRUMADOR — relatório da corrida

_Corrida de 2026-12-25T14:12:40+09:00 (JST) — o arrumador executa os consertos da fila do faxineiro (`faxina/fila-releitura.json`). Regras de ouro: nunca apaga; correção é fato novo com procedência ou estado novo na fila; citação quebrada só se resolve relendo a fonte._

- Pendentes na fila ao abrir: **0** · processados: **0** · consertados: **0** · conferidos sem mudança: **0** · restantes: **0**
- Leituras de fonte: 0 · chamadas de olho: 0 (teto 0) · teto de itens: 25

As correções completas, com procedência, estão em `arrumador/correcoes.json`; os estados da fila, em `faxina/fila-releitura.json` (nada é removido — resolvido é estado, não deleção).
