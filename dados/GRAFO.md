# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-11T19:51:09+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 11360 — dataset: 3; evento: 55; fato: 6261; ficha: 1613; fonte: 1515; lugar: 1613; pergunta: 300
- **Arestas:** 25130 — avaliado_por: 300; extraido_de: 5840; incluido_em: 6611; mudou_em: 229; sobre: 6075; usado_em: 6075
- **Fatos do dataset no grafo:** 6261 de 6261 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 18 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 15 fatos — https://www.city.gyoda.lg.jp/material/files/group/18/r8chikubetsu.pdf
- 11 fatos — https://www.kirara289.jp/
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.miyagi-kankou.or.jp/theme/detail.php?id=21690
- 7 fatos — https://www.city.katori.lg.jp/nogyo_sangyo/koryu/k_eki.html
- 7 fatos — https://sakura-navi.net/tourism-speciality/road-station-kituregawa/
- 7 fatos — https://www.michinoeki-ashigara.com/
- 7 fatos — https://www.michinoeki-tohoku.com/michinoeki/iwate/552
- 7 fatos — https://www.city.minamiboso.chiba.jp/0000022502.html

## Maiores centros — lugares (fatos sobre)

- 32 fatos — 道後温泉 (facts.json::道後温泉)
- 24 fatos — 道の駅甘楽 (facts.json::道の駅甘楽)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 20 fatos — 道の駅霊山たけやま (facts.json::道の駅霊山たけやま)
- 20 fatos — 車中泊ノート (facts.json::車中泊ノート)
- 16 fatos — 道の駅 甘楽 (facts.json::道の駅 甘楽)
- 16 fatos — 道の駅 六合 (facts.json::道の駅 六合)
- 12 fatos — 道の駅 上野 (facts.json::道の駅 上野)
- 12 fatos — 車中泊まとめWiki (facts.json::車中泊まとめWiki)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)

## Cobertura e limites declarados

- **Não resolvidos:** 675 registro(s) — evento_sem_fato: 5; lugar_mesmo_nome_nao_fundido: 257; url_sem_ficha: 413. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 27 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 55 de 60 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
