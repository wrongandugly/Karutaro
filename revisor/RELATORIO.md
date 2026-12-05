# REVISOR — relatório da rodada

Rodada de **2026-12-05** (corte de produção: 2026-12-05). O revisor é o segundo leitor independente da frota: relê uma amostra da produção por caminho independente e registra dúvidas com os dois lados. **Ele nunca corrige nada** — quem decide é o Jarbas; quem corrige é a família de origem.

## A rodada

- Candidatos na produção desde o corte: **571**
- Amostra revisada: **24** (alto risco: 0 · teto da rodada: 24)
- Leituras de fonte: 23 · chamadas de olho: 0 (teto 0)
- **Concordância: 100.0%** (17 concordam · 0 viraram dúvida · 7 sem conferência)

## A amostra, item a item

- ✓ concorda — dataset — サーモンパーク千歳 — especialidade: O salmão do rio Chitose — o complexo abriga o aquário サケのふるさと 千歳水族館, com observação subaquática do rio (citação verbatim na fonte relida)
- ✓ concorda — dataset — しかべ間歇泉公園 — banho no local: TEM banho (ashiyu) (citação verbatim na fonte relida)
- ✓ concorda — ficha — 茶倉駅 (Tem banho ou onsen?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — 道の駅 甘楽 (Está fechada ou em reforma?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — dataset — 愛ランド湧別 — especialidade: Produtos processados de vieira de Yūbetsu, na loja YOU Shop (citação verbatim na fonte relida)
- ✓ concorda — dataset — るもい — especialidade: Produtos de かずの子 (ovas de arenque), o símbolo de Rumoi — incluindo o かずの子ジェラート com uma peça inteira por cima (citação verbatim na fonte relida)
- ✓ concorda — ficha — 奥伊勢木つつ木館 (Pode dormir no carro?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — ficha — 道の駅さかい (Pode dormir no carro?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — ficha — nao_diz (A estação está fechada ou em reforma?) (fonte_nao_respondeu: HTTP Error 429: Too Many Requests)
- ✓ concorda — ficha — 茶臼山高原 (Pode dormir no carro?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- ✓ concorda — dataset — 樹海ロード日高 — especialidade: Yamabe ten-soba do restaurante de soba artesanal Tarō (peixe yamame do rio Saru) (citação verbatim na fonte relida)
- · sem conferência — ficha — スタジオツアー東京 (Preço dos ingressos?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- · sem conferência — ficha — 道の駅おおた (Pode dormir no carro?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — dataset — 絵本の里けんぶち — especialidade: Soft cream de shiso, sanduíches de frango local e ばあばのキヌアみそ (citação verbatim na fonte relida)
- ✓ concorda — ficha — 道の駅「伊豆月ケ瀬」 (Estação está fechada?) (citação verbatim na fonte relida; veredito consistente com a evidência)
- ✓ concorda — dataset — 名水の郷きょうごく — especialidade: Produtos da água famosa de Kyogoku: 京極の名水 (água mineral do ふきだし湧水）, 名水珈琲 e 名水珈琲ゼリー (citação verbatim na fonte relida)
- ✓ concorda — dataset — にしおこっぺ花夢 — especialidade: Soft cream de leite de vacas criadas a pasto (grass-fed) e conservas de carne de veado e de urso (鹿夢缶・ひぐま缶) (citação verbatim na fonte relida)
- ✓ concorda — ficha — 奥伊勢木つつ木館 (Cachorro pode entrar?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — dataset — 道の駅八ッ場ふるさと館 — funcionamento: NÃO (ver citação) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — dataset — みついし — especialidade: Konbu de Mitsuishi, famoso no Japão inteiro; também o Ganso Mitsuishi Yōkan (citação verbatim na fonte relida)
- · sem conferência — ficha — 下諏訪温泉 (Pode tatuagem?) (página casca — o texto relido é curto demais pra conferir (o conteúdo é montado por script); requer navegador/olho)
- ✓ concorda — dataset — とうま — especialidade: Melancia Densuke, vendida na estação na estação do ano, além de melão e milho (citação verbatim na fonte relida)
- ✓ concorda — ficha — 道の駅 あやま (Cachorro pode entrar?) (sem marcador literal na releitura — o nao_diz se sustenta pelo caminho independente)
- · sem conferência — dataset — 道の駅オアシスなんもく — funcionamento: a fonte oficial não diz (campo sem marcador determinístico nesta v1)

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
| 2026-12-05 | 24 | 17 | 0 | 7 | 100.0% |

## Limites declarados

- TETO_OLHO = 0 nesta v1: a conferência é texto + olho de papel; o que o texto não decide sai como sem conferência, nunca como dúvida fabricada.
- Presença mole (palavra-chave) não duvida um nao_diz: menção não é prova. Só marcador literal de proibição/fechamento duvida.
- Dúvida aberta não é fechada pelo revisor: a decisão é do Jarbas e a correção, da família de origem.
- A amostra é sorteada por regra publicada (alto risco sempre; sha256 da data|chave pro restante) — nunca escolhida a dedo.
