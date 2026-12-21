# ARRUMADOR — relatório da corrida

_Corrida de 2026-12-21T13:46:30+09:00 (JST) — o arrumador executa os consertos da fila do faxineiro (`faxina/fila-releitura.json`). Regras de ouro: nunca apaga; correção é fato novo com procedência ou estado novo na fila; citação quebrada só se resolve relendo a fonte._

- Pendentes na fila ao abrir: **68** · processados: **25** · consertados: **0** · conferidos sem mudança: **15** · restantes: **53**
- Leituras de fonte: 24 · chamadas de olho: 0 (teto 0) · teto de itens: 25

## Conferidos sem mudança

- **釈迦の霊泉（奈女沢温泉）** (https://gunma-kanko.jp/spots/400) — closed: releitura consistente com 'nao_diz'
- **こすげ** (http://kosuge-eki.jp/) — closed: releitura consistente com 'nao_diz'
- **道の駅こすげ** (http://kosuge-eki.jp/) — closed: releitura consistente com 'nao_diz'
- **こぶちさわ** (http://mkobuchisawa.jp/) — car_sleep: releitura consistente com 'nao_diz'
- **道の駅こぶちさわ** (http://mkobuchisawa.jp/) — car_sleep: releitura consistente com 'nao_diz'
- **つる** (http://www.1000nentsuru.com/) — car_sleep: releitura consistente com 'nao_diz'
- **道の駅つる** (http://www.1000nentsuru.com/) — car_sleep: releitura consistente com 'nao_diz'
- **しらね** (http://www.city.minami-alps.yamanashi.jp/sisetsu/michinoeki-shirane) — onsen: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **道の駅しらね** (http://www.city.minami-alps.yamanashi.jp/sisetsu/michinoeki-shirane) — onsen: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **かつやま** (http://www.katuyama.info/station/) — closed: releitura consistente com 'nao'
- **道の駅かつやま** (http://www.katuyama.info/station/) — closed: releitura consistente com 'nao'
- **道の駅どうし** (http://www.michieki-r413.com/) — closed: releitura consistente com 'nao_diz'
- **たばやま** (http://www.nomekoiyu.com/) — onsen: releitura consistente com 'sim'
- **丹波山温泉 のめこい湯 道の駅たばやま** (http://www.nomekoiyu.com/) — onsen: releitura consistente com 'sim'
- **道の駅　甘楽** (https://michinoeki.around-japan.jp/10-Gunma/gunma-22.html) — status: releitura consistente com 'nao_diz'

## Os que ficam (com o motivo)

- **Joubon no sato** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **道の駅木更津 うまくたの里** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **清川** (impacto, https://michinoeki-kiyokawa.jp/) — closed: releitura sem evidência pro veredito 'nao' — inconclusivo
- **道の駅 清川** (impacto, https://michinoeki-kiyokawa.jp/) — closed: releitura sem evidência pro veredito 'nao' — inconclusivo
- **とよとみ** (impacto, https://michinoeki-toyotomi.com/) — closed: divergência mole ('nao') — registrada, item fica
- **道の駅 とよとみ** (impacto, https://michinoeki-toyotomi.com/) — closed: divergência mole ('nao') — registrada, item fica
- **花の三聖苑伊豆松崎** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka03.html) — onsen: divergência mole ('sim') — registrada, item fica
- **花の三聖苑伊豆松崎** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka03.html) — onsen: divergência mole ('sim') — registrada, item fica
- **宇津ノ谷峠（静岡側）** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka04_1.html) — teto de itens da corrida — fica pra próxima
- **天竜相津　花桃の里** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka13.html) — teto de itens da corrida — fica pra próxima
- **天竜相津花桃の里** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka13.html) — teto de itens da corrida — fica pra próxima
- **伊豆のへそ** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka19.html) — teto de itens da corrida — fica pra próxima
- **伊豆のへそ** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka19.html) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/archives/category/all/12chiba/%E3%81%BF%E3%81%AE%E3%82%8A%E3%81%AE%E9%83%B7%E6%9D%B1%E9%87%91/page/18** (impacto, https://www.kanto-michinoeki.jp/archives/category/all/12chiba/%E3%81%BF%E3%81%AE%E3%82%8A%E3%81%AE%E9%83%B7%E6%9D%B1%E9%87%91/page/18) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=4&single_name=23** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=4&single_name=23) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=4&single_name=24** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=4&single_name=24) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=4&single_name=26** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=4&single_name=26) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=4&single_name=27** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=4&single_name=27) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=4&single_name=28** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=4&single_name=28) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=0** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=0) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=1** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=1) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=3** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=3) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=4** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=4) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=1** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=1) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=11** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=11) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=13** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=13) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=14** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=14) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=16** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=16) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=17** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=17) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=18** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=18) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=2** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=2) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=20** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=20) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=21** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=21) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=5** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=5) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=6** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=6) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=7** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=7) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=8** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=8) — teto de itens da corrida — fica pra próxima
- **花かげの郷まきおか** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=9) — teto de itens da corrida — fica pra próxima
- **保田小学校** (impacto, https://www.michi-no-eki.jp/stations/views/19827) — teto de itens da corrida — fica pra próxima
- **道の駅 保田小学校** (impacto, https://www.michi-no-eki.jp/stations/views/19827) — teto de itens da corrida — fica pra próxima
- **足柄・金太郎のふるさと** (impacto, https://www.michinoeki-ashigara.com/) — teto de itens da corrida — fica pra próxima
- **道の駅「足柄・金太郎のふるさと」** (impacto, https://www.michinoeki-ashigara.com/) — teto de itens da corrida — fica pra próxima
- **しもべ** (impacto, https://www.michinoeki-shimobe.jp/) — teto de itens da corrida — fica pra próxima
- **道の駅しもべ［下部農村文化公園］** (impacto, https://www.michinoeki-shimobe.jp/) — teto de itens da corrida — fica pra próxima
- **みのぶ** (impacto, https://www.michinoekiminobu.jp/) — teto de itens da corrida — fica pra próxima
- **道の駅みのぶ** (impacto, https://www.michinoekiminobu.jp/) — teto de itens da corrida — fica pra próxima
- **知床食堂** (impacto, https://www.shiretoko-syokudo.com/) — teto de itens da corrida — fica pra próxima
- **山北** (impacto, https://www.yamakita.net/shopping/detail.php?id=15) — teto de itens da corrida — fica pra próxima
- **道の駅「山北」（みちのえき「やまきた」）** (impacto, https://www.yamakita.net/shopping/detail.php?id=15) — teto de itens da corrida — fica pra próxima
- **にらさき** (impacto, https://www.yamanashi-kankou.jp/kankou/specialty/n_7083.html) — teto de itens da corrida — fica pra próxima
- **道の駅にらさき** (impacto, https://www.yamanashi-kankou.jp/kankou/specialty/n_7083.html) — teto de itens da corrida — fica pra próxima

As correções completas, com procedência, estão em `arrumador/correcoes.json`; os estados da fila, em `faxina/fila-releitura.json` (nada é removido — resolvido é estado, não deleção).
