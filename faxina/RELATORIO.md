# FAXINA — relatório da ronda

_Rodada de 2026-12-13 10:31 JST — robô determinístico, zero olho. O faxineiro NUNCA apaga nada: quarentena marcada, fila e relatório. Deleção é decisão humana._

## 1 · Texto quebrado (mojibake)

- Citações varridas: **3247** em 30 arquivo(s).
- Citações quebradas achadas nesta ronda: **4** — foram para a quarentena (faxina/quarentena.json) e geraram pedido de releitura. Os fatos de origem NÃO foram alterados.
  - `facts.json` · MICHINOEKI KAMINOKUNI MONJU · caractere_de_substituicao · “10:00�`19:30(4�`10��)/10:00�`18:30(11�`3��)”
  - `facts.json` · MICHINOEKI KAMINOKUNI MONJU · caractere_de_substituicao · “10:00�`19:30(4�`10��)/10:00�`18:30(11�`3��)”
  - `facts.json` · 道の駅木更津 うまくたの里 · caractere_de_substituicao · “12/28��1/5�ޤǤ��̿�����ˤ����������ȯ����̳�Ϥ��٤ߤȤʤ�ޤ���”
  - `facts.json` · Ayame · caractere_de_substituicao · “�c�Ǝ���  ���`���@9�F00�`16�F00”
- Em quarentena agora: **4** item(ns).

## 2 · Órfãos (torre de controle)

- Órfãos atuais: **1** (idade medida pelo histórico do faxineiro):
  - `dados/relatorio-impacto.json` (produtor: impacto) — 10 dia(s) na lista. produzido a cada corrida e lido por nenhum robô — hoje só olho humano (Jarbas no chat) consome este arquivo

## 3 · Impacto com leitor

- O relatório de impacto foi consumido: **63** pedido(s) de releitura gerados a partir dos sinais de mudança (fila, origem "impacto"). O relatório deixa de ser órfão na prática: tem um consumidor com trabalho. (A torre pode continuar listando-o até o mapa de fluxo dela ser atualizado — decisão do Jarbas.)

## 4 · Conferência de contas (diretório)

- Montadas recalculadas das fichas: **772**.
- O resumo do montador confere com a recalculagem independente, campo a campo.

## 5 · Pilha velha e duplicatas

- Estacionados das estações: 16; de procedimentos: 21 (destes, 21 sem data gravada — idade não calculável, declarado).
- **Acima de 7 dias: 4** — atenção:
  - 道の駅 やどりきテラス　清流の里 (神奈川県足柄上郡松田町) (dificeis.json (estações)) — 9 dia(s), motivo OUTRO, desde 2026-12-04.
  - 道の駅 かわうち湖 (青森県むつ市) (dificeis.json (estações)) — 9 dia(s), motivo OUTRO, desde 2026-12-04.
  - 道の駅 いまべつ (青森県東津軽郡今別町) (dificeis.json (estações)) — 9 dia(s), motivo OUTRO, desde 2026-12-04.
  - 道の駅 こどまり (青森県北津軽郡中泊町) (dificeis.json (estações)) — 8 dia(s), motivo OUTRO, desde 2026-12-05.
- Duplicatas no dataset (chave (fato, url) do empacotador): **0** chave(s) repetida(s) em 0 linha(s).

## Fila de releitura

