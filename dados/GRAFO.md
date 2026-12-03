# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-03T22:26:44+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 7267 — dataset: 3; evento: 20; fato: 3974; ficha: 1028; fonte: 953; lugar: 1028; pergunta: 261
- **Arestas:** 15315 — avaliado_por: 261; extraido_de: 3561; incluido_em: 4285; mudou_em: 74; sobre: 3567; usado_em: 3567
- **Fatos do dataset no grafo:** 3974 de 3974 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 17 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.michinoeki-isikawa.com/
- 7 fatos — https://www.michi-no-eki.jp/stations/views/19091
- 7 fatos — https://yunoeki-oyu.jp/
- 7 fatos — https://my-michi.com/2025/07/35769824/special-michiko53-6/
- 7 fatos — https://www.thr.mlit.go.jp/iwate/yakudati/michinoeki/14_shiwa.html
- 7 fatos — https://www.dan-b.com/sp/shops/photo/2764/
- 7 fatos — https://www.michinoeki-tohoku.com/michinoeki/iwate/2625
- 7 fatos — https://life.ja-group.jp/farm/market/detail?id=1698

## Maiores centros — lugares (fatos sobre)

- 184 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 28 fatos — 道後温泉 (facts.json::道後温泉)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 12 fatos — 東北「道の駅」連絡会 (facts.json::東北「道の駅」連絡会)
- 12 fatos — アキタファン (facts.json::アキタファン)
- 12 fatos — 道の駅 (facts.json::道の駅)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)
- 12 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)
- 8 fatos — 白沢 (facts.json::白沢)

## Cobertura e limites declarados

- **Não resolvidos:** 155 registro(s) — evento_sem_fato: 3; lugar_mesmo_nome_nao_fundido: 68; url_sem_ficha: 84. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 22 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 20 de 23 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
