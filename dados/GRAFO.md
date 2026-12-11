# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-11T13:03:19+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 11826 — dataset: 3; evento: 55; fato: 6638; ficha: 1612; fonte: 1607; lugar: 1612; pergunta: 299
- **Arestas:** 26643 — avaliado_por: 300; extraido_de: 6217; incluido_em: 6988; mudou_em: 230; sobre: 6454; usado_em: 6454
- **Fatos do dataset no grafo:** 6638 de 6638 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 18 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 15 fatos — https://www.city.gyoda.lg.jp/material/files/group/18/r8chikubetsu.pdf
- 11 fatos — https://www.kirara289.jp/
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.morioka-hachimantai.jp/spot/1281/
- 7 fatos — https://www.city.tochigi.lg.jp/site/tourism/1451.html
- 7 fatos — https://www.cbr.mlit.go.jp/michinoeki/mie/mie10.html
- 7 fatos — https://wakuwakuotaki.jp/sightseeing/%E9%81%93%E3%81%AE%E9%A7%85-%E3%81%9F%E3%81%91%E3%82%86%E3%82%89%E3%81%AE%E9%87%8C%E3%81%8A%E3%81%8A%E3%81%9F%E3%81%8D
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/hyogo/syukubamatihirafuku.html
- 7 fatos — https://www.walkerplus.com/spot/ar0202s79760/

## Maiores centros — lugares (fatos sobre)

- 380 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 32 fatos — 道後温泉 (facts.json::道後温泉)
- 24 fatos — 道の駅甘楽 (facts.json::道の駅甘楽)
- 20 fatos — 車中泊ノート (facts.json::車中泊ノート)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 20 fatos — 道の駅霊山たけやま (facts.json::道の駅霊山たけやま)
- 16 fatos — 道の駅 六合 (facts.json::道の駅 六合)
- 16 fatos — 道の駅 甘楽 (facts.json::道の駅 甘楽)
- 12 fatos — Karutaro (facts.json::Karutaro)
- 12 fatos — 道の駅 上野 (facts.json::道の駅 上野)

## Cobertura e limites declarados

- **Não resolvidos:** 675 registro(s) — evento_sem_fato: 5; lugar_mesmo_nome_nao_fundido: 257; url_sem_ficha: 413. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 25 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 55 de 60 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
