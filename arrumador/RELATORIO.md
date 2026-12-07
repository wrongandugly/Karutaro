# ARRUMADOR — relatório da corrida

_Corrida de 2026-12-07T09:59:42+09:00 (JST) — o arrumador executa os consertos da fila do faxineiro (`faxina/fila-releitura.json`). Regras de ouro: nunca apaga; correção é fato novo com procedência ou estado novo na fila; citação quebrada só se resolve relendo a fonte._

- Pendentes na fila ao abrir: **66** · processados: **25** · consertados: **3** · conferidos sem mudança: **11** · restantes: **52**
- Leituras de fonte: 21 · chamadas de olho: 0 (teto 0) · teto de itens: 25

## Consertados

- **道の駅そべつ** (mojibake, facts.json)
  - antes: `9:00�`17�F30�@`
  - depois: `9:00～17：30`
- **道の駅そべつ** (mojibake, dados/dataset-v1.jsonl)
  - antes: `9:00�`17�F30�@`
  - depois: `9:00～17：30`
- **知床羅臼町観光協会** (impacto, https://rausu-shiretoko.com/)
  - antes: `flip de veredito gravado pelo vigia (今日の相泊温泉): status: nao → nao_diz`
  - depois: `status: fonte voltou a dizer 'sim' (marcador literal) — fato novo em correcoes.json`

## Conferidos sem mudança

- **芦北町立星野富弘美術館** (http://hoshino-museum.com/category/%E3%81%8A%E7%9F%A5%E3%82%89%E3%81%9B/) — status: releitura consistente com 'nao_diz'
- **村田** (http://muratamachi.info/) — closed: releitura consistente com 'nao'
- **道の駅村田** (http://muratamachi.info/) — closed: releitura consistente com 'nao'
- **道の駅そべつ** (http://sobetsu-fp.co.jp/shisetu01.html) — status: releitura consistente com 'nao'
- **かつら** (http://www.m-katsura.com/) — onsen: releitura consistente com 'nao_diz'
- **道の駅かつら** (http://www.m-katsura.com/) — onsen: releitura consistente com 'nao_diz'
- **道の駅 村田（愛称：歴史と蔵とふれあいの里）** (http://www.town.murata.miyagi.jp/kanko/kankou_shisetsu/michinoeki/index.html) — closed: releitura consistente com 'nao_diz'
- **道の駅　『横綱の里ふくしま』** (https://be-happy-fukushima.com/attractions/michinoeki/) — onsen: releitura consistente com 'sim'
- **虹の湖** (https://goodones.jp/station/niji-no-ko/) — closed: releitura consistente com 'sim'
- **虹の湖** (https://goodones.jp/station/niji-no-ko/) — closed: releitura consistente com 'sim'
- **道の駅村田** (https://muratamachi.info/) — closed: releitura consistente com 'nao'

## Os que ficam (com o motivo)

- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, dados/dataset-v1.jsonl) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **道の駅木更津 うまくたの里** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **道の駅木更津 うまくたの里** (mojibake, dados/dataset-v1.jsonl) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **https://ameblo.jp/george-itagoshi/entry-12898620559.html** (impacto, https://ameblo.jp/george-itagoshi/entry-12898620559.html) — onsen: divergência mole ('sim') — registrada, item fica; status: releitura consistente com 'nao'
- **https://goldsky.biz/romainkaidoushosanbetsu/** (impacto, https://goldsky.biz/romainkaidoushosanbetsu/) — onsen: divergência mole ('sim') — registrada, item fica; shachuhaku: divergência mole ('sim') — registrada, item fica
- **上野** (impacto, https://goodones.jp/station/ueno/) — closed: divergência mole ('nao') — registrada, item fica
- **釈迦の霊泉（奈女沢温泉）** (impacto, https://gunma-kanko.jp/spots/400) — onsen: divergência mole ('sim') — registrada, item fica
- **道の駅自然体感しむかっぷ** (impacto, https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E8%87%AA%E7%84%B6%E4%BD%93%E6%84%9F%E3%81%97%E3%82%80%E3%81%8B%E3%81%A3%E3%81%B7) — status: releitura sem evidência pro veredito 'nao' — inconclusivo
- **枇杷の湯** (impacto, https://oyakotabimap.com/nagano_onsen/) — criancas: sem marcador determinístico nesta v1 — requer o leitor da família
- **道の駅 甘楽** (impacto, https://safari.co.jp/spot/michinoeki-kanra/) — teto de itens da corrida — fica pra próxima
- **新郷グリーンパーク** (impacto, https://shingo-go.com/facilities/) — teto de itens da corrida — fica pra próxima
- **https://tabelog.com/gunma/A1005/A100501/10015978/** (impacto, https://tabelog.com/gunma/A1005/A100501/10015978/) — teto de itens da corrida — fica pra próxima
- **https://takikawa.mypl.net/shop/00000358063/** (impacto, https://takikawa.mypl.net/shop/00000358063/) — teto de itens da corrida — fica pra próxima
- **たくみの里** (impacto, https://takuminosato.jp/) — teto de itens da corrida — fica pra próxima
- **https://tokubai.co.jp/%E9%81%93%E3%81%AE%E9%A7%85/126239** (impacto, https://tokubai.co.jp/%E9%81%93%E3%81%AE%E9%A7%85/126239) — teto de itens da corrida — fica pra próxima
- **むつ市役所** (impacto, https://www.city.mutsu.lg.jp/bunka/nihonichi/michinoeki_kawauchiko.html) — teto de itens da corrida — fica pra próxima
- **倉渕** (impacto, https://www.city.takasaki.gunma.jp/page/5658.html) — teto de itens da corrida — fica pra próxima
- **米山** (impacto, https://www.city.tome.miyagi.jp/kanko/tourism/chisanchisho/suisinnten/shop_129.html) — teto de itens da corrida — fica pra próxima
- **道の駅米山　ふる里センターY・Y** (impacto, https://www.city.tome.miyagi.jp/kanko/tourism/chisanchisho/suisinnten/shop_129.html) — teto de itens da corrida — fica pra próxima
- **道の駅村田 物産交流センター** (impacto, https://www.instagram.com/michinoekimurata/) — teto de itens da corrida — fica pra próxima
- **さとみ** (impacto, https://www.kanko-hitachiota.com/page/page001945.html) — teto de itens da corrida — fica pra próxima
- **道の駅さとみ** (impacto, https://www.kanko-hitachiota.com/page/page001945.html) — teto de itens da corrida — fica pra próxima
- **道の駅よしおか温泉** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=0&single_name=0) — teto de itens da corrida — fica pra próxima
- **道の駅よしおか温泉** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=0&single_name=3) — teto de itens da corrida — fica pra próxima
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

As correções completas, com procedência, estão em `arrumador/correcoes.json`; os estados da fila, em `faxina/fila-releitura.json` (nada é removido — resolvido é estado, não deleção).
