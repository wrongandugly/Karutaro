# ARRUMADOR — relatório da corrida

_Corrida de 2026-12-23T18:41:26+09:00 (JST) — o arrumador executa os consertos da fila do faxineiro (`faxina/fila-releitura.json`). Regras de ouro: nunca apaga; correção é fato novo com procedência ou estado novo na fila; citação quebrada só se resolve relendo a fonte._

- Pendentes na fila ao abrir: **57** · processados: **25** · consertados: **0** · conferidos sem mudança: **9** · restantes: **48**
- Leituras de fonte: 24 · chamadas de olho: 0 (teto 0) · teto de itens: 25

## Conferidos sem mudança

- **天竜相津　花桃の里** (https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka13.html) — closed: releitura consistente com 'nao'
- **天竜相津花桃の里** (https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka13.html) — closed: releitura consistente com 'nao'
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=3** (https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=3) — onsen: releitura consistente com 'sim'; closed: releitura consistente com 'nao_diz'
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=14** (https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=14) — onsen: releitura consistente com 'sim'; car_sleep: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=17** (https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=17) — onsen: releitura consistente com 'sim'; car_sleep: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=18** (https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=18) — car_sleep: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=2** (https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=2) — car_sleep: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=20** (https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=20) — car_sleep: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=5** (https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=5) — car_sleep: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'

## Os que ficam (com o motivo)

- **Joubon no sato** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **道の駅木更津 うまくたの里** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **とよとみ** (impacto, https://michinoeki-toyotomi.com/) — closed: divergência mole ('nao') — registrada, item fica
- **道の駅 とよとみ** (impacto, https://michinoeki-toyotomi.com/) — closed: divergência mole ('nao') — registrada, item fica
- **花の三聖苑伊豆松崎** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka03.html) — onsen: divergência mole ('sim') — registrada, item fica
- **花の三聖苑伊豆松崎** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka03.html) — onsen: divergência mole ('sim') — registrada, item fica
- **伊豆のへそ** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka19.html) — closed: divergência mole ('nao') — registrada, item fica
- **伊豆のへそ** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka19.html) — closed: divergência mole ('nao') — registrada, item fica
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=4** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=6&single_name=4) — fonte não respondeu na releitura: HTTP Error 500: Internal Server Error
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=1** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=1) — fonte não respondeu na releitura: HTTP Error 500: Internal Server Error
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=11** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=11) — fonte não respondeu na releitura: HTTP Error 500: Internal Server Error
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=13** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=13) — fonte não respondeu na releitura: HTTP Error 500: Internal Server Error
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=16** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=16) — onsen: divergência mole ('sim') — registrada, item fica; car_sleep: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=21** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=21) — onsen: divergência mole ('sim') — registrada, item fica; car_sleep: releitura consistente com 'nao_diz'; closed: releitura consistente com 'nao_diz'
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=6** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=6) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=7** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=7) — teto de itens da corrida — fica pra próxima
- **https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=8** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=8) — teto de itens da corrida — fica pra próxima
- **花かげの郷まきおか** (impacto, https://www.kanto-michinoeki.jp/map_single.php?id_name=7&single_name=9) — teto de itens da corrida — fica pra próxima
- **しもべ** (impacto, https://www.michinoeki-shimobe.jp/) — teto de itens da corrida — fica pra próxima
- **道の駅しもべ［下部農村文化公園］** (impacto, https://www.michinoeki-shimobe.jp/) — teto de itens da corrida — fica pra próxima
- **みのぶ** (impacto, https://www.michinoekiminobu.jp/) — teto de itens da corrida — fica pra próxima
- **道の駅みのぶ** (impacto, https://www.michinoekiminobu.jp/) — teto de itens da corrida — fica pra próxima
- **知床食堂** (impacto, https://www.shiretoko-syokudo.com/) — teto de itens da corrida — fica pra próxima
- **にらさき** (impacto, https://www.yamanashi-kankou.jp/kankou/specialty/n_7083.html) — teto de itens da corrida — fica pra próxima
- **道の駅にらさき** (impacto, https://www.yamanashi-kankou.jp/kankou/specialty/n_7083.html) — teto de itens da corrida — fica pra próxima
- **茶臼山高原** (impacto, https://www.cbr.mlit.go.jp/michinoeki/aichi/aichi01.html) — teto de itens da corrida — fica pra próxima
- **鳳来三河三石** (impacto, https://www.cbr.mlit.go.jp/michinoeki/aichi/aichi02.html) — teto de itens da corrida — fica pra próxima
- **鳳来三河三石** (impacto, https://www.cbr.mlit.go.jp/michinoeki/aichi/aichi02.html) — teto de itens da corrida — fica pra próxima
- **デンパーク安城** (impacto, https://www.cbr.mlit.go.jp/michinoeki/aichi/aichi08.html) — teto de itens da corrida — fica pra próxima
- **デンパーク安城** (impacto, https://www.cbr.mlit.go.jp/michinoeki/aichi/aichi08.html) — teto de itens da corrida — fica pra próxima
- **瀬戸しなの** (impacto, https://www.cbr.mlit.go.jp/michinoeki/aichi/aichi14.html) — teto de itens da corrida — fica pra próxima
- **道の駅瀬戸しなの** (impacto, https://www.cbr.mlit.go.jp/michinoeki/aichi/aichi14.html) — teto de itens da corrida — fica pra próxima
- **マチテラス日進** (impacto, https://www.cbr.mlit.go.jp/michinoeki/aichi/aichi19.html) — teto de itens da corrida — fica pra próxima
- **マチテラス日進** (impacto, https://www.cbr.mlit.go.jp/michinoeki/aichi/aichi19.html) — teto de itens da corrida — fica pra próxima
- **飯高駅** (impacto, https://www.cbr.mlit.go.jp/michinoeki/mie/mie01.html) — teto de itens da corrida — fica pra próxima
- **飯高駅** (impacto, https://www.cbr.mlit.go.jp/michinoeki/mie/mie01.html) — teto de itens da corrida — fica pra próxima
- **パーク七里御浜** (impacto, https://www.cbr.mlit.go.jp/michinoeki/mie/mie04.html) — teto de itens da corrida — fica pra próxima
- **パーク七里御浜** (impacto, https://www.cbr.mlit.go.jp/michinoeki/mie/mie04.html) — teto de itens da corrida — fica pra próxima
- **伊勢志摩** (impacto, https://www.cbr.mlit.go.jp/michinoeki/mie/mie12.html) — teto de itens da corrida — fica pra próxima
- **道の駅 伊勢志摩** (impacto, https://www.cbr.mlit.go.jp/michinoeki/mie/mie12.html) — teto de itens da corrida — fica pra próxima
- **風のマルシェ　御前崎** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka22.html) — teto de itens da corrida — fica pra próxima
- **風のマルシェ御前崎** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka22.html) — teto de itens da corrida — fica pra próxima
- **くるら戸田** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka23.html) — teto de itens da corrida — fica pra próxima
- **くるら戸田** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka23.html) — teto de itens da corrida — fica pra próxima
- **ゆとりえせとや** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka27.html) — teto de itens da corrida — fica pra próxima
- **ゆとりえせとや** (impacto, https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka27.html) — teto de itens da corrida — fica pra próxima

As correções completas, com procedência, estão em `arrumador/correcoes.json`; os estados da fila, em `faxina/fila-releitura.json` (nada é removido — resolvido é estado, não deleção).
