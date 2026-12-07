# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-07T13:08:37+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 11454 — dataset: 3; evento: 61; fato: 6438; ficha: 1583; fonte: 1487; lugar: 1583; pergunta: 299
- **Arestas:** 26047 — avaliado_por: 300; extraido_de: 6017; incluido_em: 6788; mudou_em: 244; sobre: 6349; usado_em: 6349
- **Fatos do dataset no grafo:** 6438 de 6438 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 18 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 15 fatos — https://www.city.gyoda.lg.jp/material/files/group/18/r8chikubetsu.pdf
- 11 fatos — https://www.kirara289.jp/
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/kyoto/tanbamakesu.html
- 7 fatos — https://maruchiba.jp/spot/detail_10365.html
- 7 fatos — https://maruchiba.jp/spot/detail_10257.html
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/shiga/ainotsuchiyama.html
- 7 fatos — https://www.pref.miyagi.jp/soshiki/nh-sgsin-n/cyokubaijyo-os-michinoekiosaki.html
- 7 fatos — https://www.city.kuji.lg.jp/soshiki/shokokanko/1/1/5/1522.html

## Maiores centros — lugares (fatos sobre)

- 388 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 52 fatos — 道の駅検索サイト (新潟県・富山県・石川県) (facts.json::道の駅検索サイト (新潟県・富山県・石川県))
- 28 fatos — 道後温泉 (facts.json::道後温泉)
- 24 fatos — 道の駅甘楽 (facts.json::道の駅甘楽)
- 24 fatos — 道の駅 (facts.json::道の駅)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 16 fatos — 道の駅霊山たけやま (facts.json::道の駅霊山たけやま)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)
- 12 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)

## Cobertura e limites declarados

- **Não resolvidos:** 547 registro(s) — evento_sem_fato: 10; lugar_mesmo_nome_nao_fundido: 243; url_sem_ficha: 294. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 20 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 61 de 71 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
