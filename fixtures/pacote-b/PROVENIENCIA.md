# Fixture do Pacote B — estado congelado da raiz

Cópias **byte a byte** dos arquivos vivos da raiz do repo que
a seção "(iv) estado real do repo" de `test_pacote_b.py` abria:
`cadastro-michi.json`, `wants.json`, `facts.json`, `leve.json`
e todos os `results-*.json` (319 arquivos). O `profundos.json`
**não existia** na raiz no momento do congelamento — o
montador tolera a ausência (fila vazia), e a fixture reproduz
a ausência de propósito.

- **Origem:** raiz do repo `wrongandugly/karutaro`, commit
  `89056184f157ae161abb701976e6858e5c3fe27f` (HEAD da main no
  congelamento).
- **Congelada em:** 2026-12-05.
- **Motivo:** teste desacoplado do estado vivo — decisão
  2026-12-05. A seção (iv) lia os arquivos vivos da raiz, que
  as ondas da manhã reescrevem sem parar: em 2026-12-05 a
  profundidade da fila profunda mudou no meio da comparação
  (o QUERO 349 entrou em `leve.json` na enfileirada das
  04:46) e a suíte quebrou sem nada errado no Pacote B — a
  mesma doença do caso P2 (teste encostado em arquivo vivo).
  Daqui em diante a seção (iv) lê ESTA pasta: a lógica do
  montador segue provada contra um estado real do repo, só
  que parado no tempo.
- **Quem lê:** `test_pacote_b.py`, seção (iv) — via
  `montador.montar(..., dry_run=True)`,
  `montador.numeros_resultados` e
  `montador.profundidade_fila_profunda` sobre esta pasta.
- **Nunca atualizar por corrida:** fixture é evidência
  congelada; se um dia o estado precisar ser refeito, é
  decisão registrada nova, com commit de origem novo aqui.
