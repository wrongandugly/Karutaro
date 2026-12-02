# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-02T18:25:07+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 5821 — dataset: 3; evento: 14; fato: 3084; ficha: 855; fonte: 763; lugar: 855; pergunta: 247
- **Arestas:** 11823 — avaliado_por: 247; extraido_de: 2671; incluido_em: 3381; mudou_em: 50; sobre: 2737; usado_em: 2737
- **Fatos do dataset no grafo:** 3084 de 3084 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 17 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 7 fatos — https://www.city.tono.iwate.jp/handlers/printcontent.cfm?GroupID=46&ContentID=58387&ThisPageURL=https%3A%2F%2Fwww%2Ecity%2Etono%2Eiwate%2Ejp%2Findex%2Ecfm%2F46%2C58387%2C295%2C586%2Chtml&EntryCode=3811
- 7 fatos — https://yamanoideyu.com/gourmet/article.php?p=124
- 7 fatos — https://www.city.tome.miyagi.jp/kanko/tourism/chisanchisho/suisinnten/mitakidou.html
- 7 fatos — https://my-michi.com/2025/07/35769824/special-michiko53-6/
- 7 fatos — http://www.m-katsura.com/
- 7 fatos — https://www.town.sannohe.aomori.jp/soshiki/machidukuri/kankou/1/5348.html
- 7 fatos — https://www.michinoeki-tohoku.com/michinoeki/aomori/389
- 7 fatos — https://www.takasaki-kankoukyoukai.or.jp/?p=7311
- 7 fatos — https://gunma-kanko.jp/spots/615

## Maiores centros — lugares (fatos sobre)

- 96 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 20 fatos — 道後温泉 (facts.json::道後温泉)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)
- 10 fatos — 白沢 (facts.json::白沢)
- 8 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 8 fatos — 道の駅村田 (facts.json::道の駅村田)
- 8 fatos — 道の駅 甘楽 (facts.json::道の駅 甘楽)
- 8 fatos — 道の駅 六合 (facts.json::道の駅 六合)
- 8 fatos — 道の駅 平泉 (facts.json::道の駅 平泉)
- 8 fatos — 六合 (facts.json::六合)

## Cobertura e limites declarados

- **Não resolvidos:** 48 registro(s) — lugar_mesmo_nome_nao_fundido: 48. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 11 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 14 de 14 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
