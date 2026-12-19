# ARRUMADOR — relatório da corrida

_Corrida de 2026-12-19T13:32:03+09:00 (JST) — o arrumador executa os consertos da fila do faxineiro (`faxina/fila-releitura.json`). Regras de ouro: nunca apaga; correção é fato novo com procedência ou estado novo na fila; citação quebrada só se resolve relendo a fonte._

- Pendentes na fila ao abrir: **71** · processados: **25** · consertados: **1** · conferidos sem mudança: **5** · restantes: **65**
- Leituras de fonte: 24 · chamadas de olho: 0 (teto 0) · teto de itens: 25

## Consertados

- **シートピアなあど** (impacto, https://oasis385.jp/)
  - antes: `flip de veredito gravado pelo vigia (シートピアなあど): closed: sim → nao`
  - depois: `closed: marcador literal diz 'sim' contra o registrado 'nao' — fato novo em correcoes.json`

## Conferidos sem mudança

- **とうわ** (https://iwatetabi.jp/spots/5906/) — closed: releitura consistente com 'nao_diz'
- **道の駅「とうわ」** (https://iwatetabi.jp/spots/5906/) — closed: releitura consistente com 'nao_diz'
- **釜石仙人峠** (https://www.michi-no-eki.jp/stations/views/19822) — onsen: releitura consistente com 'sim'
- **https://www.nap-camp.com/mag/spot/95657** (https://www.nap-camp.com/mag/spot/95657) — closed: releitura consistente com 'nao'
- **https://www.nap-camp.com/mag/spot/96400** (https://www.nap-camp.com/mag/spot/96400) — closed: releitura consistente com 'nao'

## Os que ficam (com o motivo)

- **Joubon no sato** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **道の駅木更津 うまくたの里** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **Maginotai Green Park** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **六合** (impacto, https://michikeru.com/kuni/) — status: divergência mole ('nao') — registrada, item fica
- **花と緑と安らぎの湯　東和温泉** (impacto, http://www.towa-spa.co.jp/) — onsen: divergência mole ('sim') — registrada, item fica; closed: divergência mole ('nao') — registrada, item fica
- **yamase dofukan** (impacto, https://dofukan.com/) — closed: divergência mole ('nao') — registrada, item fica
- **ふれあい宿舎　グリーンテージ** (impacto, https://greentage.com/?page_id=103) — closed: divergência mole ('nao') — registrada, item fica
- **のだ** (impacto, https://iwatetabi.jp/spots/5934/) — car_sleep: releitura sem evidência pro veredito 'sim' — inconclusivo
- **道の駅「のだ」** (impacto, https://iwatetabi.jp/spots/5934/) — car_sleep: releitura sem evidência pro veredito 'sim' — inconclusivo
- **道の駅「紫波」** (impacto, https://iwatetabi.jp/spots/5936/) — closed: divergência mole ('nao') — registrada, item fica
- **道後温泉** (impacto, https://tsplus.asahi.co.jp/spot/3500146) — onsen: divergência mole ('sim') — registrada, item fica; closed: releitura consistente com 'nao_diz'
- **花巻市** (impacto, https://www.city.hanamaki.iwate.jp/kanko/oshirase/1018809.html) — fonte não respondeu na releitura: The read operation timed out
- **みやもり** (impacto, https://www.city.tono.iwate.jp/handlers/printcontent.cfm?GroupID=46&ContentID=58387&ThisPageURL=https%3A%2F%2Fwww%2Ecity%2Etono%2Eiwate%2Ejp%2Findex%2Ecfm%2F46%2C58387%2C295%2C586%2Chtml&EntryCode=3811) — fonte não respondeu na releitura: HTTP Error 404: Not Found
- **道の駅みやもり** (impacto, https://www.city.tono.iwate.jp/handlers/printcontent.cfm?GroupID=46&ContentID=58387&ThisPageURL=https%3A%2F%2Fwww%2Ecity%2Etono%2Eiwate%2Ejp%2Findex%2Ecfm%2F46%2C58387%2C295%2C586%2Chtml&EntryCode=3811) — fonte não respondeu na releitura: HTTP Error 404: Not Found
- **https://www.gltjp.com/ja/directory/item/17364/** (impacto, https://www.gltjp.com/ja/directory/item/17364/) — fonte não respondeu na releitura: HTTP Error 403: Forbidden
- **道の駅　パレットピアおおの** (impacto, https://www.kankou-gifu.jp/spot/detail_6010.html) — closed: divergência mole ('nao') — registrada, item fica
- **のだ** (impacto, https://www.michi-no-eki.jp/stations/views/18933) — onsen: divergência mole ('sim') — registrada, item fica
- **おおの** (impacto, https://www.thr.mlit.go.jp/iwate/yakudati/michinoeki/04_oono.html) — teto de itens da corrida — fica pra próxima
- **おおの** (impacto, https://www.thr.mlit.go.jp/iwate/yakudati/michinoeki/04_oono.html) — teto de itens da corrida — fica pra próxima
- **厳美渓** (impacto, https://www.thr.mlit.go.jp/iwate/yakudati/michinoeki/24_geibikei.html) — teto de itens da corrida — fica pra próxima
- **厳美渓** (impacto, https://www.thr.mlit.go.jp/iwate/yakudati/michinoeki/24_geibikei.html) — teto de itens da corrida — fica pra próxima
- **六戸町** (impacto, https://www.town.rokunohe.aomori.jp/) — teto de itens da corrida — fica pra próxima
- **道の駅 美郷** (impacto, http://akita-misato.com/gantaro/) — teto de itens da corrida — fica pra próxima
- **道の駅岩城　アキタウミヨコ** (impacto, https://activityjapan.com/publish/feature/9231) — teto de itens da corrida — fica pra próxima
- **かみこあに** (impacto, https://akita-fun.jp/spots/274) — teto de itens da corrida — fica pra próxima
- **かみこあに観光物産株式会社** (impacto, https://akita-fun.jp/spots/274) — teto de itens da corrida — fica pra próxima
- **アキタファン** (impacto, https://akita-fun.jp/spots/455) — teto de itens da corrida — fica pra próxima
- **ことおか** (impacto, https://akita-fun.jp/spots/457) — teto de itens da corrida — fica pra próxima
- **道の駅ことおか　土笛の里** (impacto, https://akita-fun.jp/spots/457) — teto de itens da corrida — fica pra próxima
- **道の駅象潟　ねむの丘** (impacto, https://akita-fun.jp/spots/92) — teto de itens da corrida — fica pra próxima
- **道の駅てんのう** (impacto, https://akita-fun.jp/spots/93) — teto de itens da corrida — fica pra próxima
- **https://harrypottershop.jp/en/pages/studio-tour-tokyo** (impacto, https://harrypottershop.jp/en/pages/studio-tour-tokyo) — teto de itens da corrida — fica pra próxima
- **東由利** (impacto, https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E6%9D%B1%E7%94%B1%E5%88%A9) — teto de itens da corrida — fica pra próxima
- **道の駅東由利** (impacto, https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E6%9D%B1%E7%94%B1%E5%88%A9) — teto de itens da corrida — fica pra próxima
- **たかのす** (impacto, https://michi-takanosu.sakura.ne.jp/) — teto de itens da corrida — fica pra próxima
- **大太鼓の里 たかのす** (impacto, https://michi-takanosu.sakura.ne.jp/) — teto de itens da corrida — fica pra próxima
- **大館矢立ハイツ** (impacto, https://ohdate-yatate.com/) — teto de itens da corrida — fica pra próxima
- **道後温泉** (impacto, https://tsplus.asahi.co.jp/spot/3600080) — teto de itens da corrida — fica pra próxima
- **さんない** (impacto, https://www.akita-tourism.com/member/content/138) — teto de itens da corrida — fica pra próxima
- **道の駅さんない　ウッディらんど** (impacto, https://www.akita-tourism.com/member/content/138) — teto de itens da corrida — fica pra próxima
- **てんのう** (impacto, https://www.akita-tourism.com/member/content/184) — teto de itens da corrida — fica pra próxima
- **天王グリーンランド（道の駅てんのう）** (impacto, https://www.akita-tourism.com/member/content/184) — teto de itens da corrida — fica pra próxima
- **https://www.akita-tourism.com/member/content/287/akita-umiyoko.com** (impacto, https://www.akita-tourism.com/member/content/287/akita-umiyoko.com) — teto de itens da corrida — fica pra próxima
- **道の駅たかのす　ぶっさん館** (impacto, https://www.akita-tourism.com/member/content/39) — teto de itens da corrida — fica pra próxima
- **ふたつい** (impacto, https://www.akita-tourism.com/member/content/580) — teto de itens da corrida — fica pra próxima
- **道の駅ふたつい** (impacto, https://www.akita-tourism.com/member/content/580) — teto de itens da corrida — fica pra próxima
- **道の駅 白沢** (impacto, https://www.dan-b.com/michi_shirasawa/page1_1.html) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=3&single_name=16** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=3&single_name=16) — teto de itens da corrida — fica pra próxima
- **遣唐使ふるさと館** (impacto, https://www.michi-no-eki.jp/stations/view/946) — teto de itens da corrida — fica pra próxima
- **岩城** (impacto, https://www.michi-no-eki.jp/stations/views/18983) — teto de itens da corrida — fica pra próxima
- **岩城** (impacto, https://www.michi-no-eki.jp/stations/views/18983) — teto de itens da corrida — fica pra próxima
- **美郷** (impacto, https://www.michi-no-eki.jp/stations/views/18992) — teto de itens da corrida — fica pra próxima
- **美郷** (impacto, https://www.michi-no-eki.jp/stations/views/18992) — teto de itens da corrida — fica pra próxima
- **庄和** (impacto, https://www.michi-no-eki.jp/stations/views/19122) — teto de itens da corrida — fica pra próxima
- **東北「道の駅」連絡会** (impacto, https://www.michinoeki-tohoku.com/michinoeki/akita) — teto de itens da corrida — fica pra próxima
- **もりおか渋民** (impacto, https://www.michinoeki-tohoku.com/michinoeki/iwate/2625) — teto de itens da corrida — fica pra próxima
- **道の駅・もりおか渋民** (impacto, https://www.michinoeki-tohoku.com/michinoeki/iwate/2625) — teto de itens da corrida — fica pra próxima
- **はちもり** (impacto, https://www.pride-fish.jp/shop/index.php?c=shop2&pk=1449813714) — teto de itens da corrida — fica pra próxima
- **道の駅「はちもり」** (impacto, https://www.pride-fish.jp/shop/index.php?c=shop2&pk=1449813714) — teto de itens da corrida — fica pra próxima
- **nome do lugar dono desta página** (impacto, https://www.thr.mlit.go.jp/noshiro/douro/mitinoeki/futatui/futatui.htm) — teto de itens da corrida — fica pra próxima
- **https://www.thr.mlit.go.jp/noshiro/douro/mitinoeki/minehama/minehama.htm** (impacto, https://www.thr.mlit.go.jp/noshiro/douro/mitinoeki/minehama/minehama.htm) — teto de itens da corrida — fica pra próxima
- **観光施設　道の駅みねはま・おらほの館** (impacto, https://www.town.happo.lg.jp/archive/contents-1070) — teto de itens da corrida — fica pra próxima
- **ラ・フランス温泉館** (impacto, https://www.town.shiwa.iwate.jp/) — teto de itens da corrida — fica pra próxima

As correções completas, com procedência, estão em `arrumador/correcoes.json`; os estados da fila, em `faxina/fila-releitura.json` (nada é removido — resolvido é estado, não deleção).
