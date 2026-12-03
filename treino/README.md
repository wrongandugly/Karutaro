# TREINO — os pares de comportamento da Againdex

Gerado por `dados/treino.py` (determinístico, zero olho/IA),
a partir do dataset verificado. Contagens vivas em
`resumo.json` — este README guarda o desenho, não os números.

## O que é

O dataset diz **o quê** a fonte oficial diz. Estes pares
ensinam **como responder**: cada um é uma conversa
(user/assistant) cuja resposta-modelo segue um contrato
travado de comportamento —

1. **o veredito primeiro**;
2. **a frase da fonte, palavra por palavra**, como prova;
3. **a fonte nomeada + a data da conferência**.

## Os tipos

| Tipo | Nasce de | O que ensina |
|---|---|---|
| **A** | fato com citação verbatim | responder citando a prova |
| **B** | fato `nao_diz` | **abster-se**: declarar que a fonte oficial foi conferida, que ela não informa, e não chutar |
| **C** | fato com citação **vencido** (robô de validade) | responder com a data e o aviso de que pode ter mudado |
| **T-virada** | evento de virada do vigia (memória histórica) | a resposta certa **naquela data** — antes × depois |
| **T-serie** | série mensal do IPC (e-Stat, 120 meses) | contraste de valores entre meses, com fonte |

Arquivos: `pares-v1.jsonl` (A/B/C) ·
`contraste-temporal-v1.jsonl` (T) · `amostra-treino.jsonl`
(amostra determinística e espalhada dos pares de
comportamento — na geração atual são 60 pares A/B; os pares
de contraste temporal são poucos e estão completos no
arquivo próprio) ·
`genealogia-treino.json` (cada par → sua origem, por campo
gravado) · `resumo.json` (contagens e exclusões da geração).

## As regras que protegem o conjunto

- **Holdout por lugar (inegociável):** treino e benchmark
  Japan Ground Truth **nunca compartilham o mesmo lugar**.
  Fato de lugar que está no benchmark não gera par —
  excluído e contado no `resumo.json`. Treinar com a própria
  prova transformaria o leaderboard em fraude.
- **Portões de procedência:** par sem citação verbatim (A/C),
  sem veredito idêntico ao do fato, ou sem data de
  conferência **não nasce** — excluído e contado por motivo.
- **Perguntas por gabaritos fixos** (PT formal, PT direta,
  EN ou JA alternando), versionados no código do gerador.
  Nenhuma pergunta ou resposta é gerada por IA.
- **C pode nascer zero** enquanto o banco é jovem (nada
  vencido ainda) — o `resumo.json` declara o número honesto;
  a máquina está provada nos testes com fatos envelhecidos
  de fixture.

## Honestidade de escala

Isto é um conjunto de **ajuste fino e de comportamento** —
milhares de pares de alta qualidade com procedência completa
—, **não** um conjunto de pré-treino. É deliberado: é o
tamanho que o mercado de dados de especialistas (o molde
Surge) vende caro, e é onde a nossa matéria-prima exclusiva
— o NÃO DIZ medido, com fonte e data — vale mais.
