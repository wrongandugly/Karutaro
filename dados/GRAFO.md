# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-14T10:04:50+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 11854 — dataset: 3; evento: 51; fato: 6545; ficha: 1686; fonte: 1583; lugar: 1686; pergunta: 300
- **Arestas:** 26362 — avaliado_por: 300; extraido_de: 6124; incluido_em: 6895; mudou_em: 215; sobre: 6414; usado_em: 6414
- **Fatos do dataset no grafo:** 6545 de 6545 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 18 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 15 fatos — https://www.city.gyoda.lg.jp/material/files/group/18/r8chikubetsu.pdf
- 11 fatos — https://www.kirara289.jp/
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://aomori-tourism.com/spot/detail_9800.html
- 7 fatos — http://www.m-katsura.com/
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/hyogo/kannabe.html
- 7 fatos — https://michinoeki-local.com/maebashi-akagi-facility-guide/
- 7 fatos — http://www.city.minami-alps.yamanashi.jp/sisetsu/michinoeki-shirane
- 7 fatos — https://www.city.daisen.lg.jp/archive/contents-746

## Maiores centros — lugares (fatos sobre)

- 32 fatos — 道後温泉 (facts.json::道後温泉)
- 28 fatos — 車中泊ノート (facts.json::車中泊ノート)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 20 fatos — 道の駅甘楽 (facts.json::道の駅甘楽)
- 16 fatos — 道の駅 甘楽 (facts.json::道の駅 甘楽)
- 16 fatos — 東北「道の駅」連絡会 (facts.json::東北「道の駅」連絡会)
- 16 fatos — 道の駅霊山たけやま (facts.json::道の駅霊山たけやま)
- 16 fatos — 車中泊まとめWiki (facts.json::車中泊まとめWiki)
- 12 fatos — 道の駅 上野 (facts.json::道の駅 上野)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)

## Cobertura e limites declarados

- **Não resolvidos:** 713 registro(s) — evento_sem_fato: 13; lugar_mesmo_nome_nao_fundido: 287; url_sem_ficha: 413. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 26 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 51 de 64 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
