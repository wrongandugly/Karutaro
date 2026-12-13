# ARRUMADOR — relatório da corrida

_Corrida de 2026-12-13T10:31:53+09:00 (JST) — o arrumador executa os consertos da fila do faxineiro (`faxina/fila-releitura.json`). Regras de ouro: nunca apaga; correção é fato novo com procedência ou estado novo na fila; citação quebrada só se resolve relendo a fonte._

- Pendentes na fila ao abrir: **66** · processados: **25** · consertados: **1** · conferidos sem mudança: **12** · restantes: **53**
- Leituras de fonte: 24 · chamadas de olho: 0 (teto 0) · teto de itens: 25

## Consertados

- **むつ市役所** (impacto, https://www.city.mutsu.lg.jp/bunka/nihonichi/michinoeki_kawauchiko.html)
  - antes: `flip de veredito gravado pelo vigia (むつ市役所): closed: nao → nao_diz`
  - depois: `closed: fonte voltou a dizer 'sim' (marcador literal) — fato novo em correcoes.json`

## Conferidos sem mudança

- **村田** (http://muratamachi.info/) — closed: releitura consistente com 'nao'
- **道の駅村田** (http://muratamachi.info/) — closed: releitura consistente com 'nao'
- **道の駅 村田（愛称：歴史と蔵とふれあいの里）** (http://www.town.murata.miyagi.jp/kanko/kankou_shisetsu/michinoeki/index.html) — closed: releitura consistente com 'nao_diz'
- **虹の湖** (https://goodones.jp/station/niji-no-ko/) — closed: releitura consistente com 'sim'
- **道の駅村田** (https://muratamachi.info/) — closed: releitura consistente com 'nao'
- **新郷グリーンパーク** (https://shingo-go.com/facilities/) — onsen: releitura consistente com 'sim'
- **道の駅村田 物産交流センター** (https://www.instagram.com/michinoekimurata/) — closed: releitura consistente com 'nao_diz'
- **道の駅・さんさん南三陸** (https://www.michinoeki-tohoku.com/michinoeki/miyagi/226) — closed: releitura consistente com 'nao'
- **道の駅つる** (https://1000nentsuru.com/) — car_sleep: releitura consistente com 'nao_diz'
- **なみおか** (https://aomori-tourism.com/spot/detail_318.html) — closed: releitura consistente com 'nao_diz'
- **道の駅なみおか「アップルヒル」** (https://aomori-tourism.com/spot/detail_318.html) — closed: releitura consistente com 'nao_diz'
- **よこはま** (https://aomoritravelmap.com/jp/index.php?c=scenic&m=detail&scenic_id=105&column_id=28) — closed: releitura consistente com 'nao_diz'

## Os que ficam (com o motivo)

- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **道の駅木更津 うまくたの里** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **Ayame** (mojibake, facts.json) — fonte não respondeu na releitura: HTTP Error 403: Forbidden
- **六合** (impacto, https://michikeru.com/kuni/) — status: divergência mole ('nao') — registrada, item fica
- **RVパークライト道の駅三滝堂** (impacto, https://www.kurumatabi.com/park/rvpark/764.html) — car_sleep: divergência mole ('sim') — registrada, item fica
- **さんさん南三陸** (impacto, https://www.m-kankou.jp/view_spot/250156.html/) — dog: releitura sem evidência pro veredito 'sim' — inconclusivo; closed: releitura sem evidência pro veredito 'nao' — inconclusivo
- **雪のふるさと　やすづか** (impacto, https://www.michi-no-eki.jp/stations/view/442) — onsen: divergência mole ('sim') — registrada, item fica
- **大崎耕土** (impacto, https://www.michinoekiosaki.jp/) — closed: divergência mole ('nao') — registrada, item fica
- **星野リゾート 奥入瀬渓流ホテル** (impacto, https://hoshinoresorts.com/ja/hotels/oirasekeiryu/) — onsen: divergência mole ('sim') — registrada, item fica; dog: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **トーサムグリーンパーク** (impacto, http://www.tosam.co.jp/) — fonte não respondeu na releitura: HTTP Error 503: Service Unavailable
- **花と緑と安らぎの湯　東和温泉** (impacto, http://www.towa-spa.co.jp/) — onsen: divergência mole ('sim') — registrada, item fica; closed: divergência mole ('nao') — registrada, item fica
- **道の駅よこはま菜の花プラザ** (impacto, https://aomoritravelmap.com/jp/index.php?c=scenic&m=detail&scenic_id=105&column_id=28) — teto de itens da corrida — fica pra próxima
- **yamase dofukan** (impacto, https://dofukan.com/) — teto de itens da corrida — fica pra próxima
- **ふれあい宿舎　グリーンテージ** (impacto, https://greentage.com/?page_id=103) — teto de itens da corrida — fica pra próxima
- **道の駅いかりがせき 関の庄(せきのしょう)温泉 御仮屋御殿(おかりやごてん)** (impacto, https://hirakawa-gurume.com/hirakawa-onsen/okariyagoten) — teto de itens da corrida — fica pra próxima
- **道の駅いかりがせき　「津軽関の庄」** (impacto, https://hirakawa-kankou.com/2025/08/01/michinoeki-ikarigaseki/) — teto de itens da corrida — fica pra próxima
- **とうわ** (impacto, https://iwatetabi.jp/spots/5906/) — teto de itens da corrida — fica pra próxima
- **道の駅「とうわ」** (impacto, https://iwatetabi.jp/spots/5906/) — teto de itens da corrida — fica pra próxima
- **のだ** (impacto, https://iwatetabi.jp/spots/5934/) — teto de itens da corrida — fica pra próxima
- **道の駅「のだ」** (impacto, https://iwatetabi.jp/spots/5934/) — teto de itens da corrida — fica pra próxima
- **道の駅「紫波」** (impacto, https://iwatetabi.jp/spots/5936/) — teto de itens da corrida — fica pra próxima
- **道の駅たいらだて** (impacto, https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E3%81%9F%E3%81%84%E3%82%89%E3%81%A0%E3%81%A6) — teto de itens da corrida — fica pra próxima
- **みんまや** (impacto, https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E3%81%BF%E3%82%93%E3%81%BE%E3%82%84) — teto de itens da corrida — fica pra próxima
- **道の駅みんまや** (impacto, https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E3%81%BF%E3%82%93%E3%81%BE%E3%82%84) — teto de itens da corrida — fica pra próxima
- **世界自然遺産「白神山地」十二湖（青森県・深浦町）十二湖駐車場** (impacto, https://maabou2020.blog.fc2.com/blog-entry-891.html) — teto de itens da corrida — fica pra próxima
- **シートピアなあど** (impacto, https://oasis385.jp/) — teto de itens da corrida — fica pra próxima
- **ろくのへ** (impacto, https://rokunohe.pensions-yoyaku.com/) — teto de itens da corrida — fica pra próxima
- **道の駅 ろくのへ(六戸町)** (impacto, https://rokunohe.pensions-yoyaku.com/) — teto de itens da corrida — fica pra próxima
- **道後温泉** (impacto, https://tsplus.asahi.co.jp/spot/3100110) — teto de itens da corrida — fica pra próxima
- **道後温泉** (impacto, https://tsplus.asahi.co.jp/spot/3500146) — teto de itens da corrida — fica pra próxima
- **花巻市** (impacto, https://www.city.hanamaki.iwate.jp/kanko/oshirase/1018809.html) — teto de itens da corrida — fica pra próxima
- **みやもり** (impacto, https://www.city.tono.iwate.jp/handlers/printcontent.cfm?GroupID=46&ContentID=58387&ThisPageURL=https%3A%2F%2Fwww%2Ecity%2Etono%2Eiwate%2Ejp%2Findex%2Ecfm%2F46%2C58387%2C295%2C586%2Chtml&EntryCode=3811) — teto de itens da corrida — fica pra próxima
- **道の駅みやもり** (impacto, https://www.city.tono.iwate.jp/handlers/printcontent.cfm?GroupID=46&ContentID=58387&ThisPageURL=https%3A%2F%2Fwww%2Ecity%2Etono%2Eiwate%2Ejp%2Findex%2Ecfm%2F46%2C58387%2C295%2C586%2Chtml&EntryCode=3811) — teto de itens da corrida — fica pra próxima
- **十和田市役所** (impacto, https://www.city.towada.lg.jp/) — teto de itens da corrida — fica pra próxima
- **https://www.gltjp.com/ja/directory/item/17364/** (impacto, https://www.gltjp.com/ja/directory/item/17364/) — teto de itens da corrida — fica pra próxima
- **道の駅　パレットピアおおの** (impacto, https://www.kankou-gifu.jp/spot/detail_6010.html) — teto de itens da corrida — fica pra próxima
- **のだ** (impacto, https://www.michi-no-eki.jp/stations/views/18933) — teto de itens da corrida — fica pra próxima
- **釜石仙人峠** (impacto, https://www.michi-no-eki.jp/stations/views/19822) — teto de itens da corrida — fica pra próxima
- **釜石仙人峠** (impacto, https://www.michi-no-eki.jp/stations/views/19822) — teto de itens da corrida — fica pra próxima
- **https://www.nap-camp.com/mag/spot/95657** (impacto, https://www.nap-camp.com/mag/spot/95657) — teto de itens da corrida — fica pra próxima
- **https://www.nap-camp.com/mag/spot/96400** (impacto, https://www.nap-camp.com/mag/spot/96400) — teto de itens da corrida — fica pra próxima
- **おおの** (impacto, https://www.thr.mlit.go.jp/iwate/yakudati/michinoeki/04_oono.html) — teto de itens da corrida — fica pra próxima
- **おおの** (impacto, https://www.thr.mlit.go.jp/iwate/yakudati/michinoeki/04_oono.html) — teto de itens da corrida — fica pra próxima
- **厳美渓** (impacto, https://www.thr.mlit.go.jp/iwate/yakudati/michinoeki/24_geibikei.html) — teto de itens da corrida — fica pra próxima
- **厳美渓** (impacto, https://www.thr.mlit.go.jp/iwate/yakudati/michinoeki/24_geibikei.html) — teto de itens da corrida — fica pra próxima
- **道の駅 とわだぴあ** (impacto, https://www.tohokukanko.jp/attractions/detail_1010905.html) — teto de itens da corrida — fica pra próxima
- **六戸町** (impacto, https://www.town.rokunohe.aomori.jp/) — teto de itens da corrida — fica pra próxima
- **さんのへ** (impacto, https://www.town.sannohe.aomori.jp/soshiki/machidukuri/kankou/1/5348.html) — teto de itens da corrida — fica pra próxima
- **道の駅さんのへ** (impacto, https://www.town.sannohe.aomori.jp/soshiki/machidukuri/kankou/1/5348.html) — teto de itens da corrida — fica pra próxima
- **ラ・フランス温泉館ホテルゆらら天然温泉** (impacto, https://www.town.shiwa.iwate.jp/) — teto de itens da corrida — fica pra próxima
- **横浜町** (impacto, https://www.town.yokohama.lg.jp/index.cfm/7,0,19,html) — teto de itens da corrida — fica pra próxima
- **道の駅ゆ～さ浅虫** (impacto, https://www.yu-sa.jp/contents/) — teto de itens da corrida — fica pra próxima

As correções completas, com procedência, estão em `arrumador/correcoes.json`; os estados da fila, em `faxina/fila-releitura.json` (nada é removido — resolvido é estado, não deleção).
