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
4. **nomes.py** — a guarda de nome de lugar (`nome_lixo`): string de
   erro/status HTTP, domínio, token interno ou fragmento NÃO é nome
   de lugar. O empacotador quarentena na entrada (conta e lista em
   `metricas.json`), o gerador filtra de novo (defesa em
   profundidade) e o validador derruba a corrida se algum nome-lixo
   escapar. Lição de 2026-12-02, registrada em `ARMADILHAS.md` nº 10.
5. **qualidade.py** — o painel: agrega as medidas de qualidade que
   a frota já produz espalhadas (métricas do dataset, resumo do
   benchmark, cobertura do diretório, turnos/pilha dos difíceis,
   livro do laço de lições, cesta da vida, estados da análise) em
   `painel-qualidade.json` + `PAINEL.md`. Cada métrica carrega
   `{valor, fonte_arquivo, data}` e a conta aberta; métrica sem
   base nos arquivos entra como NÃO DIZ da métrica — nunca
   estimada. Sem nota única de vaidade. O portão
   `validar_painel` (também chamado pelo validador) derruba a
   corrida se alguma métrica sair sem procedência. Painel
   INTERNO: a publicação vem com a vitrine (leaderboard).

## Regras que não se quebram

- Zero IA/olho neste braço: código determinístico puro. O orçamento
  de olho é das caçadas de estações.
- Fato sem citação verbatim no banco NÃO entra no dataset (é
  contado como excluído nas métricas, nunca maquiado).
- NÃO DIZ é categoria, não defeito: a fonte oficial não dizer é um
  fato verificado — a procedência é a fonte conferida + a data.
- Nome-lixo nunca publica: erro de página ("403 Forbidden"),
  domínio ou token no lugar do nome do lugar = quarentena contada
  e listada, jamais silenciosa — e o nome certo nunca é inventado;
  o lugar volta pela releitura da fonte.
- Licenciar para todos, exclusividade nunca (lição do caso
  Scale×Meta).

## Como roda

Automático: qualquer push em `dados/**` dispara
`.github/workflows/dados.yml` (testes → empacotador → gerador →
validador → painel de qualidade → grava as saídas via salva.py).

Manual: `python3 -m dados.empacotador && python3 -m dados.gerador
&& python3 -m dados.validador && python3 -m dados.qualidade` e
`python3 -m dados.teste_dados && python3 -m dados.teste_qualidade`.

Peças seguintes (ainda NÃO aprovadas/construídas): leaderboard
público (a vitrine de avaliação, equivalente ao SEAL da Scale) e a
página de licenciamento.