- Pendentes: **66** · resolvidos acumulados: 81 (lista completa em faxina/fila-releitura.json — as ondas não a consomem automaticamente; quem enfileira é o Jarbas).
  - [impacto] 六合 · flip de veredito gravado pelo vigia (六合): status: nao → nao_diz · desde 2026-12-03
  - [mojibake] MICHINOEKI KAMINOKUNI MONJU · citacao_quebrada:caractere_de_substituicao · desde 2026-12-05
  - [mojibake] MICHINOEKI KAMINOKUNI MONJU · citacao_quebrada:caractere_de_substituicao · desde 2026-12-05
  - [mojibake] 道の駅木更津 うまくたの里 · citacao_quebrada:caractere_de_substituicao · desde 2026-12-05
  - [impacto] 村田 · flip de veredito gravado pelo vigia (道の駅村田): closed: nao_diz → nao · desde 2026-12-07
  - [impacto] 道の駅村田 · flip de veredito gravado pelo vigia (道の駅村田): closed: nao_diz → nao · desde 2026-12-07
  - [impacto] 道の駅 村田（愛称：歴史と蔵とふれあいの里） · flip de veredito gravado pelo vigia (道の駅 村田（愛称：歴史と蔵とふれあいの里）): closed: nao → nao_diz · desde 2026-12-07
  - [impacto] 虹の湖 · flip de veredito gravado pelo vigia (虹の湖): closed: nao → sim · desde 2026-12-07
  - [impacto] 道の駅村田 · flip de veredito gravado pelo vigia (道の駅村田): closed: nao_diz → nao · desde 2026-12-07
  - [impacto] 新郷グリーンパーク · flip de veredito gravado pelo vigia (新郷グリーンパーク): onsen: nao_diz → sim · desde 2026-12-07
  - [impacto] むつ市役所 · flip de veredito gravado pelo vigia (むつ市役所): closed: nao → nao_diz · desde 2026-12-07
  - [impacto] 道の駅村田 物産交流センター · flip de veredito gravado pelo vigia (道の駅村田 物産交流センター): closed: nao → nao_diz · desde 2026-12-07
  - [impacto] RVパークライト道の駅三滝堂 · flip de veredito gravado pelo vigia (RVパークライト道の駅三滝堂): car_sleep: nao → nao_diz · desde 2026-12-07
  - [impacto] さんさん南三陸 · flip de veredito gravado pelo vigia (南三陸観光ポータルサイト): dog: nao_diz → sim; closed: nao_diz → nao · desde 2026-12-07
  - [impacto] 雪のふるさと　やすづか · flip de veredito gravado pelo vigia (雪のふるさと　やすづか): onsen: sim → nao_diz · desde 2026-12-07
  - [impacto] 道の駅・さんさん南三陸 · flip de veredito gravado pelo vigia (道の駅・さんさん南三陸): closed: nao_diz → nao · desde 2026-12-07
  - [impacto] 大崎耕土 · flip de veredito gravado pelo vigia (大崎耕土): closed: nao → nao_diz · desde 2026-12-07
  - [impacto] 星野リゾート 奥入瀬渓流ホテル · flip de veredito gravado pelo vigia (星野リゾート 奥入瀬渓流ホテル): onsen: sim → nao_diz; dog: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-09
  - [mojibake] Ayame · citacao_quebrada:caractere_de_substituicao · desde 2026-12-11
  - [impacto] トーサムグリーンパーク · flip de veredito gravado pelo vigia (トーサムグリーンパーク): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 花と緑と安らぎの湯　東和温泉 · flip de veredito gravado pelo vigia (花と緑と安らぎの湯　東和温泉): onsen: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅つる · flip de veredito gravado pelo vigia (道の駅つる): car_sleep: sim → nao_diz · desde 2026-12-13
  - [impacto] なみおか · flip de veredito gravado pelo vigia (道の駅なみおか「アップルヒル」): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅なみおか「アップルヒル」 · flip de veredito gravado pelo vigia (道の駅なみおか「アップルヒル」): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] よこはま · flip de veredito gravado pelo vigia (道の駅よこはま菜の花プラザ): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅よこはま菜の花プラザ · flip de veredito gravado pelo vigia (道の駅よこはま菜の花プラザ): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] yamase dofukan · flip de veredito gravado pelo vigia (yamase dofukan): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] ふれあい宿舎　グリーンテージ · flip de veredito gravado pelo vigia (ふれあい宿舎　グリーンテージ): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅いかりがせき 関の庄(せきのしょう)温泉 御仮屋御殿(おかりやごてん) · flip de veredito gravado pelo vigia (道の駅いかりがせき 関の庄(せきのしょう)温泉 御仮屋御殿(おかりやごてん)): onsen: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅いかりがせき　「津軽関の庄」 · flip de veredito gravado pelo vigia (道の駅いかりがせき　「津軽関の庄」): closed: nao_diz → nao · desde 2026-12-13
  - [impacto] とうわ · flip de veredito gravado pelo vigia (道の駅「とうわ」): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅「とうわ」 · flip de veredito gravado pelo vigia (道の駅「とうわ」): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] のだ · flip de veredito gravado pelo vigia (道の駅「のだ」): car_sleep: nao_diz → sim · desde 2026-12-13
  - [impacto] 道の駅「のだ」 · flip de veredito gravado pelo vigia (道の駅「のだ」): car_sleep: nao_diz → sim · desde 2026-12-13
  - [impacto] 道の駅「紫波」 · flip de veredito gravado pelo vigia (道の駅「紫波」): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅たいらだて · flip de veredito gravado pelo vigia (道の駅たいらだて): closed: nao_diz → sim · desde 2026-12-13
  - [impacto] みんまや · flip de veredito gravado pelo vigia (道の駅みんまや): closed: nao_diz → nao · desde 2026-12-13
  - [impacto] 道の駅みんまや · flip de veredito gravado pelo vigia (道の駅みんまや): closed: nao_diz → nao · desde 2026-12-13
  - [impacto] 世界自然遺産「白神山地」十二湖（青森県・深浦町）十二湖駐車場 · flip de veredito gravado pelo vigia (世界自然遺産「白神山地」十二湖（青森県・深浦町）十二湖駐車場): onsen: nao → nao_diz; closed: nao → nao_diz · desde 2026-12-13
  - [impacto] シートピアなあど · flip de veredito gravado pelo vigia (シートピアなあど): closed: sim → nao · desde 2026-12-13
  - [impacto] ろくのへ · flip de veredito gravado pelo vigia (道の駅 ろくのへ(六戸町)): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅 ろくのへ(六戸町) · flip de veredito gravado pelo vigia (道の駅 ろくのへ(六戸町)): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道後温泉 · flip de veredito gravado pelo vigia (道後温泉): onsen: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道後温泉 · flip de veredito gravado pelo vigia (道後温泉): onsen: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 花巻市 · flip de veredito gravado pelo vigia (花巻市): onsen: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-13
  - [impacto] みやもり · flip de veredito gravado pelo vigia (道の駅みやもり): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅みやもり · flip de veredito gravado pelo vigia (道の駅みやもり): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 十和田市役所 · flip de veredito gravado pelo vigia (十和田市役所): closed: nao → nao_diz · desde 2026-12-13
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
  - [impacto] 道の駅 とわだぴあ · flip de veredito gravado pelo vigia (道の駅 とわだぴあ): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 六戸町 · flip de veredito gravado pelo vigia (六戸町): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] さんのへ · flip de veredito gravado pelo vigia (道の駅さんのへ): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅さんのへ · flip de veredito gravado pelo vigia (道の駅さんのへ): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] ラ・フランス温泉館ホテルゆらら天然温泉 · flip de veredito gravado pelo vigia (ラ・フランス温泉館ホテルゆらら天然温泉): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 横浜町 · flip de veredito gravado pelo vigia (横浜町): closed: nao → nao_diz · desde 2026-12-13
  - [impacto] 道の駅ゆ～さ浅虫 · flip de veredito gravado pelo vigia (道の駅ゆ～さ浅虫): onsen: sim → nao_diz · desde 2026-12-13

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
