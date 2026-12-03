# REVISOR — relatório da rodada

Rodada de **2026-12-03** (corte de produção: 2026-12-03). O revisor é o segundo leitor independente da frota: relê uma amostra da produção por caminho independente e registra dúvidas com os dois lados. **Ele nunca corrige nada** — quem decide é o Jarbas; quem corrige é a família de origem.

## A rodada

- Candidatos na produção desde o corte: **895**
- Amostra revisada: **24** (alto risco: 6 · teto da rodada: 24)
- Leituras de fonte: 24 · chamadas de olho: 0 (teto 0)
- **Concordância: 91.7%** (11 concordam · 1 viraram dúvida · 12 sem conferência)

## A amostra, item a item

- ✓ concorda — correção mojibake — Joubon no sato (citação verbatim na fonte relida; veredito consistente com a evidência)
- ✓ concorda — correção mojibake — nome do lugar dono desta página (citação verbatim na fonte relida; veredito consistente com a evidência)
- ✓ concorda — correção mojibake — 道の駅 (citação verbatim na fonte relida; veredito consistente com a evidência)
- · sem conferência — correção mojibake — ���R�~�n�b�Q�n (fonte_nao_respondeu: <urlopen error timed out>)
- ✓ concorda — correção impacto — 車中泊ノート (citação verbatim na fonte relida; veredito consistente com a evidência)
- ⚠ DÚVIDA — correção impacto — 北陸「道の駅」 (a evidência relida contradiz o veredito gravado)
- ✓ concorda — ficha — ぽぽろっこ (Pode dormir no carro?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — ficha — 八峰“んめもの”まつり (Estação está fechada?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — ficha — 道の駅こさか七滝 (Tem banho ou onsen?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — 道の駅よしおか温泉 (Estação está fechada?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- · sem conferência — ficha — 道の駅よしおか温泉 (Tem banho ou onsen?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- · sem conferência — ficha — 道の駅よしおか温泉 (Cachorro pode entrar?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- · sem conferência — ficha — 道の駅 思川 (Pode dormir no carro?) (fonte_nao_respondeu: HTTP Error 503: Service Unavailable)
- · sem conferência — ficha — 道の駅よしおか温泉 (Estação está fechada?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- ✓ concorda — ficha — アグリパル塩原 （道の駅湯の香しおばら） (Pode dormir no carro?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — 道の駅てんのう (Estação está fechada?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — dataset — Prefeitura de Gyoda (行田市) — 市民課 — マイナンバーカードの申請 (pedido do cartão My Number (primeira via) em Gyoda) — apoio: a 市民課 tira gratuitamente a foto de rosto para o pedido do cartão (suporte ao pedido) (citação verbatim na fonte relida)
- · sem conferência — ficha — ワーナー ブラザース スタジオツアー東京 – メイキング・オブ・ハリー・ポッター (Precisa reservar?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — ficha — 道の駅きつれがわ (Pode dormir no carro?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — 木の香 (Estação está fechada?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — 道の駅よしおか温泉 (Tem banho ou onsen?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))
- ✓ concorda — dataset — 関川 — preço de banho em 2026-12-03: Adulto ¥500; criança ¥300 (menores de 4 anos grátis) (citação verbatim na fonte relida)
- · sem conferência — ficha — 道の駅さんない　ウッディらんど (Tem banho ou onsen?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — 道の駅よしおか温泉 (Cachorro pode entrar?) (a releitura não alcançou o lugar — o lugar não é o assunto da página relida (a URL pode ter mudado de conteúdo))

## Dúvidas abertas (1)

### 1. [veredito_contra_evidencia] correção impacto — 北陸「道の駅」

- Aberta em 2026-12-03 · campo: closed · fonte: https://www.hokuriku-michinoeki.jp/contents/station/?sta=000018
- **No banco:** veredito `sim` · citação: 駐車場、トイレは24時間利用できます。（休止中、臨時休業を除く）
- **Na releitura:** evidência `nao` · citação: 駐車場、トイレは24時間利用できます。（休止中、臨時休業を除く） · força: mole

## Histórico de rodadas

| data | amostra | concorda | dúvidas | sem conf. | concordância |
|---|---|---|---|---|---|
| 2026-12-03 | 24 | 11 | 1 | 12 | 91.7% |

## Limites declarados

- TETO_OLHO = 0 nesta v1: a conferência é texto + olho de papel; o que o texto não decide sai como sem conferência, nunca como dúvida fabricada.
- Presença mole (palavra-chave) não duvida um nao_diz: menção não é prova. Só marcador literal de proibição/fechamento duvida.
- Dúvida aberta não é fechada pelo revisor: a decisão é do Jarbas e a correção, da família de origem.
- A amostra é sorteada por regra publicada (alto risco sempre; sha256 da data|chave pro restante) — nunca escolhida a dedo.
