# FAXINA — relatório da ronda

_Rodada de 2026-12-15 10:25 JST — robô determinístico, zero olho. O faxineiro NUNCA apaga nada: quarentena marcada, fila e relatório. Deleção é decisão humana._

## 1 · Texto quebrado (mojibake)

- Citações varridas: **3195** em 32 arquivo(s).
- Citações quebradas achadas nesta ronda: **4** — foram para a quarentena (faxina/quarentena.json) e geraram pedido de releitura. Os fatos de origem NÃO foram alterados.
  - `facts.json` · MICHINOEKI KAMINOKUNI MONJU · caractere_de_substituicao · “10:00�`19:30(4�`10��)/10:00�`18:30(11�`3��)”
  - `facts.json` · MICHINOEKI KAMINOKUNI MONJU · caractere_de_substituicao · “10:00�`19:30(4�`10��)/10:00�`18:30(11�`3��)”
  - `facts.json` · 道の駅木更津 うまくたの里 · caractere_de_substituicao · “12/28��1/5�ޤǤ��̿�����ˤ����������ȯ����̳�Ϥ��٤ߤȤʤ�ޤ���”
  - `facts.json` · Ayame · caractere_de_substituicao · “�c�Ǝ���  ���`���@9�F00�`16�F00”
- Em quarentena agora: **4** item(ns).

## 2 · Órfãos (torre de controle)

- Órfãos atuais: **1** (idade medida pelo histórico do faxineiro):
  - `dados/relatorio-impacto.json` (produtor: impacto) — 12 dia(s) na lista. produzido a cada corrida e lido por nenhum robô — hoje só olho humano (Jarbas no chat) consome este arquivo

## 3 · Impacto com leitor

- O relatório de impacto foi consumido: **67** pedido(s) de releitura gerados a partir dos sinais de mudança (fila, origem "impacto"). O relatório deixa de ser órfão na prática: tem um consumidor com trabalho. (A torre pode continuar listando-o até o mapa de fluxo dela ser atualizado — decisão do Jarbas.)

## 4 · Conferência de contas (diretório)

- Montadas recalculadas das fichas: **809**.
- O resumo do montador confere com a recalculagem independente, campo a campo.

## 5 · Pilha velha e duplicatas

- Estacionados das estações: 31; de procedimentos: 21 (destes, 21 sem data gravada — idade não calculável, declarado).
- **Acima de 7 dias: 6** — atenção:
  - 道の駅 やどりきテラス　清流の里 (神奈川県足柄上郡松田町) (dificeis.json (estações)) — 11 dia(s), motivo OUTRO, desde 2026-12-04.
  - 道の駅 こんだ温泉ぬくもりの郷 (兵庫県丹波篠山市) (dificeis.json (estações)) — 8 dia(s), motivo OUTRO, desde 2026-12-07.
  - 道の駅 いわいずみ (岩手県下閉伊郡岩泉町) (dificeis.json (estações)) — 9 dia(s), motivo SITE_FORA, desde 2026-12-06.
  - 道の駅 いまべつ (青森県東津軽郡今別町) (dificeis.json (estações)) — 11 dia(s), motivo OUTRO, desde 2026-12-04.
  - 道の駅 こどまり (青森県北津軽郡中泊町) (dificeis.json (estações)) — 10 dia(s), motivo OUTRO, desde 2026-12-05.
  - 道の駅 ふかうら (青森県西津軽郡深浦町) (dificeis.json (estações)) — 8 dia(s), motivo SITE_FORA, desde 2026-12-07.
- Duplicatas no dataset (chave (fato, url) do empacotador): **0** chave(s) repetida(s) em 0 linha(s).

## Fila de releitura

