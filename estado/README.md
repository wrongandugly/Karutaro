# Estado público da frota — ramo `estado-frota`

Opção A (decisão do Fabricio, 2026-12-24): o Supabase estourou o
cached egress gratuito (HTTP 402 na organização inteira) e as
estações congelaram em 900/1.234. O estado operacional que já é
ou será público mora aqui, sob `estado/`; caça e montagem leem e
gravam neste ramo, sem cofre.

## O que mora aqui (allowlist fechada em `estado_frota.py`)
`facts.json`, `wants.json`, `leve.json`, `profundos.json`,
`dificeis.json`, `dificeis-resumo.json`,
`biblioteca/michi/` (registro MLIT + ondas clássicas),
`biblioteca/banho/{cafes,onsen,sento}.json`,
`biblioteca/esqui/*.json`, `banhos/fila*.json`, `results-*.json`
(entregas da caça). `MANIFESTO.json` traz contagem por arquivo,
duplicatas declaradas e suspeitos da auditoria.

## O que NUNCA entra (fica no cofre Supabase)
Gabarito JVGT/Ground Truth, banco bruto fora da allowlist
(procedimentos, avaliação, visão, lições, fixtures, plans/track/
rep/changes, mapa-sites, classificador, leitor, faxina, revisor,
arrumador), chaves/tokens/senhas e dados pessoais. A auditoria
do `estado_frota.py` roda antes de cada subida: achou padrão de
segredo/gabarito, nada sobe e o turno falha alto.

## Como anda
- `estado_frota.py restaurar`: ramo → disco (+ cópia-base).
  Sem estado essencial: degrada declarado (`.estado-ausente`),
  workflow pula o que depende do banco, nada é inventado.
- `estado_frota.py salvar`: disco → ramo com mescla 3 vias
  (base × remoto × local; facts pela mescla canônica do hunter,
  filas por conjunto, resto união do salva.py). Conflito
  impossível falha alto, nunca sobrescreve.
- `estado_frota.py semear`: primeira subida a partir do cache do
  Actions/cofre; results que só existiam no cofre travado são
  reconstruídos só para estação já publicada com leitura, e
  marcados `_reconstruido`.
- Cofre voltou: baixar do cofre e rodar
  `estado_frota.py reconciliar` — mescla sem perda, duplicata
  contada no manifesto.

## Rollback (testado em repo local; cofre nunca foi apagado)
1. Reverter `.github/workflows/hunt.yml` e `montagem.yml` para a
   versão anterior a 2026-12-24 (passos `--baixar-banco` /
   `--subir-banco` do `empresa/cofre_empresa.py`).
2. Apagar o ramo `estado-frota` (GitHub → Branches, ou API
   `DELETE /repos/wrongandugly/karutaro/git/refs/heads/estado-frota`).
3. O estado volta a viver só no cofre/cache, como antes — perda
   zero do que estava no cofre; o que a frota produziu só no ramo
   durante a janela deve ser baixado antes (passo
   `restaurar` + `--subir-banco`) se quiser preservar.

## Semeadura real (2026-12-24, provado)
Cache do Actions estava quase vazio (~19 KB: turnos degradados
salvaram cache sem cadernos) e o cofre em 402, entao a semeadura
foi: historico do repo (commit 0003d19d, 2026-12-13, 797 fichas)
+ complemento reconstruido da pagina publicada (148 fichas com
leitura fora da cobertura do historico, marcadas
`_reconstruido`, citacoes vazias declaradas; 242 wants novos pras
estacoes sem leitura; fila leve de 371). Manifesto no ramo traz
contagem por arquivo e duplicatas (zero). Primeira montagem sem
cofre: 900 -> 902 fichas, piso subiu pra 902, vigias verdes.
Residuo declarado: relatos do povo indisponiveis (Supabase),
citacoes das 148 reconstruidas vazias ate reconciliar com o
cofre, letreiro sincroniza no proximo ciclo da sonda.
