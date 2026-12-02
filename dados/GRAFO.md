# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-02T18:52:47+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 5990 — dataset: 3; evento: 15; fato: 3185; ficha: 879; fonte: 785; lugar: 879; pergunta: 244
- **Arestas:** 12225 — avaliado_por: 244; extraido_de: 2772; incluido_em: 3479; mudou_em: 54; sobre: 2838; usado_em: 2838
- **Fatos do dataset no grafo:** 3185 de 3185 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 17 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 7 fatos — https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E3%81%A0%E3%81%84%E3%81%A8%E3%81%86
- 7 fatos — https://www.thr.mlit.go.jp/iwate/yakudati/michinoeki/11_nishine.html
- 7 fatos — https://www.kusatsu-onsen.ne.jp/kankou/1680.php
- 7 fatos — https://www.m-kankou.jp/view_spot/250156.html/
- 7 fatos — https://nakadomari-ctea.jp/archives/shopping/%E9%81%93%E3%81%AE%E9%A7%85%E3%81%93%E3%81%A9%E3%81%BE%E3%82%8A%E3%80%8C%E3%83%9D%E3%83%B3%E3%83%88%E3%83%9E%E3%83%AA%E3%80%8D
- 7 fatos — https://my-michi.com/2025/07/35769824/special-michiko53-6/
- 7 fatos — https://www.city.kuji.lg.jp/soshiki/shokokanko/1/1/5/1528.html
- 7 fatos — https://www.city.tono.iwate.jp/handlers/printcontent.cfm?GroupID=46&ContentID=58387&ThisPageURL=https%3A%2F%2Fwww%2Ecity%2Etono%2Eiwate%2Ejp%2Findex%2Ecfm%2F46%2C58387%2C295%2C586%2Chtml&EntryCode=3811
- 7 fatos — https://hirakawa-gurume.com/hirakawa-onsen/okariyagoten

## Maiores centros — lugares (fatos sobre)

- 96 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 24 fatos — 道後温泉 (facts.json::道後温泉)
- 12 fatos — 宮城県庁 (facts.json::宮城県庁)
- 8 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 8 fatos — 道の駅村田 (facts.json::道の駅村田)
- 8 fatos — 東北「道の駅」連絡会 (facts.json::東北「道の駅」連絡会)
- 8 fatos — 白沢 (facts.json::白沢)
- 8 fatos — アキタファン (facts.json::アキタファン)
- 8 fatos — 道の駅 平泉 (facts.json::道の駅 平泉)
- 8 fatos — 道の駅 六合 (facts.json::道の駅 六合)

## Cobertura e limites declarados

- **Não resolvidos:** 50 registro(s) — lugar_mesmo_nome_nao_fundido: 50. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 11 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 15 de 15 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
