# REVISOR — relatório da rodada

Rodada de **2026-12-07** (corte de produção: 2026-12-05). O revisor é o segundo leitor independente da frota: relê uma amostra da produção por caminho independente e registra dúvidas com os dois lados. **Ele nunca corrige nada** — quem decide é o Jarbas; quem corrige é a família de origem.

## A rodada

- Candidatos na produção desde o corte: **2530**
- Amostra revisada: **24** (alto risco: 2 · teto da rodada: 24)
- Leituras de fonte: 24 · chamadas de olho: 0 (teto 0)
- **Concordância: 84.6%** (11 concordam · 2 viraram dúvida · 11 sem conferência)

## A amostra, item a item

- ⚠ DÚVIDA — correção mojibake — 道の駅そべつ (a correção não aparece aplicada no facts.json)
- · sem conferência — correção impacto — 知床羅臼町観光協会 (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — dataset — ２７５つきがた — banho no local: TEM banho (onsen) (citação verbatim na fonte relida)
- ✓ concorda — ficha — 南三陸さんさん商店街 (Pode dormir no carro?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — ficha — みつ (Estação está fechada?) (citação verbatim na fonte relida; veredito consistente com a evidência)
- ✓ concorda — ficha — 高島市 (Tem banho ou onsen?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — 道の駅　YOU・遊・もり (Pode pernoitar no carro?) (fonte_nao_respondeu: HTTP Error 403: Forbidden)
- · sem conferência — ficha — 道の駅検索サイト (新潟県・富山県・石川県) (Cachorro pode entrar?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- · sem conferência — dataset — くるま旅クラブ — funcionamento: NÃO (ver citação) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — 道の駅よしおか温泉 (Estação está fechada?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- · sem conferência — ficha — nao_identificado (Está fechada ou em reforma?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- · sem conferência — dataset — くろほね・やまびこ — fechamento definitivo: NÃO FECHOU (segue aberto) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — ficha — アグリパーク竜王 (Estação está fechada?) (citação verbatim na fonte relida; veredito consistente com a evidência)
- · sem conferência — ficha — 道の駅よしおか温泉 (Pode dormir no carro?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- ⚠ DÚVIDA — dataset — みかわ — cenário: montanha (citação não confere verbatim na fonte relida)
- ✓ concorda — ficha — マチテラス日進 (Tem banho ou onsen?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — ficha — 片品村役場 (Cachorro pode entrar?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — ficha — 道の駅「矢瀬親水公園」 (Está fechado ou em reforma?) (citação verbatim na fonte relida; veredito consistente com a evidência)
- · sem conferência — ficha — 道の駅 赤神 (石川県輪島市) (Estação está fechada?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- ✓ concorda — ficha — 風のマルシェ御前崎 (Tem banho ou onsen?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — ficha — 道の駅東浦ターミナルパーク (Tem banho ou onsen?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — 道の駅「たまつくり」 (Tem banho ou onsen?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — 道の駅霊山たけやま (Cachorro pode entrar e tem área para cães?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — ficha — 道の駅 農匠の郷やくの (Estação está fechada?) (citação verbatim na fonte relida; veredito consistente com a evidência)

## Dúvidas abertas (6)

### 1. [correcao_nao_aplicada] correção mojibake — 道の駅そべつ

- Aberta em 2026-12-05 · campo: closed · fonte: http://sobetsu-fp.co.jp/shisetu01.html
- **No banco:** veredito `nao` · citação: 9:00～17：30
- **Na releitura:** evidência `None` · citação: — · nota: o facts.json não mostra a correção como o registro do arrumador declara

### 2. [veredito_contra_evidencia] correção impacto — 北陸「道の駅」

- Aberta em 2026-12-05 · campo: closed · fonte: https://www.hokuriku-michinoeki.jp/contents/station/?sta=000018
- **No banco:** veredito `sim` · citação: 駐車場、トイレは24時間利用できます。（休止中、臨時休業を除く）
- **Na releitura:** evidência `nao` · citação: 駐車場、トイレは24時間利用できます。（休止中、臨時休業を除く） · força: mole

### 3. [veredito_contra_evidencia] ficha — 丹波山温泉 のめこい湯 道の駅たばやま (Estação está fechada?)

- Aberta em 2026-12-05 · campo: closed · fonte: http://www.nomekoiyu.com/
- **No banco:** veredito `nao` · citação: 午前10時～午後7時 最終受付：午後6時　定休日：木曜日
- **Na releitura:** evidência `sim` · citação: 臨時休業のお知らせ【道の駅たばやま】 · força: literal

### 4. [citacao_nao_confere] dataset — 上野 — cachorro (pet): PODE

- Aberta em 2026-12-05 · campo: dog · fonte: https://www.uenomura.jp/tourism/buy/michinoeki.html
- **No banco:** veredito `sim` · citação: ドッグラン 元ゴルフ練習場のドッグラン 山間で自然に囲まれている ドックランは駐車場から400mほど
- **Na releitura:** evidência `None` · citação: — · nota: a citação guardada não aparece verbatim no texto relido da fonte

### 5. [correcao_nao_aplicada] correção mojibake — 道の駅そべつ

- Aberta em 2026-12-07 · campo: closed · fonte: http://sobetsu-fp.co.jp/shisetu01.html
- **No banco:** veredito `nao` · citação: 9:00～17：30
- **Na releitura:** evidência `None` · citação: — · nota: o facts.json não mostra a correção como o registro do arrumador declara

### 6. [citacao_nao_confere] dataset — みかわ — cenário: montanha

- Aberta em 2026-12-07 · campo: None · fonte: https://www.hrr.mlit.go.jp/i/road/michieki/niigata/mikawa/info4.html
- **No banco:** veredito `None` · citação: 国道49号沿いの「道の駅・みかわ」は、天然記念物に指定され、日本一を誇る伝説の名杉「将軍杉」の麓にあります
- **Na releitura:** evidência `None` · citação: — · nota: a citação guardada não aparece verbatim no texto relido da fonte

## Histórico de rodadas

| data | amostra | concorda | dúvidas | sem conf. | concordância |
|---|---|---|---|---|---|
| 2026-12-03 | 24 | 11 | 1 | 12 | 91.7% |
| 2026-12-03 | 24 | 6 | 0 | 18 | 100.0% |
| 2026-12-05 | 24 | 10 | 3 | 11 | 76.9% |
| 2026-12-05 | 24 | 17 | 0 | 7 | 100.0% |
| 2026-12-05 | 24 | 10 | 1 | 13 | 90.9% |
| 2026-12-07 | 24 | 11 | 2 | 11 | 84.6% |

## Limites declarados

- TETO_OLHO = 0 nesta v1: a conferência é texto + olho de papel; o que o texto não decide sai como sem conferência, nunca como dúvida fabricada.
- Presença mole (palavra-chave) não duvida um nao_diz: menção não é prova. Só marcador literal de proibição/fechamento duvida.
- Dúvida aberta não é fechada pelo revisor: a decisão é do Jarbas e a correção, da família de origem.
- A amostra é sorteada por regra publicada (alto risco sempre; sha256 da data|chave pro restante) — nunca escolhida a dedo.
