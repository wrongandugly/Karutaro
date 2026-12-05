# Fixtures congeladas — procedência

Arquivos desta pasta são **evidência histórica congelada**: cópias
byte a byte de artefatos vivos do repo, guardadas no estado em
que uma auditoria os citou. Eles NÃO são atualizados pelas
corridas — quem muda é o artefato vivo, na raiz. Suítes que
provam um caso de auditoria leem a fixture, nunca o arquivo
vivo (o vivo é reescrito a cada corrida e deixaria a prova
refém da última entrega — foi exatamente a falha P2 que o
robô `diagnostico/` registra: teste encostado em arquivo vivo).

## results-116-auditoria-b2.json

- **O que é:** o `results-116.json` da caça do QUERO 116
  (bota de snowboard nº 29) no estado citado pela auditoria
  da frota de 2026-12-02, item **B2**: `swept 648`,
  `fits_total 0`, `swept_at 2026-11-30T12:16:19+09:00` —
  a varredura em que o classificador antigo descartou até o
  anúncio TERROR que era fit óbvio ("o título não menciona
  'bota'").
- **Origem:** blob do commit `aeea13e` ("caca: entrega
  atualizada", 2026-11-30), caminho `results-116.json`.
  Extraído byte a byte com `git show aeea13e:results-116.json`.
- **Citação:** `biblioteca/pesquisas/2026-12-02-auditoria-frota.md`
  (linha do item B2: "results-116.json: swept 648, rejected
  648, fits_total 0").
- **Quem lê:** o check `B2/116` de `test_vigia_reparos.py`
  (a suíte reclassifica os `examples` gravados aqui com o
  classificador atual). O `results-116.json` vivo da raiz
  segue sendo reescrito pelas recaças (em 2026-12-04 de
  manhã: `swept 544`, `fits_total 26`) e NÃO é mais a
  evidência do caso.
- **Congelada em:** 2026-12-04, no remédio P2 do
  auto-diagnóstico (família `diagnostico/`).

## pacote-b/ (subpasta)

Estado congelado da raiz (cadastro, wants, facts, leve e os
`results-*.json`) que a seção (iv) de `test_pacote_b.py`
lê — congelado em 2026-12-05, pela mesma lição P2: a
seção lia os arquivos vivos e a onda das 04:46 mudou a
fila no meio da comparação. Procedência completa em
`pacote-b/PROVENIENCIA.md`.
