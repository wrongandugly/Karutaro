# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-03T22:13:36+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 7303 — dataset: 3; evento: 20; fato: 3994; ficha: 1033; fonte: 958; lugar: 1033; pergunta: 262
- **Arestas:** 15397 — avaliado_por: 262; extraido_de: 3581; incluido_em: 4306; mudou_em: 74; sobre: 3587; usado_em: 3587
- **Fatos do dataset no grafo:** 3994 de 3994 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 17 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 7 fatos — https://michi-takanosu.sakura.ne.jp/
- 7 fatos — https://agakanren.com/tourism/341/
- 7 fatos — https://www.kohalab.com/ogo-gf-bokujo/about/
- 7 fatos — https://rokunohe.pensions-yoyaku.com/
- 7 fatos — https://www.city.tono.iwate.jp/handlers/printcontent.cfm?GroupID=46&ContentID=58387&ThisPageURL=https%3A%2F%2Fwww%2Ecity%2Etono%2Eiwate%2Ejp%2Findex%2Ecfm%2F46%2C58387%2C295%2C586%2Chtml&EntryCode=3811
- 7 fatos — http://akita-misato.com/gantaro/
- 7 fatos — https://aomori-tourism.com/spot/detail_337.html
- 7 fatos — https://tabelog.com/akita/A0503/A050301/5004415/

## Maiores centros — lugares (fatos sobre)

- 184 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 28 fatos — 道後温泉 (facts.json::道後温泉)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 12 fatos — アキタファン (facts.json::アキタファン)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)
- 12 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 12 fatos — 道の駅 (facts.json::道の駅)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)
- 12 fatos — 東北「道の駅」連絡会 (facts.json::東北「道の駅」連絡会)
- 8 fatos — 道の駅 六合 (facts.json::道の駅 六合)

## Cobertura e limites declarados

- **Não resolvidos:** 155 registro(s) — evento_sem_fato: 3; lugar_mesmo_nome_nao_fundido: 68; url_sem_ficha: 84. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 17 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 20 de 23 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
