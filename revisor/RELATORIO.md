# REVISOR — relatório da rodada

Rodada de **2026-12-05** (corte de produção: 2026-12-03). O revisor é o segundo leitor independente da frota: relê uma amostra da produção por caminho independente e registra dúvidas com os dois lados. **Ele nunca corrige nada** — quem decide é o Jarbas; quem corrige é a família de origem.

## A rodada

- Candidatos na produção desde o corte: **2179**
- Amostra revisada: **24** (alto risco: 3 · teto da rodada: 24)
- Leituras de fonte: 24 · chamadas de olho: 0 (teto 0)
- **Concordância: 76.9%** (10 concordam · 3 viraram dúvida · 11 sem conferência)

## A amostra, item a item

- ⚠ DÚVIDA — correção mojibake — 道の駅そべつ (a correção não aparece aplicada no facts.json)
- ✓ concorda — correção impacto — 車中泊ノート (citação verbatim na fonte relida; veredito consistente com a evidência)
- ⚠ DÚVIDA — correção impacto — 北陸「道の駅」 (a evidência relida contradiz o veredito gravado)
- ✓ concorda — ficha — 道の駅 みぶ (Pode dormir no carro?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — 道の駅しらね (Estação está fechada?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — ficha — 協和 (Pode dormir no carro?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — 道の駅よしおか温泉 (Cachorro pode entrar?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- · sem conferência — ficha — 道の駅 ロマン街道 しょさんべつ - 初山別村その他 ... - 食べログ食べログhttps://tabelog.com>...>豊富・サロベツ原野周辺 道の駅 (Tem regras sobre pernoitar no carro?) (fonte_nao_respondeu: HTTP Error 403: Forbidden)
- · sem conferência — ficha — 木の香 (Cachorro pode entrar?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — ficha — 小坂七滝ワイナリー (Estação está fechada?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — 道の駅よしおか温泉 (Tem banho ou onsen?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- ⚠ DÚVIDA — ficha — 丹波山温泉 のめこい湯 道の駅たばやま (Estação está fechada?) (a evidência relida contradiz o veredito gravado)
- · sem conferência — ficha — 道の駅　ローズマリー公園 (Pode dormir no carro?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — ficha — 道の駅 知床・らうす (Está fechada ou em reforma?) (citação verbatim na fonte relida; veredito consistente com a evidência)
- · sem conferência — ficha — 道の駅 甘楽 (Está fechada ou em reforma?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — ficha — 開国下田みなと (Tem banho ou onsen?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — あきた旅のサポートセンター (Estação está fechada?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — 道の駅おおうち (Pode dormir no carro?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — 道の駅 やいた (Cachorro pode entrar?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — 道の駅 思川 (Tem banho ou onsen?) (fonte_nao_respondeu: HTTP Error 503: Service Unavailable)
- ✓ concorda — dataset — 那須与一の郷 — dormir no carro (pernoite): a fonte oficial não diz (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — ficha — 道の駅 鴨川オーシャンパーク (Pode dormir no carro?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — ficha — ゆとりえせとや (Tem banho ou onsen?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — ficha — にしお岡ノ山 (Estação está fechada?) (citação verbatim na fonte relida; veredito consistente com a evidência)

## Dúvidas abertas (3)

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

## Histórico de rodadas

| data | amostra | concorda | dúvidas | sem conf. | concordância |
|---|---|---|---|---|---|
| 2026-12-03 | 24 | 11 | 1 | 12 | 91.7% |
| 2026-12-03 | 24 | 6 | 0 | 18 | 100.0% |
| 2026-12-05 | 24 | 10 | 3 | 11 | 76.9% |

## Limites declarados

- TETO_OLHO = 0 nesta v1: a conferência é texto + olho de papel; o que o texto não decide sai como sem conferência, nunca como dúvida fabricada.
- Presença mole (palavra-chave) não duvida um nao_diz: menção não é prova. Só marcador literal de proibição/fechamento duvida.
- Dúvida aberta não é fechada pelo revisor: a decisão é do Jarbas e a correção, da família de origem.
- A amostra é sorteada por regra publicada (alto risco sempre; sha256 da data|chave pro restante) — nunca escolhida a dedo.
