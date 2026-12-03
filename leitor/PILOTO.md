# PILOTO — a passada de texto nas estações: a conta

**Rodada:** 2026-12-03, em sombra sobre a onda de Aomori
(`leitor/relatorio-piloto.json` tem a conta inteira, estação
por estação). **Veredito do portão: NÃO PROMOVIDO** — a
passada para no piloto. O `hunter.py` não foi tocado, a
fatia de produção não mudou, e nenhuma onda se comporta
diferente por causa deste trabalho.

## O que foi medido

A passada de texto (`leitor/marcadores.py`: marcador literal
inequívoco + a frase como citação, conferida verbatim)
rodou sobre as MESMAS páginas oficiais que o olho leu nas
28 estações de Aomori (QUEROs 172–199, passada completa),
e cada veredito dela foi comparado com o da entrega do
olho (a mescla da montagem, sem as respostas
determinísticas).

## Os números

| medida | olho-primeiro (base) | texto-primeiro (sombra) |
|---|---|---|
| chamadas de olho | **201** (7,18/estação) | **198 estimadas** (7,07/estação) |
| economia estimada | — | **1,5%** (o portão cobrava ≥ 25%) |
| critérios resolvidos | 6 de 84 respondidos pelo olho (78 NÃO DIZ) | **4 de 84** (4,8%) |
| estações concluídas nos 3 critérios da passada | — | **0 de 28** |
| divergências opostas texto×olho | — | **0** |
| citações do texto conferindo verbatim | — | **100%** (4 de 4) |
| dúvidas (tema mencionado sem marcador) | — | 39 → **139,3 por 100 estações** |

Por tema: **onsen 0 de 28 · dog 1 de 28 · shachuhaku 3 de
28**. Duas páginas não puderam ser buscadas na sombra
(QUEROs 190 e 197) — declarado, sem efeito no veredito.

## Por que parou

1. **A economia não existe nesta fatia.** As páginas
   oficiais das estações de Aomori quase nunca trazem a
   política em prosa com marcador literal — nem pro olho:
   a própria base olho-primeiro deixou **78 dos 84
   critérios em NÃO DIZ** na camada oficial (a política
   mora em pictograma, foto, PDF ou página de terceiro —
   os territórios do parser de ícones e do olho, não da
   prosa). Sem marcador, a passada cala — como foi
   desenhada — e calada ela não poupa chamada.
2. **A concordância ficou sem prova.** Nos 4 critérios que
   o texto resolveu, o olho havia se abstido (NÃO DIZ) —
   **zero casos** em que os dois responderam. Concordância
   de 100% sobre zero casos não é evidência; promover com
   ela seria fé, não medição.

O que NÃO aconteceu: nenhuma divergência oposta, nenhuma
citação furada, nenhuma dúvida virando veredito. A passada
é **segura e inútil nesta fatia** — as duas coisas medidas.

## Os 4 casos em que o texto foi além do olho

Ficam registrados pro Jarbas julgar (em sombra, nada
virou fato):

- QUERO 172 （しちのへ）, dog → sim: 「ペット同伴可」
- QUERO 174 （虹の湖）, car_sleep → sim: 「くるま旅施設は、
  車中泊可能な駐車場です。」
- QUERO 175 （わきのさわ）, car_sleep → sim: idem
- QUERO 188 （いなかだて）, car_sleep → sim: idem

Os três de car_sleep são a frase do programa oficial
くるま旅 (o RVパーク das estações): candidato legítimo a
regra nova — **com piloto novo**, nunca por decreto.

## O que fica pronto (e desligado)

- `leitura_texto.py` + `texto_portais.json`: o resolvedor,
  no mesmo encaixe do parser de ícones e do molde Kanto
  (o ponto de integração declarado: o laço de páginas do
  `hunt_fact`, fundindo respostas com `via: "texto"` e
  alimentando `restantes`; divergências em
  `texto_divergencias`, com auto-desligamento por
  (portal, tema)). O patch do hunter foi preparado e
  **não aplicado** — sem portão verde, ele não entra.
- `leitor/piloto.py`: a régua fica. Ampliar as regras
  (programa くるま旅, legendas de pictograma em texto,
  tabelas de preço) exige rodada nova do piloto numa
  fatia nomeada, com o mesmo portão: divergências
  opostas = 0 · concordância ≥ 98% **com casos** ·
  economia ≥ 25% · citações 100%.

## Frente 2 (o núcleo e as cidades)

- `leitor/nucleo.py` está no ar e a família
  `procedimentos/` **já o consome**: a coleta reescrita
  passou na suíte da família no workflow e a corrida real
  devolveu `procedimentos/fatos.json` **byte a byte
  idêntico** (84 fatos, mesmo hash antes e depois).
- `leitor/cidades.py` é o molde do leitor de cidades
  (registro por cidade + temas mudanca/lixo/my_number),
  com testes de fixture verdes — **nenhuma onda de cidade
  rodou** (Gyoda completa segue travada).
