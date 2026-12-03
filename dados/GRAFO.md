# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-03T22:13:17+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 7349 — dataset: 3; evento: 23; fato: 4018; ficha: 1039; fonte: 964; lugar: 1039; pergunta: 263
- **Arestas:** 15507 — avaliado_por: 263; extraido_de: 3605; incluido_em: 4331; mudou_em: 86; sobre: 3611; usado_em: 3611
- **Fatos do dataset no grafo:** 4018 de 4018 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 17 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.takasaki-kankoukyoukai.or.jp/?p=7311
- 7 fatos — https://www.kusatsu-onsen.ne.jp/kankou/1680.php
- 7 fatos — http://michinoekioga.co.jp/
- 7 fatos — https://www.akita-tourism.com/member/content/91
- 7 fatos — https://www.town.kanra.lg.jp/s-busan/busan/news/01.html
- 7 fatos — https://akita-fun.jp/spots/93
- 7 fatos — https://life.ja-group.jp/farm/market/detail?id=1698
- 7 fatos — https://aomori-tourism.com/spot/detail_318.html

## Maiores centros — lugares (fatos sobre)

- 184 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 28 fatos — 道後温泉 (facts.json::道後温泉)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 12 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 12 fatos — 道の駅 (facts.json::道の駅)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)
- 12 fatos — 東北「道の駅」連絡会 (facts.json::東北「道の駅」連絡会)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)
- 12 fatos — アキタファン (facts.json::アキタファン)
- 8 fatos — Não identificado (facts.json::Não identificado)

## Cobertura e limites declarados

- **Não resolvidos:** 152 registro(s) — lugar_mesmo_nome_nao_fundido: 68; url_sem_ficha: 84. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 11 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 23 de 23 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
