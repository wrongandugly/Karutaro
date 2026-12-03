# ARRUMADOR — relatório da corrida

_Corrida de 2026-12-03T21:59:45+09:00 (JST) — o arrumador executa os consertos da fila do faxineiro (`faxina/fila-releitura.json`). Regras de ouro: nunca apaga; correção é fato novo com procedência ou estado novo na fila; citação quebrada só se resolve relendo a fonte._

- Pendentes na fila ao abrir: **25** · processados: **25** · consertados: **10** · conferidos sem mudança: **5** · restantes: **10**
- Leituras de fonte: 21 · chamadas de olho: 0 (teto 0) · teto de itens: 25

## Consertados

- **Joubon no sato** (mojibake, dados/dataset-v1.jsonl)
  - antes: `�c�Ǝ��ԁ^9:00�`19:00  �{�̖�؁A�ʕ����A���Y���A�юY���A���H�i����̔�`
  - depois: `営業時間／9:00～19:00`
- **Joubon no sato** (mojibake, facts.json)
  - antes: `�c�Ǝ��ԁ^9:00�`19:00  �{�̖�؁A�ʕ����A���Y���A�юY���A���H�i����̔�`
  - depois: `営業時間／9:00～19:00`
- **nome do lugar dono desta página** (mojibake, dados/dataset-v1.jsonl)
  - antes: `�ukoikoi�H���v �c�Ǝ��� 11�F00�`18�F00`
  - depois: `営業時間 11：00～18：00`
- **nome do lugar dono desta página** (mojibake, facts.json)
  - antes: `�ukoikoi�H���v �c�Ǝ��� 11�F00�`18�F00`
  - depois: `営業時間 11：00～18：00`
- **道の駅** (mojibake, dados/dataset-v1.jsonl)
  - antes: `9:00�`18:00`
  - depois: `野菜直売コーナー 9:00～18:00`
- **道の駅** (mojibake, facts.json)
  - antes: `9:00�`18:00`
  - depois: `野菜直売コーナー 9:00～18:00`
- **���R�~�n�b�Q�n** (mojibake, dados/dataset-v1.jsonl)
  - antes: `9�F00�`18�F00`
  - depois: `9：00～18：00（4月～10月）`
- **���R�~�n�b�Q�n** (mojibake, facts.json)
  - antes: `9�F00�`18�F00`
  - depois: `9：00～18：00（4月～10月）`
- **道の駅 六合** (impacto, https://nakanojo-kanko.jp/kuni/shops/%E9%81%93%E3%81%AE%E9%A7%85-%E5%85%AD%E5%90%88/)
  - antes: `flip de veredito gravado pelo vigia (道の駅 六合): status: nao_diz → nao`
  - depois: `status: marcador literal diz 'sim' contra o registrado 'nao' — fato novo em correcoes.json`
- **道の駅六合（くに）** (impacto, https://www.town.nakanojo.gunma.jp/soshiki/12/1360.html)
  - antes: `flip de veredito gravado pelo vigia (道の駅六合（くに）): onsen: nao_diz → sim; status: nao_diz → nao`
  - depois: `onsen: releitura consistente com 'sim'; status: marcador literal diz 'sim' contra o registrado 'nao' — fato novo em correcoes.json`

## Conferidos sem mudança

- **ららん藤岡** (https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E3%82%89%E3%82%89%E3%82%93%E8%97%A4%E5%B2%A1) — status: releitura consistente com 'nao'
- **道の駅ららん藤岡** (https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E3%82%89%E3%82%89%E3%82%93%E8%97%A4%E5%B2%A1) — status: releitura consistente com 'nao'
- **沼田市** (https://www.city.numata.gunma.jp/kanko/shirasawa/1001827.html) — onsen: releitura consistente com 'nao_diz'
- **ぐりーんふらわー牧場・大胡** (https://www.kohalab.com/ogo-gf-bokujo/about/) — closed: releitura consistente com 'nao'
- **大胡ヴィレッジ** (https://www.kohalab.com/ogo-gf-bokujo/about/) — closed: releitura consistente com 'nao'

## Os que ficam (com o motivo)

- **六合** (impacto, https://agakanren.com/tourism/341/) — onsen: releitura consistente com 'sim'; status: releitura sem evidência pro veredito 'nao' — inconclusivo
- **道の駅六合** (impacto, https://agakanren.com/tourism/341/) — onsen: releitura consistente com 'sim'; status: releitura sem evidência pro veredito 'nao' — inconclusivo
- **ハリー・ポッターショップキングズクロス** (impacto, https://harrypottershop.jp/?srsltid=AY6E960r4ZJU5k_1IPnSHoF8yQuEnx538RYe2UCpmpSl5UNagFrEBOWc) — best_time: sem marcador determinístico nesta v1 — requer o leitor da família; access: sem marcador determinístico nesta v1 — requer o leitor da família
- **いこーよ** (impacto, https://iko-yo.net/facilities?genre_ids%5B%5D=38&prefecture_ids%5B%5D=20) — child: divergência mole ('sim') — registrada, item fica
- **六合** (impacto, https://michikeru.com/kuni/) — onsen: divergência mole ('sim') — registrada, item fica; status: releitura consistente com 'nao'
- **白沢高原温泉「望郷の湯」** (impacto, https://www.dan-b.com/michi_shirasawa/page1_1.html) — status: releitura sem evidência pro veredito 'nao' — inconclusivo
- **ワーナー ブラザース スタジオツアー東京 – メイキング・オブ・ハリー・ポッター** (impacto, https://www.gotokyo.org/jp/spot/1854/index.html) — preco: sem marcador determinístico nesta v1 — requer o leitor da família
- **星野温泉 トンボの湯** (impacto, https://www.hoshino-area.jp/tombo-no-yu/) — tatuagem: sem marcador determinístico nesta v1 — requer o leitor da família; crianca: releitura consistente com 'sim'
- **白沢** (impacto, https://www.michi-no-eki.jp/stations/views/19083) — onsen: divergência mole ('sim') — registrada, item fica
- **ソーラーエコ大胡ぐりーんふらわー牧場** (impacto, https://x.com/ogo_gf_bokujo) — fonte não respondeu na releitura: HTTP Error 403: Forbidden

As correções completas, com procedência, estão em `arrumador/correcoes.json`; os estados da fila, em `faxina/fila-releitura.json` (nada é removido — resolvido é estado, não deleção).
