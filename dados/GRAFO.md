# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-03T22:30:17+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 7260 — dataset: 3; evento: 20; fato: 3970; ficha: 1027; fonte: 952; lugar: 1027; pergunta: 261
- **Arestas:** 15299 — avaliado_por: 261; extraido_de: 3557; incluido_em: 4281; mudou_em: 74; sobre: 3563; usado_em: 3563
- **Fatos do dataset no grafo:** 3970 de 3970 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 17 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.michinoeki-tohoku.com/michinoeki/iwate/2625
- 7 fatos — https://visithachinohe.com/spot/michinoeki_nango/
- 7 fatos — https://www.city.nikko.lg.jp/soshiki/6/1029/2/808.html
- 7 fatos — https://www.m-kankou.jp/view_spot/250156.html/
- 7 fatos — https://www.tohokukanko.jp/attractions/detail_1006851.html
- 7 fatos — https://www.city.tome.miyagi.jp/kanko/tourism/see/tokusan/shop_065.html
- 7 fatos — https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E3%81%8F%E3%82%8D%E3%81%BB%E3%81%AD%E3%83%BB%E3%82%84%E3%81%BE%E3%81%B3%E3%81%93
- 7 fatos — https://www.takasaki-kankoukyoukai.or.jp/?p=7311

## Maiores centros — lugares (fatos sobre)

- 184 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 28 fatos — 道後温泉 (facts.json::道後温泉)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 12 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 12 fatos — アキタファン (facts.json::アキタファン)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)
- 12 fatos — 東北「道の駅」連絡会 (facts.json::東北「道の駅」連絡会)
- 12 fatos — 道の駅 (facts.json::道の駅)
- 8 fatos — 道の駅村田 (facts.json::道の駅村田)

## Cobertura e limites declarados

- **Não resolvidos:** 155 registro(s) — evento_sem_fato: 3; lugar_mesmo_nome_nao_fundido: 68; url_sem_ficha: 84. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 23 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 20 de 23 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
