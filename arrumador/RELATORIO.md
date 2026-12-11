# ARRUMADOR — relatório da corrida

_Corrida de 2026-12-11T13:36:13+09:00 (JST) — o arrumador executa os consertos da fila do faxineiro (`faxina/fila-releitura.json`). Regras de ouro: nunca apaga; correção é fato novo com procedência ou estado novo na fila; citação quebrada só se resolve relendo a fonte._

- Pendentes na fila ao abrir: **54** · processados: **25** · consertados: **1** · conferidos sem mudança: **4** · restantes: **49**
- Leituras de fonte: 22 · chamadas de olho: 0 (teto 0) · teto de itens: 25

## Consertados

- **むつ市役所** (impacto, https://www.city.mutsu.lg.jp/bunka/nihonichi/michinoeki_kawauchiko.html)
  - antes: `flip de veredito gravado pelo vigia (むつ市役所): closed: nao → nao_diz`
  - depois: `closed: fonte voltou a dizer 'sim' (marcador literal) — fato novo em correcoes.json`

## Conferidos sem mudança

- **新郷グリーンパーク** (https://shingo-go.com/facilities/) — onsen: releitura consistente com 'sim'
- **倉渕** (https://www.city.takasaki.gunma.jp/page/5658.html) — onsen: releitura consistente com 'sim'; closed: releitura consistente com 'nao_diz'
- **さとみ** (https://www.kanko-hitachiota.com/page/page001945.html) — dog: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **道の駅さとみ** (https://www.kanko-hitachiota.com/page/page001945.html) — dog: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'

## Os que ficam (com o motivo)

- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, dados/dataset-v1.jsonl) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **道の駅木更津 うまくたの里** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **道の駅木更津 うまくたの里** (mojibake, dados/dataset-v1.jsonl) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **Ayame** (mojibake, facts.json) — fonte não respondeu na releitura: HTTP Error 403: Forbidden
- **https://ameblo.jp/george-itagoshi/entry-12898620559.html** (impacto, https://ameblo.jp/george-itagoshi/entry-12898620559.html) — onsen: divergência mole ('sim') — registrada, item fica; status: releitura consistente com 'nao'
- **https://goldsky.biz/romainkaidoushosanbetsu/** (impacto, https://goldsky.biz/romainkaidoushosanbetsu/) — onsen: divergência mole ('sim') — registrada, item fica; shachuhaku: divergência mole ('sim') — registrada, item fica
- **上野** (impacto, https://goodones.jp/station/ueno/) — closed: divergência mole ('nao') — registrada, item fica
- **釈迦の霊泉（奈女沢温泉）** (impacto, https://gunma-kanko.jp/spots/400) — onsen: divergência mole ('sim') — registrada, item fica
- **道の駅自然体感しむかっぷ** (impacto, https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E8%87%AA%E7%84%B6%E4%BD%93%E6%84%9F%E3%81%97%E3%82%80%E3%81%8B%E3%81%A3%E3%81%B7) — status: releitura sem evidência pro veredito 'nao' — inconclusivo
- **枇杷の湯** (impacto, https://oyakotabimap.com/nagano_onsen/) — criancas: sem marcador determinístico nesta v1 — requer o leitor da família
- **道の駅 甘楽** (impacto, https://safari.co.jp/spot/michinoeki-kanra/) — status: divergência mole ('nao') — registrada, item fica
- **https://takikawa.mypl.net/shop/00000358063/** (impacto, https://takikawa.mypl.net/shop/00000358063/) — onsen: divergência mole ('sim') — registrada, item fica; shachuhaku: releitura consistente com 'nao_diz'; dog: releitura consistente com 'nao_diz'; status: divergência mole ('nao') — registrada, item fica
- **たくみの里** (impacto, https://takuminosato.jp/) — dog: releitura sem evidência pro veredito 'sim' — inconclusivo; closed: releitura consistente com 'nao_diz'
- **米山** (impacto, https://www.city.tome.miyagi.jp/kanko/tourism/chisanchisho/suisinnten/shop_129.html) — closed: divergência mole ('nao') — registrada, item fica
- **道の駅米山　ふる里センターY・Y** (impacto, https://www.city.tome.miyagi.jp/kanko/tourism/chisanchisho/suisinnten/shop_129.html) — closed: divergência mole ('nao') — registrada, item fica
- **道の駅村田 物産交流センター** (impacto, https://www.instagram.com/michinoekimurata/) — fonte não respondeu na releitura: HTTP Error 429: Too Many Requests
- **道の駅よしおか温泉** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=0&single_name=0) — car_sleep: releitura consistente com 'nao_diz'; closed: divergência mole ('nao') — registrada, item fica
- **道の駅よしおか温泉** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=0&single_name=3) — car_sleep: releitura consistente com 'nao_diz'; closed: divergência mole ('nao') — registrada, item fica
- **道の駅よしおか温泉** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=0&single_name=4) — teto de itens da corrida — fica pra próxima
- **道の駅よしおか温泉** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=0&single_name=5) — teto de itens da corrida — fica pra próxima
- **道の駅よしおか温泉** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=0&single_name=6) — teto de itens da corrida — fica pra próxima
- **道の駅よしおか温泉** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=0&single_name=7) — teto de itens da corrida — fica pra próxima
- **道の駅よしおか温泉** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=0&single_name=8) — teto de itens da corrida — fica pra próxima
- **道の駅よしおか温泉** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=0&single_name=9) — teto de itens da corrida — fica pra próxima
- **路田里はなやま** (impacto, https://www.kuriharacity.jp/w018/020/010/060/140/40811.html) — teto de itens da corrida — fica pra próxima
- **道の駅 はなやま** (impacto, https://www.kuriharacity.jp/w018/020/010/060/140/40811.html) — teto de itens da corrida — fica pra próxima
- **RVパーク 道の駅尾瀬かたしな** (impacto, https://www.kurumatabi.com/park/rvpark/1172.html) — teto de itens da corrida — fica pra próxima
- **RVパークライト道の駅三滝堂** (impacto, https://www.kurumatabi.com/park/rvpark/764.html) — teto de itens da corrida — fica pra próxima
- **さんさん南三陸** (impacto, https://www.m-kankou.jp/view_spot/250156.html/) — teto de itens da corrida — fica pra próxima
- **南三陸観光ポータルサイト** (impacto, https://www.m-kankou.jp/view_spot/250156.html/) — teto de itens da corrida — fica pra próxima
- **雪のふるさと　やすづか** (impacto, https://www.michi-no-eki.jp/stations/view/442) — teto de itens da corrida — fica pra próxima
- **風の丘米山** (impacto, https://www.michi-no-eki.jp/stations/views/19218) — teto de itens da corrida — fica pra próxima
- **黒井山グリーンパーク** (impacto, https://www.michi-no-eki.jp/stations/views/19562) — teto de itens da corrida — fica pra próxima
- **ごか** (impacto, https://www.michinoeki-goka.jp/) — teto de itens da corrida — fica pra próxima
- **道の駅ごか** (impacto, https://www.michinoeki-goka.jp/) — teto de itens da corrida — fica pra próxima
- **道の駅・路田里（ろうたりい）はなやま** (impacto, https://www.michinoeki-tohoku.com/michinoeki/miyagi/184) — teto de itens da corrida — fica pra próxima
- **道の駅・米山** (impacto, https://www.michinoeki-tohoku.com/michinoeki/miyagi/194) — teto de itens da corrida — fica pra próxima
- **道の駅・さんさん南三陸** (impacto, https://www.michinoeki-tohoku.com/michinoeki/miyagi/226) — teto de itens da corrida — fica pra próxima
- **大崎耕土** (impacto, https://www.michinoekiosaki.jp/) — teto de itens da corrida — fica pra próxima
- **宮城県庁** (impacto, https://www.pref.miyagi.jp/soshiki/et-tmsgsin-n/cyokubaijyo-t-furusatosentayy.html) — teto de itens da corrida — fica pra próxima
- **さかい** (impacto, https://www.sakaimachi.co.jp/) — teto de itens da corrida — fica pra próxima
- **道の駅さかい** (impacto, https://www.sakaimachi.co.jp/) — teto de itens da corrida — fica pra próxima
- **道の駅 甘楽** (impacto, https://www.tabirai.net/localinfo/article/article-36497/) — teto de itens da corrida — fica pra próxima
- **Joubon no sato** (impacto, https://www.thr.mlit.go.jp/road/koutsu/roadstation/miyagi/mi10.html) — teto de itens da corrida — fica pra próxima
- **星野リゾート 奥入瀬渓流ホテル** (impacto, https://hoshinoresorts.com/ja/hotels/oirasekeiryu/) — teto de itens da corrida — fica pra próxima
- **しもにた** (impacto, https://tabelog.com/gunma/A1005/A100501/10015978/) — teto de itens da corrida — fica pra próxima
- **道の駅 しもにた** (impacto, https://tabelog.com/gunma/A1005/A100501/10015978/) — teto de itens da corrida — fica pra próxima

As correções completas, com procedência, estão em `arrumador/correcoes.json`; os estados da fila, em `faxina/fila-releitura.json` (nada é removido — resolvido é estado, não deleção).
