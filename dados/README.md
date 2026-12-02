# Braço de dados da Againdex — `dados/`

A Againdex virada para as máquinas (modelo Scale AI, decisão de
2026-12-02): o mesmo banco verificado que alimenta a casa ganha um
segundo cliente — quem constrói IA e precisa de verdade conferida
sobre o Japão real. A casa continua sendo a vitrine pública da
qualidade; este braço é a embalagem dessa qualidade como produto.

## As peças

1. **empacotador.py** — congela o banco verificado do repo
   (facts.json, ondas do diretório, preços oficiais e-Stat/MAFF/ANRE,
   fichas de hotel da análise) em `dataset-v1.jsonl`: um fato por
   linha `{fato, categoria, citacao, fonte, url, data_verificacao}`,
   mais `metricas.json` (o número público da qualidade: % com
   citação verbatim, NÃO DIZ por tópico, contagens por fonte) e
   `CHANGELOG.md`.
2. **gerador.py** — fábrica do benchmark **Japan Ground Truth**:
   monta `benchmark-v1.jsonl` SÓ do dataset (alvo 300: 120 políticas
   de lugares · 80 preços datados · 60 fatos de estações · 40
   NÃO DIZ deliberados, a categoria que mede alucinação). Falta é
   registrada em `benchmark-resumo.json`, nunca preenchida com
   invenção. Escreve também `amostra-50.jsonl`, a amostra grátis.
3. **validador.py** — o portão: número sem procedência não publica.
   Falha a corrida se faltar campo, citação (onde ela é devida) ou
   procedência (fonte + data) em qualquer linha/pergunta.

## Regras que não se quebram

- Zero IA/olho neste braço: código determinístico puro. O orçamento
  de olho é das caçadas de estações.
- Fato sem citação verbatim no banco NÃO entra no dataset (é
  contado como excluído nas métricas, nunca maquiado).
- NÃO DIZ é categoria, não defeito: a fonte oficial não dizer é um
  fato verificado — a procedência é a fonte conferida + a data.
- Licenciar para todos, exclusividade nunca (lição do caso
  Scale×Meta).

## Como roda

Automático: qualquer push em `dados/**` dispara
`.github/workflows/dados.yml` (empacotador → gerador → validador →
testes → grava as saídas via salva.py).

Manual: `python3 -m dados.empacotador && python3 -m dados.gerador
&& python3 -m dados.validador` e `python3 -m dados.teste_dados`.

Peças seguintes (ainda NÃO aprovadas/construídas): leaderboard
público (a vitrine de avaliação, equivalente ao SEAL da Scale) e a
página de licenciamento.
