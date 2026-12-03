# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-03T12:43:55+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 6658 — dataset: 3; evento: 19; fato: 3601; ficha: 956; fonte: 874; lugar: 956; pergunta: 249
- **Arestas:** 13769 — avaliado_por: 249; extraido_de: 3188; incluido_em: 3900; mudou_em: 70; sobre: 3181; usado_em: 3181
- **Fatos do dataset no grafo:** 3601 de 3601 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 17 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.city.kuji.lg.jp/soshiki/shokokanko/1/1/5/1528.html
- 7 fatos — https://www.tohokukanko.jp/attractions/detail_1635.html
- 7 fatos — https://tabelog.com/akita/A0503/A050301/5004415/
- 7 fatos — https://akita-fun.jp/spots/274
- 7 fatos — https://www.city.daisen.lg.jp/archive/contents-746
- 7 fatos — https://www.michinoeki-shimotsuma.jp/
- 7 fatos — https://nakadomari-ctea.jp/archives/shopping/%E9%81%93%E3%81%AE%E9%A7%85%E3%81%93%E3%81%A9%E3%81%BE%E3%82%8A%E3%80%8C%E3%83%9D%E3%83%B3%E3%83%88%E3%83%9E%E3%83%AA%E3%80%8D
- 7 fatos — https://aomori-tourism.com/spot/detail_337.html

## Maiores centros — lugares (fatos sobre)

- 100 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 28 fatos — 道後温泉 (facts.json::道後温泉)
- 12 fatos — 東北「道の駅」連絡会 (facts.json::東北「道の駅」連絡会)
- 12 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)
- 12 fatos — アキタファン (facts.json::アキタファン)
- 8 fatos — 道の駅 六合 (facts.json::道の駅 六合)
- 8 fatos — 道の駅村田 (facts.json::道の駅村田)
- 8 fatos — 道の駅 甘楽 (facts.json::道の駅 甘楽)

## Cobertura e limites declarados

- **Não resolvidos:** 137 registro(s) — lugar_mesmo_nome_nao_fundido: 58; url_sem_ficha: 79. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 11 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 19 de 19 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
