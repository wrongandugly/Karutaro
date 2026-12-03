# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-03T22:17:00+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 7303 — dataset: 3; evento: 20; fato: 3994; ficha: 1033; fonte: 958; lugar: 1033; pergunta: 262
- **Arestas:** 15397 — avaliado_por: 262; extraido_de: 3581; incluido_em: 4306; mudou_em: 74; sobre: 3587; usado_em: 3587
- **Fatos do dataset no grafo:** 3994 de 3994 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 17 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.morioka-hachimantai.jp/spot/1281/
- 7 fatos — https://touwanosato.net/
- 7 fatos — https://www.m-kankou.jp/view_spot/250156.html/
- 7 fatos — https://nakadomari-ctea.jp/archives/shopping/%E9%81%93%E3%81%AE%E9%A7%85%E3%81%93%E3%81%A9%E3%81%BE%E3%82%8A%E3%80%8C%E3%83%9D%E3%83%B3%E3%83%88%E3%83%9E%E3%83%AA%E3%80%8D
- 7 fatos — https://sanriku-travel.jp/archive/contents-2151
- 7 fatos — https://www.walkerplus.com/spot/ar0202s79760/
- 7 fatos — https://daisenkankou.com/near/%E9%81%93%E3%81%AE%E9%A7%85%E3%81%AA%E3%81%8B%E3%81%9B%E3%82%93%E3%80%8C%E3%83%89%E3%83%B3%E3%83%91%E3%83%B3%E7%AF%80%E3%81%AE%E9%87%8C%E3%80%8D
- 7 fatos — https://iwatetabi.jp/spots/69106/

## Maiores centros — lugares (fatos sobre)

- 184 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 28 fatos — 道後温泉 (facts.json::道後温泉)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)
- 12 fatos — 道の駅 (facts.json::道の駅)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)
- 12 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 12 fatos — 東北「道の駅」連絡会 (facts.json::東北「道の駅」連絡会)
- 12 fatos — アキタファン (facts.json::アキタファン)
- 8 fatos — 道の駅まくらがの里こが (facts.json::道の駅まくらがの里こが)

## Cobertura e limites declarados

- **Não resolvidos:** 155 registro(s) — evento_sem_fato: 3; lugar_mesmo_nome_nao_fundido: 68; url_sem_ficha: 84. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 17 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 20 de 23 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
