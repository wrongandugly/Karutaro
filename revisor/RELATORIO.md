# REVISOR — relatório da rodada

Rodada de **2026-12-05** (corte de produção: 2026-12-05). O revisor é o segundo leitor independente da frota: relê uma amostra da produção por caminho independente e registra dúvidas com os dois lados. **Ele nunca corrige nada** — quem decide é o Jarbas; quem corrige é a família de origem.

## A rodada

- Candidatos na produção desde o corte: **585**
- Amostra revisada: **24** (alto risco: 0 · teto da rodada: 24)
- Leituras de fonte: 23 · chamadas de olho: 0 (teto 0)
- **Concordância: 90.9%** (10 concordam · 1 viraram dúvida · 13 sem conferência)

## A amostra, item a item

- · sem conferência — ficha — 道の駅 甘楽 (Está fechada ou em reforma?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — ficha — 道の駅よしおか温泉 (Cachorro pode entrar? Tem dog run?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — nao_diz (A estação está fechada ou em reforma?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — スタジオツアー東京 (Preço dos ingressos?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — 道の駅おおた (Pode dormir no carro?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — 道の駅「たまつくり」 (Estação está fechada?) (fonte_nao_respondeu: <urlopen error timed out>)
- · sem conferência — dataset — 道の駅八ッ場ふるさと館 — funcionamento: NÃO (ver citação) (fonte_nao_respondeu: <urlopen error timed out>)
- · sem conferência — ficha — 信州 渋温泉 (Pode tatuagem?) (fonte_nao_respondeu: <urlopen error timed out>)
- · sem conferência — ficha — 下諏訪温泉 (Pode tatuagem?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — dataset — 道の駅オアシスなんもく — funcionamento: a fonte oficial não diz (campo sem marcador determinístico nesta v1)
- ✓ concorda — dataset — ハウスヤルビ奈井江 — especialidade: Sorvete artesanal do café (baunilha, milho, abóbora) (citação verbatim na fonte relida)
- · sem conferência — ficha — ワーナー・ブラザース公式サイト (Horário de funcionamento?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — dataset — つぐ高原グリーンパーク — cachorro (pet): a fonte oficial não diz (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — dataset — らんこし・ふるさとの丘 — especialidade: Sorvete artesanal de leite recém-ordenhado e soba de farinha de Rankoshi (ふるさとの丘のそば) (citação verbatim na fonte relida)
- ✓ concorda — ficha — 道の駅かつら (Cachorro pode entrar?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — dataset — びえい「白金ビルケ」 — banho no local: TEM banho (chuveiro) (citação verbatim na fonte relida)
- ✓ concorda — ficha — 菰野 (Tem banho ou onsen?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — nao_diz (Está fechado ou em reforma?) (fonte_nao_respondeu: HTTP Error 403: Forbidden)
- ✓ concorda — ficha — ゆとりえせとや (Cachorro pode entrar?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — dataset — さらべつ — especialidade: Beef curry 'Tokachi Kōfuku-yuki' (prêmio de excelência em feira de alimentos processados) e os produtos de sumomo (ameixa) (citação verbatim na fonte relida)
- ⚠ DÚVIDA — dataset — 上野 — cachorro (pet): PODE (citação não confere verbatim na fonte relida)
- · sem conferência — ficha — Página de desafio AWS WAF (não é a página do local) (Tem banho ou onsen?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — dataset — とうや湖 — cenário: lago (citação verbatim na fonte relida)
- · sem conferência — ficha — ワーナー・ブラザース公式サイト (Preço dos ingressos?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)

## Dúvidas abertas (4)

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

## Histórico de rodadas

| data | amostra | concorda | dúvidas | sem conf. | concordância |
|---|---|---|---|---|---|
| 2026-12-03 | 24 | 11 | 1 | 12 | 91.7% |
| 2026-12-03 | 24 | 6 | 0 | 18 | 100.0% |
| 2026-12-05 | 24 | 10 | 3 | 11 | 76.9% |
| 2026-12-05 | 24 | 17 | 0 | 7 | 100.0% |
| 2026-12-05 | 24 | 10 | 1 | 13 | 90.9% |

## Limites declarados

- TETO_OLHO = 0 nesta v1: a conferência é texto + olho de papel; o que o texto não decide sai como sem conferência, nunca como dúvida fabricada.
- Presença mole (palavra-chave) não duvida um nao_diz: menção não é prova. Só marcador literal de proibição/fechamento duvida.
- Dúvida aberta não é fechada pelo revisor: a decisão é do Jarbas e a correção, da família de origem.
- A amostra é sorteada por regra publicada (alto risco sempre; sha256 da data|chave pro restante) — nunca escolhida a dedo.
