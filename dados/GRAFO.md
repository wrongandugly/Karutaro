# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-03T12:06:13+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 6593 — dataset: 3; evento: 19; fato: 3548; ficha: 956; fonte: 862; lugar: 956; pergunta: 249
- **Arestas:** 13663 — avaliado_por: 249; extraido_de: 3135; incluido_em: 3847; mudou_em: 70; sobre: 3181; usado_em: 3181
- **Fatos do dataset no grafo:** 3548 de 3548 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 17 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 7 fatos — https://www.town.kanra.lg.jp/s-busan/busan/news/01.html
- 7 fatos — https://yamanoideyu.com/gourmet/article.php?p=124
- 7 fatos — https://tabelog.com/akita/A0502/A050201/5000273/
- 7 fatos — https://iwatetabi.jp/spots/5934/
- 7 fatos — https://www.michinoeki.app/stations/304
- 7 fatos — http://www.dynac-japan.com/michinoeki-koga/
- 7 fatos — https://www.city.tono.iwate.jp/handlers/printcontent.cfm?GroupID=46&ContentID=58387&ThisPageURL=https%3A%2F%2Fwww%2Ecity%2Etono%2Eiwate%2Ejp%2Findex%2Ecfm%2F46%2C58387%2C295%2C586%2Chtml&EntryCode=3811
- 7 fatos — https://michinoeki-shirube.com/michinoeki/michinoeki-19080/
- 7 fatos — https://www.kusatsu-onsen.ne.jp/kankou/1680.php

## Maiores centros — lugares (fatos sobre)

- 100 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 28 fatos — 道後温泉 (facts.json::道後温泉)
- 12 fatos — アキタファン (facts.json::アキタファン)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)
- 12 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)
- 12 fatos — 東北「道の駅」連絡会 (facts.json::東北「道の駅」連絡会)
- 8 fatos — 道の駅 六合 (facts.json::道の駅 六合)
- 8 fatos — 白沢 (facts.json::白沢)
- 8 fatos — 道の駅美郷 (facts.json::道の駅美郷)

## Cobertura e limites declarados

- **Não resolvidos:** 84 registro(s) — lugar_mesmo_nome_nao_fundido: 58; url_sem_ficha: 26. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 11 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 19 de 19 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
