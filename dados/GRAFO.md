# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-07T09:40:55+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 11347 — dataset: 3; evento: 58; fato: 6374; ficha: 1567; fonte: 1479; lugar: 1567; pergunta: 299
- **Arestas:** 25803 — avaliado_por: 300; extraido_de: 5961; incluido_em: 6724; mudou_em: 232; sobre: 6293; usado_em: 6293
- **Fatos do dataset no grafo:** 6374 de 6374 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 18 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 15 fatos — https://www.city.gyoda.lg.jp/material/files/group/18/r8chikubetsu.pdf
- 11 fatos — https://www.kirara289.jp/
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/fukui/sakai.html
- 7 fatos — https://www.kkr.mlit.go.jp/road/michi_no_eki/contents/hyogo/kobefruitflowerparkozo.html
- 7 fatos — https://iwatetabi.jp/spots/5934/
- 7 fatos — http://muratamachi.info/
- 7 fatos — https://www.cbr.mlit.go.jp/michinoeki/shizuoka/shizuoka22.html
- 7 fatos — https://www.city.tono.iwate.jp/handlers/printcontent.cfm?GroupID=46&ContentID=58387&ThisPageURL=https%3A%2F%2Fwww%2Ecity%2Etono%2Eiwate%2Ejp%2Findex%2Ecfm%2F46%2C58387%2C295%2C586%2Chtml&EntryCode=3811

## Maiores centros — lugares (fatos sobre)

- 388 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 52 fatos — 道の駅検索サイト (新潟県・富山県・石川県) (facts.json::道の駅検索サイト (新潟県・富山県・石川県))
- 28 fatos — 道後温泉 (facts.json::道後温泉)
- 24 fatos — 道の駅甘楽 (facts.json::道の駅甘楽)
- 24 fatos — 道の駅 (facts.json::道の駅)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 16 fatos — 道の駅霊山たけやま (facts.json::道の駅霊山たけやま)
- 12 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 12 fatos — 道の駅 甘楽 (facts.json::道の駅 甘楽)
- 12 fatos — 道の駅上野 (facts.json::道の駅上野)

## Cobertura e limites declarados

- **Não resolvidos:** 548 registro(s) — evento_sem_fato: 11; lugar_mesmo_nome_nao_fundido: 243; url_sem_ficha: 294. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 20 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 58 de 69 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
