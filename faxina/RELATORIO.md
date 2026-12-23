# FAXINA — relatório da ronda

_Rodada de 2026-12-23 14:24 JST — robô determinístico, zero olho. O faxineiro NUNCA apaga nada: quarentena marcada, fila e relatório. Deleção é decisão humana._

## 1 · Texto quebrado (mojibake)

- Citações varridas: **3311** em 36 arquivo(s).
- Citações quebradas achadas nesta ronda: **4** — foram para a quarentena (faxina/quarentena.json) e geraram pedido de releitura. Os fatos de origem NÃO foram alterados.
  - `facts.json` · MICHINOEKI KAMINOKUNI MONJU · caractere_de_substituicao · “10:00�`19:30(4�`10��)/10:00�`18:30(11�`3��)”
  - `facts.json` · MICHINOEKI KAMINOKUNI MONJU · caractere_de_substituicao · “10:00�`19:30(4�`10��)/10:00�`18:30(11�`3��)”
  - `facts.json` · Joubon no sato · caractere_de_substituicao · “�c�Ǝ��ԁ^9:00�`19:00  �{�̖�؁A�ʕ����A���Y���A�юY���A���H�i����̔�”
  - `facts.json` · 道の駅木更津 うまくたの里 · caractere_de_substituicao · “���˾���ʤ���12/28��1/5�ޤǤ��̿�����ˤ����������ȯ����̳�Ϥ��٤ߤȤʤ�ޤ��� ������Τ���ʸʬ�䤪�䤤�”
- Em quarentena agora: **4** item(ns).

## 2 · Órfãos (torre de controle)

- Órfãos atuais: **1** (idade medida pelo histórico do faxineiro):
  - `dados/relatorio-impacto.json` (produtor: impacto) — 20 dia(s) na lista. produzido a cada corrida e lido por nenhum robô — hoje só olho humano (Jarbas no chat) consome este arquivo

## 3 · Impacto com leitor

- O relatório de impacto foi consumido: **70** pedido(s) de releitura gerados a partir dos sinais de mudança (fila, origem "impacto"). O relatório deixa de ser órfão na prática: tem um consumidor com trabalho. (A torre pode continuar listando-o até o mapa de fluxo dela ser atualizado — decisão do Jarbas.)

## 4 · Conferência de contas (diretório)

- Montadas recalculadas das fichas: **855**.
- **Divergências: 2** (apontadas, NÃO corrigidas à força):
  - `montadas`: o resumo diz **853**, o faxineiro contou **855**.
  - `por_pref.鳥取県`: o resumo diz **0**, o faxineiro contou **2**.

## 5 · Pilha velha e duplicatas

- Estacionados das estações: 54; de procedimentos: 21 (destes, 21 sem data gravada — idade não calculável, declarado).
- **Acima de 7 dias: 6** — atenção:
  - 道の駅 やどりきテラス　清流の里 (神奈川県足柄上郡松田町) (dificeis.json (estações)) — 19 dia(s), motivo OUTRO, desde 2026-12-04.
  - 道の駅 こんだ温泉ぬくもりの郷 (兵庫県丹波篠山市) (dificeis.json (estações)) — 16 dia(s), motivo OUTRO, desde 2026-12-07.
  - Onsen em Nagano (dificeis.json (estações)) — 12 dia(s), motivo TEMPO, desde 2026-12-11.
  - 道の駅 おくとろ (和歌山県東牟婁郡北山村) (dificeis.json (estações)) — 9 dia(s), motivo OUTRO, desde 2026-12-14.
  - 道の駅 水の郷日高川　龍游 (和歌山県田辺市) (dificeis.json (estações)) — 9 dia(s), motivo OUTRO, desde 2026-12-14.
  - 道の駅 明恵ふるさと館 (和歌山県有田郡有田川町) (dificeis.json (estações)) — 9 dia(s), motivo OUTRO, desde 2026-12-14.
- Duplicatas no dataset (chave (fato, url) do empacotador): **0** chave(s) repetida(s) em 0 linha(s).

## Fila de releitura

- Pendentes: **74** · resolvidos acumulados: 199 (lista completa em faxina/fila-releitura.json — as ondas não a consomem automaticamente; quem enfileira é o Jarbas).
  - [mojibake] Joubon no sato · citacao_quebrada:caractere_de_substituicao · desde 2026-12-03
  - [mojibake] MICHINOEKI KAMINOKUNI MONJU · citacao_quebrada:caractere_de_substituicao · desde 2026-12-05
  - [mojibake] MICHINOEKI KAMINOKUNI MONJU · citacao_quebrada:caractere_de_substituicao · desde 2026-12-05
  - [mojibake] 道の駅木更津 うまくたの里 · citacao_quebrada:caractere_de_substituicao · desde 2026-12-05
  - [impacto] 釈迦の霊泉（奈女沢温泉） · flip de veredito gravado pelo vigia (釈迦の霊泉（奈女沢温泉）): closed: nao → nao_diz · desde 2026-12-07
  - [impacto] 道の駅 甘楽 · flip de veredito gravado pelo vigia (道の駅 甘楽): status: nao_diz → nao · desde 2026-12-07
  - [impacto] こすげ · flip de veredito gravado pelo vigia (道の駅こすげ): closed: nao → nao_diz · desde 2026-12-21
  - [impacto] 道の駅こすげ · flip de veredito gravado pelo vigia (道の駅こすげ): closed: nao → nao_diz · desde 2026-12-21
  - [impacto] こぶちさわ · flip de veredito gravado pelo vigia (道の駅こぶちさわ): car_sleep: nao → nao_diz · desde 2026-12-21
  - [impacto] 道の駅こぶちさわ · flip de veredito gravado pelo vigia (道の駅こぶちさわ): car_sleep: nao → nao_diz · desde 2026-12-21
  - [impacto] つる · flip de veredito gravado pelo vigia (道の駅つる): car_sleep: sim → nao_diz · desde 2026-12-21
  - [impacto] 道の駅つる · flip de veredito gravado pelo vigia (道の駅つる): car_sleep: sim → nao_diz · desde 2026-12-21
  - [impacto] しらね · flip de veredito gravado pelo vigia (道の駅しらね): onsen: nao → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] 道の駅しらね · flip de veredito gravado pelo vigia (道の駅しらね): onsen: nao → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] かつやま · flip de veredito gravado pelo vigia (道の駅かつやま): closed: nao_diz → nao · desde 2026-12-21
  - [impacto] 道の駅かつやま · flip de veredito gravado pelo vigia (道の駅かつやま): closed: nao_diz → nao · desde 2026-12-21
  - [impacto] 道の駅どうし · flip de veredito gravado pelo vigia (道の駅どうし): closed: nao → nao_diz · desde 2026-12-21
  - [impacto] たばやま · flip de veredito gravado pelo vigia (丹波山温泉 のめこい湯 道の駅たばやま): onsen: nao_diz → sim · desde 2026-12-21
  - [impacto] 丹波山温泉 のめこい湯 道の駅たばやま · flip de veredito gravado pelo vigia (丹波山温泉 のめこい湯 道の駅たばやま): onsen: nao_diz → sim · desde 2026-12-21
  - [impacto] とよとみ · flip de veredito gravado pelo vigia (道の駅 とよとみ): closed: nao → nao_diz · desde 2026-12-21
  - [impacto] 道の駅 とよとみ · flip de veredito gravado pelo vigia (道の駅 とよとみ): closed: nao → nao_diz · desde 2026-12-21
  - [impacto] 道の駅　甘楽 · flip de veredito gravado pelo vigia (道の駅　甘楽): status: nao → nao_diz · desde 2026-12-21
  - [impacto] 花の三聖苑伊豆松崎 · flip de veredito gravado pelo vigia (花の三聖苑伊豆松崎): onsen: nao → nao_diz · desde 2026-12-21
  - [impacto] 花の三聖苑伊豆松崎 · flip de veredito gravado pelo vigia (花の三聖苑伊豆松崎): onsen: nao → nao_diz · desde 2026-12-21
  - [impacto] 宇津ノ谷峠（静岡側） · flip de veredito gravado pelo vigia (宇津ノ谷峠（静岡側）): closed: sim → nao · desde 2026-12-21
  - [impacto] 天竜相津　花桃の里 · flip de veredito gravado pelo vigia (天竜相津花桃の里): closed: nao_diz → nao · desde 2026-12-21
  - [impacto] 天竜相津花桃の里 · flip de veredito gravado pelo vigia (天竜相津花桃の里): closed: nao_diz → nao · desde 2026-12-21
  - [impacto] 伊豆のへそ · flip de veredito gravado pelo vigia (伊豆のへそ): closed: nao → nao_diz · desde 2026-12-21
  - [impacto] 伊豆のへそ · flip de veredito gravado pelo vigia (伊豆のへそ): closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=3 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): onsen: nao_diz → sim; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=4 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=1 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): onsen: nao_diz → sim; car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=11 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): onsen: nao_diz → sim; car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=13 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): onsen: nao_diz → sim; car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=14 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): onsen: nao_diz → sim; car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=16 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): onsen: sim → nao_diz; car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=17 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): onsen: nao_diz → sim; car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=18 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=2 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=20 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=21 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): onsen: sim → nao_diz; car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=5 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=6 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=7 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): onsen: sim → nao_diz; car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=8 · flip de veredito gravado pelo vigia (道の駅よしおか温泉): onsen: sim → nao_diz; car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] 花かげの郷まきおか · flip de veredito gravado pelo vigia (道の駅よしおか温泉): car_sleep: sim → nao_diz; closed: nao → nao_diz · desde 2026-12-21
  - [impacto] しもべ · flip de veredito gravado pelo vigia (道の駅しもべ［下部農村文化公園］): car_sleep: nao_diz → sim · desde 2026-12-21
  - [impacto] 道の駅しもべ［下部農村文化公園］ · flip de veredito gravado pelo vigia (道の駅しもべ［下部農村文化公園］): car_sleep: nao_diz → sim · desde 2026-12-21
  - [impacto] みのぶ · flip de veredito gravado pelo vigia (道の駅みのぶ): closed: nao → nao_diz · desde 2026-12-21
  - [impacto] 道の駅みのぶ · flip de veredito gravado pelo vigia (道の駅みのぶ): closed: nao → nao_diz · desde 2026-12-21
  - [impacto] 知床食堂 · flip de veredito gravado pelo vigia (知床食堂): status: nao → nao_diz · desde 2026-12-21
  - [impacto] にらさき · flip de veredito gravado pelo vigia (道の駅にらさき): dog: nao_diz → sim · desde 2026-12-21
  - [impacto] 道の駅にらさき · flip de veredito gravado pelo vigia (道の駅にらさき): dog: nao_diz → sim · desde 2026-12-21
  - [impacto] 茶臼山高原 · flip de veredito gravado pelo vigia (茶臼山高原): closed: nao_diz → nao · desde 2026-12-23
  - [impacto] 鳳来三河三石 · flip de veredito gravado pelo vigia (鳳来三河三石): onsen: nao_diz → sim · desde 2026-12-23
  - [impacto] 鳳来三河三石 · flip de veredito gravado pelo vigia (鳳来三河三石): onsen: nao_diz → sim · desde 2026-12-23
  - [impacto] デンパーク安城 · flip de veredito gravado pelo vigia (デンパーク安城): closed: sim → nao · desde 2026-12-23
  - [impacto] デンパーク安城 · flip de veredito gravado pelo vigia (デンパーク安城): closed: sim → nao · desde 2026-12-23
  - [impacto] 瀬戸しなの · flip de veredito gravado pelo vigia (道の駅瀬戸しなの): closed: nao_diz → nao · desde 2026-12-23
  - [impacto] 道の駅瀬戸しなの · flip de veredito gravado pelo vigia (道の駅瀬戸しなの): closed: nao_diz → nao · desde 2026-12-23
  - [impacto] マチテラス日進 · flip de veredito gravado pelo vigia (マチテラス日進): closed: nao → nao_diz · desde 2026-12-23
  - [impacto] マチテラス日進 · flip de veredito gravado pelo vigia (マチテラス日進): closed: nao → nao_diz · desde 2026-12-23
  - [impacto] 飯高駅 · flip de veredito gravado pelo vigia (飯高駅): car_sleep: nao_diz → sim · desde 2026-12-23
  - [impacto] 飯高駅 · flip de veredito gravado pelo vigia (飯高駅): car_sleep: nao_diz → sim · desde 2026-12-23
  - [impacto] パーク七里御浜 · flip de veredito gravado pelo vigia (パーク七里御浜): closed: nao_diz → nao · desde 2026-12-23
  - [impacto] パーク七里御浜 · flip de veredito gravado pelo vigia (パーク七里御浜): closed: nao_diz → nao · desde 2026-12-23
  - [impacto] 伊勢志摩 · flip de veredito gravado pelo vigia (道の駅 伊勢志摩): closed: nao → nao_diz · desde 2026-12-23
  - [impacto] 道の駅 伊勢志摩 · flip de veredito gravado pelo vigia (道の駅 伊勢志摩): closed: nao → nao_diz · desde 2026-12-23
  - [impacto] 風のマルシェ　御前崎 · flip de veredito gravado pelo vigia (風のマルシェ御前崎): closed: nao_diz → nao · desde 2026-12-23
  - [impacto] 風のマルシェ御前崎 · flip de veredito gravado pelo vigia (風のマルシェ御前崎): closed: nao_diz → nao · desde 2026-12-23
  - [impacto] くるら戸田 · flip de veredito gravado pelo vigia (くるら戸田): onsen: nao_diz → sim · desde 2026-12-23
  - [impacto] くるら戸田 · flip de veredito gravado pelo vigia (くるら戸田): onsen: nao_diz → sim · desde 2026-12-23
  - [impacto] ゆとりえせとや · flip de veredito gravado pelo vigia (ゆとりえせとや): onsen: nao_diz → sim · desde 2026-12-23
  - [impacto] ゆとりえせとや · flip de veredito gravado pelo vigia (ゆとりえせとや): onsen: nao_diz → sim · desde 2026-12-23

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
| 2026-12-11T10:23 | 7 | 60 | 66 | 1 | 0 |
| 2026-12-13T10:31 | 4 | 63 | 66 | 1 | 0 |
| 2026-12-15T10:25 | 4 | 67 | 71 | 1 | 0 |
| 2026-12-16T09:06 | 4 | 67 | 70 | 1 | 0 |
| 2026-12-17T14:11 | 4 | 67 | 70 | 1 | 2 |
| 2026-12-19T13:30 | 5 | 67 | 71 | 1 | 2 |
| 2026-12-21T13:45 | 4 | 64 | 68 | 1 | 2 |
| 2026-12-23T14:24 | 4 | 70 | 74 | 1 | 2 |
