# Pacote Velocidade A — estado (2026-11-30)

Encanamento interno de velocidade. NENHUMA mudança de veredito,
critério, guarda ou armadilha.

## No ar

1. **Mapa de sites oficiais** (`mapa_sites.py` + `mapa-sites.json`)
   461 estações com o site próprio descoberto nos portais regionais
   (Kanto 181/188, Tohoku 153/180, Hokkaido 127/128) em 328 fetches.
   Ligado em `hunt_fact`: com entrada no mapa, o site da estação vira
   o PRIMEIRO candidato oficial (a busca segue valendo pros demais —
   operadores de RV/onsen que a página da estação não cita).
   Consulta: `mapa_sites.site_da_estacao(nome, municipio)` — mesma
   regra estrita do montador (nome NFKC + município).
   Lacunas: Hokuriku é app JS (página vazia por HTTP simples) e os
   portais MLIT (kkr/cbr/qsr/cgr/skr) não foram varridos ainda.
   Reconstruir: `python3 mapa_sites.py` (limite 600 fetches).

2. **Cache de portais** (`cache_paginas.py` + `cache-portais.json`)
   Guarda só a tabela extraída (nome→url) de páginas-índice/legenda
   de portal, TTL de 7 dias, poda automática na gravação. O
   construtor do mapa já lê a tabela Kanto por ele.

3. **Plano-modelo michi** (em `_plan_for`)
   QUERO de fato com details começando por "Onda do robô" não chama
   mais o olho pra planejar: plano fixo com os ids que o olho
   convergiu nas ondas (onsen/car_sleep/dog/closed) e buscas no
   mesmo padrão. Log: "eye plan: MODELO michi (0 eye calls...)".
   O plano é gravado em plans.json como qualquer outro; o cache
   continua sendo consultado primeiro. Produto e fato fora do
   roteiro seguem com plano do olho.

4b. **Prefetch** (em `main` + `hunt_fact`)
   Ao abrir um QUERO, o main dispara uma thread que busca a página
   inicial do PRÓXIMO fato (site do mapa; sem mapa, a página do
   cadastro). O loop de leitura consome o HTML em memória quando a
   URL bate. Tudo com try/except: falhou, a caça segue sequencial.

5. **Turnos de 30 em 30 min** (`.github/workflows/hunt.yml`)
   Cron `15,45 * * * *` (era `15 * * * *`). A concorrência continua
   serializando as rodadas — é o desenho.

## Revertido (não insistir sem antes mudar o contrato)

4a. **Saída antecipada** — parar de ler páginas quando os 4
   critérios já têm resposta com citação da camada oficial.
   REVERTIDA no mesmo dia: a suíte `test_armadilhas.py` reprova
   (3 falhas no grupo "parcial"). O teste codifica um contrato
   real: a fixture responde o critério na 1ª página e a "morte
   simulada" (KeyboardInterrupt) mora na 2ª — com a saída
   antecipada, a caça para na 1ª, a interrupção nunca escapa, a
   entrega parcial/releitura muda de forma. Ou seja: a saída
   antecipada muda o CONTEÚDO da entrega (menos lugares lidos),
   não é só encanamento. Pra tentar de novo: primeiro atualizar o
   contrato do teste parcial com o Jarbas, depois religar.
   (O helper de cobertura era: critério coberto = algum lugar
   oficial com answer de verdict != nao_diz E quote não-vazia,
   pra todo id de criteria.)

## Adendo 2026-11-30 (tarde) — 4a religado como proposta aprovada

O Fabricio aprovou a saída antecipada como PROPOSTA 1 da
auditoria (mudança de comportamento assumida, não encanamento),
junto do freio de visão (proposta 2) e do aborto barato de cota
(proposta 3). O caminho que este documento pedia foi seguido:
PRIMEIRO o contrato do teste parcial foi atualizado com o
Jarbas, DEPOIS o código religou.

- **Saída antecipada ENTRE LUGARES** (`_criterios_cobertos` +
  break no loop de candidatos e guarda no stage 2): para de ler
  candidatos quando TODO critério tem resposta oficial com
  citação. É entre lugares — diferente da tentativa 4a, que era
  por página. Contrato parcial intacto: a fixture do grupo
  "parcial" agora tem 2 critérios e a 1ª página responde só 1
  (cobertura incompleta → a caça segue → a morte da 2ª página
  continua escapando e gerando o parcial de sempre). Teste
  positivo novo: 1ª página com os 4 critérios → a 2ª nem é
  buscada e a entrega sai completa, sem marca de parcial.
- **Freio de visão**: imagens só nos 2 primeiros lugares
  oficiais da estação, e nunca onde o texto já respondeu ≥3
  critérios (de 4). Regras da visão intactas.
- **Aborto de cota** (`EyeQuotaAbort`, code=429): todas as
  lentes descansando/fora do turno com espera mínima >120s →
  a estação aborta como eye_error (parcial já salvo) em vez de
  dormir até 320s; o próximo turno/pista relê. Espera ≤120s
  continua dormindo. Nas pistas expressas o efeito é só falhar
  rápido: entrega com eye_error continua "não paga" e o número
  fica na fila — comportamento estrutural idêntico ao de hoje.
