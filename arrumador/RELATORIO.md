# ARRUMADOR — relatório da corrida

_Corrida de 2026-12-05T10:10:53+09:00 (JST) — o arrumador executa os consertos da fila do faxineiro (`faxina/fila-releitura.json`). Regras de ouro: nunca apaga; correção é fato novo com procedência ou estado novo na fila; citação quebrada só se resolve relendo a fonte._

- Pendentes na fila ao abrir: **26** · processados: **25** · consertados: **3** · conferidos sem mudança: **6** · restantes: **17**
- Leituras de fonte: 23 · chamadas de olho: 0 (teto 0) · teto de itens: 25

## Consertados

- **道の駅そべつ** (mojibake, facts.json)
  - antes: `9:00�`17�F30�@`
  - depois: `9:00～17：30`
- **道の駅そべつ** (mojibake, facts.json)
  - antes: `9:00�`17�F30�@`
  - depois: `9:00～17：30`
- **北陸「道の駅」** (impacto, https://www.hokuriku-michinoeki.jp/contents/station/?sta=000018)
  - antes: `flip de veredito gravado pelo vigia (北陸「道の駅」): closed: nao → nao_diz`
  - depois: `closed: fonte voltou a dizer 'sim' (marcador literal) — fato novo em correcoes.json`

## Conferidos sem mudança

- **ららん藤岡** (https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E3%82%89%E3%82%89%E3%82%93%E8%97%A4%E5%B2%A1) — status: releitura consistente com 'nao'
- **道の駅ららん藤岡** (https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E3%82%89%E3%82%89%E3%82%93%E8%97%A4%E5%B2%A1) — status: releitura consistente com 'nao'
- **沼田市** (https://www.city.numata.gunma.jp/kanko/shirasawa/1001827.html) — onsen: releitura consistente com 'nao_diz'
- **ぐりーんふらわー牧場・大胡** (https://www.kohalab.com/ogo-gf-bokujo/about/) — closed: releitura consistente com 'nao'
- **大胡ヴィレッジ** (https://www.kohalab.com/ogo-gf-bokujo/about/) — closed: releitura consistente com 'nao'
- **道の駅六合（くに）** (https://www.town.nakanojo.gunma.jp/soshiki/12/1360.html) — onsen: releitura consistente com 'sim'; status: releitura consistente com 'nao'

## Os que ficam (com o motivo)

- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **MICHINOEKI KAMINOKUNI MONJU** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **道の駅木更津 うまくたの里** (mojibake, facts.json) — releitura sem evidência válida do critério (sem horário nem marcador de fechamento)
- **六合** (impacto, https://agakanren.com/tourism/341/) — onsen: releitura consistente com 'sim'; status: releitura sem evidência pro veredito 'nao' — inconclusivo
- **道の駅六合** (impacto, https://agakanren.com/tourism/341/) — onsen: releitura consistente com 'sim'; status: releitura sem evidência pro veredito 'nao' — inconclusivo
- **いこーよ** (impacto, https://iko-yo.net/facilities?genre_ids%5B%5D=38&prefecture_ids%5B%5D=20) — child: divergência mole ('sim') — registrada, item fica
- **六合** (impacto, https://michikeru.com/kuni/) — onsen: divergência mole ('sim') — registrada, item fica; status: releitura consistente com 'nao'
- **道の駅 六合** (impacto, https://nakanojo-kanko.jp/kuni/shops/%E9%81%93%E3%81%AE%E9%A7%85-%E5%85%AD%E5%90%88/) — status: releitura sem evidência pro veredito 'nao' — inconclusivo
- **白沢高原温泉「望郷の湯」** (impacto, https://www.dan-b.com/michi_shirasawa/page1_1.html) — status: releitura sem evidência pro veredito 'nao' — inconclusivo
- **星野温泉 トンボの湯** (impacto, https://www.hoshino-area.jp/tombo-no-yu/) — tatuagem: sem marcador determinístico nesta v1 — requer o leitor da família; crianca: releitura consistente com 'sim'
- **白沢** (impacto, https://www.michi-no-eki.jp/stations/views/19083) — onsen: divergência mole ('sim') — registrada, item fica
- **ソーラーエコ大胡ぐりーんふらわー牧場** (impacto, https://x.com/ogo_gf_bokujo) — fonte não respondeu na releitura: HTTP Error 403: Forbidden
- **https://harrypottershop.jp/?srsltid=AY6E960r4ZJU5k_1IPnSHoF8yQuEnx538RYe2UCpmpSl5UNagFrEBOWc** (impacto, https://harrypottershop.jp/?srsltid=AY6E960r4ZJU5k_1IPnSHoF8yQuEnx538RYe2UCpmpSl5UNagFrEBOWc) — best_time: sem marcador determinístico nesta v1 — requer o leitor da família; access: sem marcador determinístico nesta v1 — requer o leitor da família
- **車中泊ノート** (impacto, https://shachuhaku-note.com/spots/gunma/c4169b41f/michinoeki-kawabadenenpuraza) — car_sleep: fonte voltou a dizer 'nao' (marcador literal) — fato novo em correcoes.json; status: releitura sem evidência pro veredito 'nao' — inconclusivo
- **https://www.gotokyo.org/jp/spot/1854/index.html** (impacto, https://www.gotokyo.org/jp/spot/1854/index.html) — preco: sem marcador determinístico nesta v1 — requer o leitor da família
- **草津運動茶屋公園** (impacto, https://www.kusatsu-onsen.ne.jp/kankou/1680.php) — onsen: divergência mole ('sim') — registrada, item fica
- **草津三湯 (大滝乃湯・御座之湯・西の河原露天風呂)** (impacto, https://www.kusatsu-onsen.ne.jp/kankou/1680.php) — teto de itens da corrida — fica pra próxima

As correções completas, com procedência, estão em `arrumador/correcoes.json`; os estados da fila, em `faxina/fila-releitura.json` (nada é removido — resolvido é estado, não deleção).
