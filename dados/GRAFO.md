# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-16T03:10:40+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 12274 — dataset: 3; evento: 51; fato: 6787; ficha: 1751; fonte: 1631; lugar: 1751; pergunta: 300
- **Arestas:** 27370 — avaliado_por: 300; extraido_de: 6358; incluido_em: 7137; mudou_em: 215; sobre: 6680; usado_em: 6680
- **Fatos do dataset no grafo:** 6787 de 6787 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 18 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 15 fatos — https://www.city.gyoda.lg.jp/material/files/group/18/r8chikubetsu.pdf
- 11 fatos — https://www.kirara289.jp/
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.pref.gunma.jp/site/yamba/500102.html
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/hyogo/inagawa.html
- 7 fatos — https://www.michinoeki-tohoku.com/michinoeki/iwate/2625
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/shiga/ainotsuchiyama.html
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/wakayama/negorosakuranosato.html
- 7 fatos — http://mkobuchisawa.jp/

## Maiores centros — lugares (fatos sobre)

- 32 fatos — 道後温泉 (facts.json::道後温泉)
- 28 fatos — 車中泊ノート (facts.json::車中泊ノート)
- 20 fatos — 道の駅甘楽 (facts.json::道の駅甘楽)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 16 fatos — 東北「道の駅」連絡会 (facts.json::東北「道の駅」連絡会)
- 16 fatos — 車中泊まとめWiki (facts.json::車中泊まとめWiki)
- 16 fatos — 道の駅 甘楽 (facts.json::道の駅 甘楽)
- 16 fatos — 道の駅上野 (facts.json::道の駅上野)
- 12 fatos — アキタファン (facts.json::アキタファン)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)

## Cobertura e limites declarados

- **Não resolvidos:** 723 registro(s) — evento_sem_fato: 13; lugar_mesmo_nome_nao_fundido: 299; url_sem_ficha: 411. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 23 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 51 de 64 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
