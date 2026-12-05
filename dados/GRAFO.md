# AGAINDEX Knowledge Graph — a janela humana

Gerado em 2026-12-05T10:27:51+09:00 por dados/grafo.py. Camada DERIVADA sobre a genealogia + a memória + o dataset: a verdade continua nas fichas e no dataset — o grafo é o mapa das entidades e das relações gravadas entre elas, regenerado a cada corrida, nunca editado à mão.

## Tamanho

- **Nós:** 9480 — dataset: 3; evento: 44; fato: 5307; ficha: 1280; fonte: 1279; lugar: 1280; pergunta: 287
- **Arestas:** 20723 — avaliado_por: 287; extraido_de: 4894; incluido_em: 5644; mudou_em: 170; sobre: 4864; usado_em: 4864
- **Fatos do dataset no grafo:** 5307 de 5307 linhas (100.0%) — identidades distintas (fato, url); 0 linha(s) duplicada(s) da mesma identidade, contadas, viram um nó só.

## Maiores centros — fontes (fatos extraídos)

- 18 fatos — https://www.jalan.net/ranking/onsen/SML_160605.html
- 15 fatos — https://www.city.gyoda.lg.jp/material/files/group/18/r8chikubetsu.pdf
- 11 fatos — https://www.kirara289.jp/
- 10 fatos — https://maebashi-akagi.jp/
- 9 fatos — https://www.cfa.go.jp/policies/kokoseido/jidouteate/annai
- 8 fatos — https://www.hitachiota-michinoeki.jp/
- 7 fatos — http://www.town.daigo.ibaraki.jp/page/page000026.html
- 7 fatos — http://www.nomekoiyu.com/
- 7 fatos — https://www.town.kanna.gunma.jp/soshiki/sangyokensetsuka/8/80.html
- 7 fatos — https://www.michinoeki-ashigara.com/

## Maiores centros — lugares (fatos sobre)

- 384 fatos — 道の駅よしおか温泉 (facts.json::道の駅よしおか温泉)
- 32 fatos — 道後温泉 (facts.json::道後温泉)
- 20 fatos — 道の駅おが (facts.json::道の駅おが)
- 16 fatos — 道の駅霊山たけやま (facts.json::道の駅霊山たけやま)
- 16 fatos — 道の駅甘楽 (facts.json::道の駅甘楽)
- 16 fatos — 道の駅 甘楽 (facts.json::道の駅 甘楽)
- 12 fatos — 道の駅 (facts.json::道の駅)
- 12 fatos — 道の駅 公式ホームページ 全国「道の駅」連絡会 (facts.json::道の駅 公式ホームページ 全国「道の駅」連絡会)
- 12 fatos — 道の駅 大館ゆのさとう温泉 (facts.json::道の駅 大館ゆのさとう温泉)
- 12 fatos — アキタファン (facts.json::アキタファン)

## Cobertura e limites declarados

- **Não resolvidos:** 437 registro(s) — evento_sem_fato: 19; lugar_mesmo_nome_nao_fundido: 124; url_sem_ficha: 294. Nada foi fundido ou ligado por palpite: identidade não resolvida vira nó separado e conta, com o motivo.
- **Fichas lidas sem fato no dataset:** 21 — não viram nó (contadas na genealogia).
- **Métricas ligadas a fatos:** 0 — métrica só vira nó/aresta quando a genealogia a liga a uma página por campo gravado; as métricas agregadas do braço aparecem no relatório de impacto como 'a reconstruir', não como aresta.
- **Eventos ligados a fatos:** 44 de 63 — evento casa com o fato por (url + nome gravado no prefixo); o resto é memória sem fato correspondente no dataset de hoje.
- **Fora da v1 (declarado, não fingido):** identidade geográfica completa (o mesmo lugar em famílias diferentes continua como nós distintos), distâncias e arestas entre lugares — é o robô geográfico, peça futura.

## Como consultar

`python3 -m dados.grafo vizinhos <id do nó | URL da fonte | nome do lugar>` — tudo que se conecta à entidade, por tipo de relação.

`python3 -m dados.grafo impacto <URL-fonte>` — o impacto da fonte em linguagem de grafo + o relatório de impacto da genealogia.