- Pendentes: **71** · resolvidos acumulados: 117 (lista completa em faxina/fila-releitura.json — as ondas não a consomem automaticamente; quem enfileira é o Jarbas).
  - [impacto] 六合 · flip de veredito gravado pelo vigia (六合): status: nao → nao_diz · desde 2026-12-03
  - [mojibake] MICHINOEKI KAMINOKUNI MONJU · citacao_quebrada:caractere_de_substituicao · desde 2026-12-05
  - [mojibake] MICHINOEKI KAMINOKUNI MONJU · citacao_quebrada:caractere_de_substituicao · desde 2026-12-05
  - [mojibake] 道の駅木更津 うまくたの里 · citacao_quebrada:caractere_de_substituicao · desde 2026-12-05
  - [mojibake] Ayame · citacao_quebrada:caractere_de_substituicao · desde 2026-12-11
  - [impacto] 花と緑と安らぎの湯　東和温泉 · flip de veredito gravado pelo vigia (花と緑と安らぎの湯　東和温泉): onsen: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-13
  - [impacto] yamase dofukan · flip de veredito gravado pelo vigia (yamase dofukan): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] ふれあい宿舎　グリーンテージ · flip de veredito gravado pelo vigia (ふれあい宿舎　グリーンテージ): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] とうわ · flip de veredito gravado pelo vigia (道の駅「とうわ」): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅「とうわ」 · flip de veredito gravado pelo vigia (道の駅「とうわ」): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] のだ · flip de veredito gravado pelo vigia (道の駅「のだ」): car_sleep: nao_diz → sim · desde 2026-12-13
  - [impacto] 道の駅「のだ」 · flip de veredito gravado pelo vigia (道の駅「のだ」): car_sleep: nao_diz → sim · desde 2026-12-13
  - [impacto] 道の駅「紫波」 · flip de veredito gravado pelo vigia (道の駅「紫波」): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] シートピアなあど · flip de veredito gravado pelo vigia (シートピアなあど): closed: sim → nao · desde 2026-12-13
  - [impacto] 道後温泉 · flip de veredito gravado pelo vigia (道後温泉): onsen: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 花巻市 · flip de veredito gravado pelo vigia (花巻市): onsen: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-13
  - [impacto] みやもり · flip de veredito gravado pelo vigia (道の駅みやもり): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅みやもり · flip de veredito gravado pelo vigia (道の駅みやもり): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] https://www.gltjp.com/ja/directory/item/17364/ · flip de veredito gravado pelo vigia (道の駅おがわら湖 湖遊館 - 見どころ、アクセスGOOD LUCK TRIPhttps://www.gltjp.com>...>青森 : 道の駅&観光案内所): closed: nao_diz → nao · desde 2026-12-13
  - [impacto] 道の駅　パレットピアおおの · flip de veredito gravado pelo vigia (道の駅　パレットピアおおの): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] のだ · flip de veredito gravado pelo vigia (のだ): onsen: sim → nao_diz · desde 2026-12-13
  - [impacto] 釜石仙人峠 · flip de veredito gravado pelo vigia (釜石仙人峠): onsen: nao_diz → sim · desde 2026-12-13
  - [impacto] 釜石仙人峠 · flip de veredito gravado pelo vigia (釜石仙人峠): onsen: nao_diz → sim · desde 2026-12-13
  - [impacto] https://www.nap-camp.com/mag/spot/95657 · flip de veredito gravado pelo vigia (nao_diz): closed: nao_diz → nao · desde 2026-12-13
  - [impacto] https://www.nap-camp.com/mag/spot/96400 · flip de veredito gravado pelo vigia (道の駅 はやちねのアクセス・営業時間・料金情報 - なっぷなっぷhttps://www.nap-camp.com>...>北海道・東北>岩手): closed: nao_diz → nao · desde 2026-12-13
  - [impacto] おおの · flip de veredito gravado pelo vigia (おおの): onsen: nao_diz → sim; closed: nao_diz → nao · desde 2026-12-13
  - [impacto] おおの · flip de veredito gravado pelo vigia (おおの): onsen: nao_diz → sim; closed: nao_diz → nao · desde 2026-12-13
  - [impacto] 厳美渓 · flip de veredito gravado pelo vigia (厳美渓): onsen: nao → nao_diz · desde 2026-12-13
  - [impacto] 厳美渓 · flip de veredito gravado pelo vigia (厳美渓): onsen: nao → nao_diz · desde 2026-12-13
  - [impacto] 六戸町 · flip de veredito gravado pelo vigia (六戸町): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅 美郷 · flip de veredito gravado pelo vigia (道の駅 美郷): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] 道の駅岩城　アキタウミヨコ · flip de veredito gravado pelo vigia (道の駅岩城　アキタウミヨコ): closed: nao_diz → nao · desde 2026-12-15
  - [impacto] かみこあに · flip de veredito gravado pelo vigia (かみこあに観光物産株式会社): closed: nao_diz → nao · desde 2026-12-15
  - [impacto] かみこあに観光物産株式会社 · flip de veredito gravado pelo vigia (かみこあに観光物産株式会社): closed: nao_diz → nao · desde 2026-12-15
  - [impacto] アキタファン · flip de veredito gravado pelo vigia (アキタファン): onsen: sim → nao_diz · desde 2026-12-15
  - [impacto] ことおか · flip de veredito gravado pelo vigia (道の駅ことおか　土笛の里): closed: nao_diz → nao · desde 2026-12-15
  - [impacto] 道の駅ことおか　土笛の里 · flip de veredito gravado pelo vigia (道の駅ことおか　土笛の里): closed: nao_diz → nao · desde 2026-12-15
  - [impacto] 道の駅象潟　ねむの丘 · flip de veredito gravado pelo vigia (道の駅象潟　ねむの丘): onsen: sim → nao_diz · desde 2026-12-15
  - [impacto] 道の駅てんのう · flip de veredito gravado pelo vigia (道の駅てんのう): onsen: nao_diz → sim; closed: nao → nao_diz · desde 2026-12-15
  - [impacto] https://harrypottershop.jp/en/pages/studio-tour-tokyo · flip de veredito gravado pelo vigia (ハリー・ポッター ショップ ワーナー・ブラザース スタジオツアー東京): reserva: nao_diz → sim · desde 2026-12-15
  - [impacto] 東由利 · flip de veredito gravado pelo vigia (道の駅東由利): onsen: nao_diz → sim · desde 2026-12-15
  - [impacto] 道の駅東由利 · flip de veredito gravado pelo vigia (道の駅東由利): onsen: nao_diz → sim · desde 2026-12-15
  - [impacto] たかのす · flip de veredito gravado pelo vigia (大太鼓の里 たかのす): closed: nao_diz → nao · desde 2026-12-15
  - [impacto] 大太鼓の里 たかのす · flip de veredito gravado pelo vigia (大太鼓の里 たかのす): closed: nao_diz → nao · desde 2026-12-15
  - [impacto] 大館矢立ハイツ · flip de veredito gravado pelo vigia (大館矢立ハイツ): onsen: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-15
  - [impacto] 道後温泉 · flip de veredito gravado pelo vigia (道後温泉): onsen: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-15
  - [impacto] さんない · flip de veredito gravado pelo vigia (道の駅さんない　ウッディらんど): dog: nao → sim; closed: nao_diz → nao · desde 2026-12-15
  - [impacto] 道の駅さんない　ウッディらんど · flip de veredito gravado pelo vigia (道の駅さんない　ウッディらんど): dog: nao → sim; closed: nao_diz → nao · desde 2026-12-15
  - [impacto] てんのう · flip de veredito gravado pelo vigia (天王グリーンランド（道の駅てんのう）): onsen: nao_diz → sim; closed: nao_diz → nao · desde 2026-12-15
  - [impacto] 天王グリーンランド（道の駅てんのう） · flip de veredito gravado pelo vigia (天王グリーンランド（道の駅てんのう）): onsen: nao_diz → sim; closed: nao_diz → nao · desde 2026-12-15
  - [impacto] https://www.akita-tourism.com/member/content/287/akita-umiyoko.com · flip de veredito gravado pelo vigia (あきた旅のサポートセンター): onsen: sim → nao_diz; dog: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-15
  - [impacto] 道の駅たかのす　ぶっさん館 · flip de veredito gravado pelo vigia (道の駅たかのす　ぶっさん館): dog: nao_diz → sim; closed: nao_diz → nao · desde 2026-12-15
  - [impacto] ふたつい · flip de veredito gravado pelo vigia (道の駅ふたつい): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] 道の駅ふたつい · flip de veredito gravado pelo vigia (道の駅ふたつい): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] 道の駅 白沢 · flip de veredito gravado pelo vigia (白沢高原温泉「望郷の湯」): onsen: sim → nao_diz; status: nao → nao_diz · desde 2026-12-15
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=3&single_name=16 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-15
  - [impacto] 遣唐使ふるさと館 · flip de veredito gravado pelo vigia (遣唐使ふるさと館): onsen: nao → nao_diz · desde 2026-12-15
  - [impacto] 岩城 · flip de veredito gravado pelo vigia (岩城): onsen: sim → nao_diz · desde 2026-12-15
  - [impacto] 岩城 · flip de veredito gravado pelo vigia (岩城): onsen: sim → nao_diz · desde 2026-12-15
  - [impacto] 美郷 · flip de veredito gravado pelo vigia (美郷): onsen: nao_diz → sim · desde 2026-12-15
  - [impacto] 美郷 · flip de veredito gravado pelo vigia (美郷): onsen: nao_diz → sim · desde 2026-12-15
  - [impacto] 庄和 · flip de veredito gravado pelo vigia (庄和): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] 東北「道の駅」連絡会 · flip de veredito gravado pelo vigia (東北「道の駅」連絡会): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] もりおか渋民 · flip de veredito gravado pelo vigia (道の駅・もりおか渋民): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] 道の駅・もりおか渋民 · flip de veredito gravado pelo vigia (道の駅・もりおか渋民): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] はちもり · flip de veredito gravado pelo vigia (道の駅「はちもり」): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] 道の駅「はちもり」 · flip de veredito gravado pelo vigia (道の駅「はちもり」): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] nome do lugar dono desta página · flip de veredito gravado pelo vigia (nome do lugar dono desta página): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] https://www.thr.mlit.go.jp/noshiro/douro/mitinoeki/minehama/minehama.htm · flip de veredito gravado pelo vigia (道の駅): closed: nao → nao_diz · desde 2026-12-15
  - [impacto] 観光施設　道の駅みねはま・おらほの館 · flip de veredito gravado pelo vigia (観光施設　道の駅みねはま・おらほの館): closed: nao_diz → nao · desde 2026-12-15
  - [impacto] ラ・フランス温泉館 · flip de veredito gravado pelo vigia (ラ・フランス温泉館ホテルゆらら天然温泉): closed: nao → nao_diz · desde 2026-12-15

