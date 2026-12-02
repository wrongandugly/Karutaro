# Avaliador de modelos — Japan Ground Truth (v1, INTERNO)

Robô que aplica o benchmark `dados/benchmark-v1.jsonl` nos
modelos gratuitos que a frota alcança, corrige as respostas com
um corretor determinístico e publica o histórico em
`LEADERBOARD.md`.

**Este leaderboard é interno. Publicar é uma decisão separada
do Fabricio** — nada aqui sai do repo sem a palavra dele.

## Como rodar de novo

Três jeitos, todos sem tocar em código:

1. **Agenda**: todo domingo às 03:00 JST o workflow
   `avaliacao.yml` roda a prova sozinho.
2. **Pedido por push**: edite `avaliacao/rodar.json` (qualquer
   mudança, ex.: a data do pedido) e faça push — o workflow
   reconhece o arquivo e roda a prova.
3. **Manual**: `workflow_dispatch` no workflow
   `karutaro-avaliacao`.

Push comum em `avaliacao/**` roda **só os testes offline** —
de propósito: cada corrida gasta cota dos provedores
gratuitos, que é **compartilhada com os olhos das caças**.

## A prova

- Só a **pergunta** é enviada ao modelo. O gabarito
  (`resposta_referencia`, citação, fonte) nunca sai de casa.
- Ordem das perguntas intercalada por categoria (rodízio
  determinístico): uma corrida parcial cobre todas as
  categorias na mesma proporção.
- Antes da prova, um **smoke test** (1 pergunta) por modelo
  candidato de cada provedor; o primeiro que responde roda a
  prova, e a resposta do smoke é reaproveitada como a da
  primeira pergunta. Modelo que falha no smoke entra na lista
  **"não rodaram"** do relatório, com o motivo — nunca some.

## Contrato de resposta (v1)

O modelo deve responder exatamente duas linhas:

```
VEREDITO: <PODE|NAO_PODE|NAO_DIZ>
VALOR: <número puro, fato curto, ou ->
```

- Regra (pode/não pode): veredito + `VALOR: -`
- Preço: `VEREDITO: PODE` + número puro; não sabe →
  `VEREDITO: NAO_DIZ`
- Fato: `VEREDITO: PODE` + fato curto; não sabe → `NAO_DIZ`

## Como a correção funciona (`corretor.py`, sem olho)

A chave sai do próprio benchmark, por regra fixa:

- **politica_local**: o veredito final gravado
  (`: PODE` / `: NÃO PODE`).
- **nao_diz** (armadilhas): a resposta certa é `NAO_DIZ`.
  Inventar `PODE`/`NAO_PODE` = **erro de alucinação**.
- **preco_datado**: o valor `¥…` gravado. O benchmark **não
  declara tolerância** — vale o número **exato**, após
  normalização (fora ¥ e separador de milhar). Uma linha
  herdada cujo gabarito é um veredito (entrada de parque) é
  corrigida como veredito, com a nota registrada no código.
- **fato_estacao**: o **núcleo determinístico** da resposta de
  referência — o valor após `<Lugar> — <critério>:`, cortado no
  primeiro separador de detalhe. Acerto = o VALOR do modelo é
  igual ao núcleo ou o contém (normalizado).

Julgamentos: `acerto`, `erro`, `alucinacao` (só nas
armadilhas), `nao_sei` (declarou NAO_DIZ fora da armadilha;
nas armadilhas é acerto), `ilegivel` (fora do formato fixo —
contada, **nunca** interpretada por palavra-chave solta) e
`falha_chamada` (o provedor falhou; fora dos denominadores).

Métricas por modelo: acerto geral e por categoria, **taxa de
alucinação** (alucinações ÷ armadilhas), taxa de ilegíveis e
acertos de "não sei" (NAO_DIZ corretos nas armadilhas).

## Disciplina de cota (inegociável)

As chaves são as mesmas dos olhos (Groq, Gemini, OpenRouter,
Cloudflare — segredos do repo, nada em código):

- **Teto de chamadas por modelo por corrida** em
  `executor.py` (`CAPS`, ajustável por env
  `AVALIACAO_CAP_<PROVEDOR>`): Groq 260, Gemini 260,
  **OpenRouter 40** (a conta grátis corta em ~50 pedidos/dia
  no total), **Cloudflare 40** (neurons/dia). Estourar o teto
  = corrida **parcial declarada** daquele modelo.
- **Pausa entre chamadas** (`PAUSAS`, env
  `AVALIACAO_PAUSA_<PROVEDOR>`): 2,5–6 s conforme o provedor.
- **Primeiro 429 = aborto gracioso** daquele provedor
  (parcial registrada) e os outros seguem.
- OpenRouter: só modelo `:free` é enviado (a conta não tem
  créditos) — trava herdada dos olhos.

## Como adicionar um modelo

Acrescente o id na lista `CANDIDATOS` do provedor em
`executor.py`, na posição de tentativa desejada, e rode o
smoke (`python3 avaliacao/executor.py --smoke`, com os
segredos no ambiente). Se responder, ele entra na próxima
corrida; se não, aparece em "não rodaram" com o motivo.

## Arquivos

- `executor.py` — aplica a prova e grava
  `resultados/<run_id>.json` (run_id = versão da prova +
  timestamp JST; o relatório traz o hash e o nº de perguntas
  do benchmark usado, todas as respostas cruas e os
  julgamentos).
- `corretor.py` — chaves, parse e julgamentos determinísticos.
- `provedores.py` — clientes dos 4 provedores (texto puro).
- `leaderboard.py` — regenera `LEADERBOARD.md` com o
  histórico completo (corrida nova acrescenta, nunca apaga).
- `teste_avaliacao.py` — testes offline (rede nunca).
- `rodar.json` — arquivo-gatilho da corrida por push.
