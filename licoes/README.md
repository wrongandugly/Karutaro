# O laço de lições do Karutaro

Reflexion com coleira (2026-12-01, piloto aprovado pelo Fabricio):
o robô-leitor aprende com os próprios erros — a lápis, em mesa
pequena, com prova, e com o Jarbas conferindo.

## As peças

| Arquivo | O que é |
|---|---|
| `ativas.md` | Lições de método promovidas. O olho as lê no começo de cada leitura (injeção em `eye_read_page` no `hunter.py`). |
| `propostas.json` | Lições propostas pela reflexão, com estado: `provisoria` → (3 passes no gabarito + portão) → `promovida`; ou `rejeitada` (validador) / `segurada` (Jarbas decide). |
| `seguradas.md` | Fila do Jarbas: possíveis conflitos com as ARMADILHAS e lições com tom de julgamento, cada uma com motivo e prova. |
| `metricas.json` | Contadores por corrida e acumulados do laço (leituras, dúvidas escaladas, invalidações, lições propostas/promovidas/rejeitadas/seguradas). |
| `canary.json` | As 5 primeiras leituras após cada promoção, marcadas pra amostragem. |

## O ciclo

1. **Colheita** (`licoes.py refletir`, passo do workflow da caça):
   junta as divergências reais do turno — diffs do gabarito,
   contradições marcadas, NÃO DIZ com camada-irmã respondendo,
   flips da memória viva. Sem divergência, sem lição.
2. **Reflexão**: UMA chamada do olho (rodízio da frota, cotas
   grátis) propõe lições de método no formato fixo, com prova.
3. **Validador** (determinístico): lição é método — quem afirma
   veredito de um lugar ou afrouxa o NÃO DIZ é rejeitada; quem
   soa como julgamento é segurada.
4. **Portão** (`licoes.py auto-teste`, no workflow do auto-teste
   e no `licoes.yml`): a candidata roda o gabarito injetada no
   olho. Passe = caso-alvo certo + suíte sem regredir. 3 passes
   em corridas separadas + validador + checagem de contradição
   (ARMADILHAS) = promovida pra `ativas.md`. Conflito ou
   julgamento: `seguradas.md`, e o robô nunca promove sozinho.
5. **Canary**: as 5 leituras seguintes à promoção ficam
   marcadas em `canary.json`.

## As travas (não negociáveis)

- Lição ensina **onde/como procurar** — jamais **o que concluir**.
- O chão do NÃO DIZ não se move: lição nenhuma autoriza chute.
- Sem prova (citação + URL), sem lição.
- Regra permanente do Fabricio ganha de qualquer lição.
- Tudo é arquivo versionado: lição errada se reverte, e as
  fichas afetadas se relêem pelo procedimento de invalidação.
