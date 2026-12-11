# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-11T10:30:24+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 11853 — dataset: 3; evento: 57; fato: 6677; ficha: 1634; fonte: 1549; lugar: 1634; pergunta: 299
- **Arestas:** 27045 — avaliado_por: 300; extraido_de: 6256; incluido_em: 7027; mudou_em: 238; sobre: 6612; usado_em: 6612
- **Fatos do dataset no grafo:** 6677 de 6677 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 18 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 15 fatos — https://www.city.gyoda.lg.jp/material/files/group/18/r8chikubetsu.pdf
- 11 fatos — https://www.kirara289.jp/
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/fukui/echizenonoarashimanosato.html
- 7 fatos — https://www.michinoeki-tohoku.com/michinoeki/miyagi/184
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/nara/yoshinojiootou.html
- 7 fatos — https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E5%B0%BE%E7%80%AC%E3%81%8B%E3%81%9F%E3%81%97%E3%81%AA
- 7 fatos — https://m-shonanchigasaki.com/
- 7 fatos — https://www.utsunomiya-cvb.org/spot/detail_10009.html

## Maiores centros — lugares (fatos sobre)

- 380 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 52 fatos — 道の駅検索サイト (新潟県・富山県・石川県) (facts.json::道の駅検索サイト (新潟県・富山県・石川県))
- 32 fatos — 道後温泉 (facts.json::道後温泉)
- 24 fatos — 道の駅甘楽 (facts.json::道の駅甘楽)
- 24 fatos — 道の駅霊山たけやま (facts.json::道の駅霊山たけやま)
- 24 fatos — 道の駅 (facts.json::道の駅)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 20 fatos — 車中泊ノート (facts.json::車中泊ノート)
- 16 fatos — 道の駅 甘楽 (facts.json::道の駅 甘楽)
- 16 fatos — 道の駅 六合 (facts.json::道の駅 六合)

## Cobertura e limites declarados

- **Não resolvidos:** 554 registro(s) — evento_sem_fato: 3; lugar_mesmo_nome_nao_fundido: 257; url_sem_ficha: 294. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 24 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 57 de 60 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