## 6 · Lugares mantidos por decisão

- A ronda lê dados/mantidos.json: **5** lugar(es) mantido(s) por decisão registrada. Lugar mantido NÃO entra em lista de candidatos a aposentadoria nem de órfãos de coleção — a decisão já foi tomada:
  - Blume Messe Akita — **mantido por decisão** (critério destino, 2026-12-03): parque-destino com onsen — o visitante procura o lugar
  - おやすみ処 たばしね — **mantido por decisão** (critério destino, 2026-12-03): casa de descanso — lugar físico de parada
  - 富弘美術館 — **mantido por decisão** (critério destino, 2026-12-03): museu (Gunma) associado a complexo de estação — destino do visitante
  - 石神の丘美術館 — **mantido por decisão** (critério destino, 2026-12-03): museu dentro do complexo da estação 石神の丘 — parte da experiência dela
  - 芦北町立星野富弘美術館 — **mantido por decisão** (critério destino, 2026-12-03): museu municipal autônomo — destino em si, pelo critério como aprovado

## Histórico das rondas

| rodada | quebradas | pedidos impacto | fila pendente | órfãos | divergências |
|---|---|---|---|---|---|
| 2026-12-03T21:30 | 8 | 17 | 25 | 1 | 0 |
| 2026-12-03T22:31 | 0 | 21 | 21 | 1 | 0 |
| 2026-12-05T10:10 | 5 | 21 | 26 | 1 | 0 |
| 2026-12-07T09:59 | 8 | 59 | 66 | 1 | 0 |
| 2026-12-09T10:11 | 8 | 60 | 66 | 1 | 0 |
| 2026-12-11T10:23 | 7 | 60 | 66 | 1 | 0 |
| 2026-12-13T10:31 | 4 | 63 | 66 | 1 | 0 |
| 2026-12-15T10:25 | 4 | 67 | 71 | 1 | 0 |
