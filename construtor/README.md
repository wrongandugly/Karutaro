# Construtor-robô da frota Karutaro

Membro da frota que **recebe uma receita e executa a
obra-padrão sozinho**, na cota gratuita (GitHub Actions +
olhos da rotação que a frota já usa). Nasceu da decisão do
Fabricio em 2026-12-07: tirar as obras repetitivas da cota do
Jarbas — a ele ficam **a receita** (a spec, escrita por ele) e
**a conferência** (ler o relatório e conferir a entrega).

O construtor **não inventa desenho**: a primeira vez de
qualquer coisa é do Jarbas. O construtor repete, com portões,
o que já virou molde.

## Anatomia

- `receitas/<id>.md` — as receitas. Cada uma é um Markdown com
  um bloco ```json (a spec) + texto livre de instruções.
  `_MODELO.md` é o molde preenchível (o construtor ignora
  arquivos começando com `_`).
- `executor.py` — o executor: lê as receitas pendentes, roda a
  classe de obra pedida, aplica os portões e os tetos, grava a
  entrega (só no verde) e o relatório (sempre).
- `teste_construtor.py` — a suíte offline (portão do
  workflow): parse/validação da receita, portão de termos,
  tetos, comportamento de parada, validação de candidato e o
  caminho verde — tudo com buscar/olho falsificados, sem rede.
- `estado.json` — o caderno do construtor: por receita, o
  último desfecho (`pronto`/`parado`), quando, o relatório e a
  saída. Receita `pronto` não roda de novo; `parado` continua
  pendente pra nova tentativa (a dúvida fica registrada).
- `relatorios/<id>-<data-hora>.md` — um relatório por corrida:
  fontes e portão, olho usado, limites, confirmados, excluídos
  com motivo e o desfecho. **É o que o Jarbas confere.**

## Como disparar

Push em `construtor/receitas/**` (é o gatilho do workflow
`.github/workflows/construtor.yml` — o PAT do Jarbas não tem
permissão de dispatch, e na frota push é o gatilho padrão).
**Sem agenda**: o construtor só trabalha quando uma receita é
empurrada; nenhuma corrida por relógio.

## O formato da receita

| Campo | O que é |
|---|---|
| `id` | slug da obra (= nome do arquivo, sem `.md`) |
| `classe` | a classe de obra (hoje só `fila-semente`) |
| `estado` | `pendente` = aguardando o construtor |
| `titulo`, `objetivo` | o que a obra é e pra quê |
| `fontes` | entradas nomeadas: `nome` (quem publica a lista), `prefeitura`, `entradas` (URLs das páginas de lista), `padrao_detalhe` (regex do URL de detalhe de cada casa) |
| `saida` | caminho da entrega dentro do repo |
| `limites` | tetos DUROS por corrida: `max_chamadas_olho`, `max_paginas`, `max_candidatos`, `tempo_max_seg` — estourar qualquer um para a obra sem publicar |
| `minimo_confirmados` | (fila-semente) mínimo de candidatos confirmados pra semente valer publicação |
| `minimo_por_fonte` | (fila-semente, opcional) mínimo de confirmados de CADA fonte aprovada — metade da receita não se declara pronta |
| `pronto_quando` | o que constitui "pronto" (a parte mecânica — portões, tetos, mínimo — o executor confere) |

O texto livre depois do bloco JSON são instruções pro olho,
**dentro** das regras da classe: instrução nenhuma afrouxa
portão, teto ou validação.

## A classe `fila-semente` (a única do piloto)

Monta a fila-semente de casas de banho de listas oficiais
nomeadas — **sem ler nenhuma casa** (a leitura é do leitor da
fatia, depois). Passos:

1. **Portão de termos** por fonte: robots.txt do host (regra
   que case com alguma entrada = fonte reprovada) +
   acessibilidade real das entradas (bloqueio/erro = reprovada).
   O portão verifica a parte mecânica; a interpretação de
   termos em texto corrido não é trabalho do robô — a receita
   só recebe fontes nomeadas e liberadas por decisão humana, e
   o robô re-verifica o portão a cada corrida. Todas as fontes
   reprovadas = obra parada, sem entrega.
2. **Coleta de detalhes**: das páginas de entrada, os links
   que casam com `padrao_detalhe` (URLs reais do HTML — o olho
   nunca inventa URL).
3. **Por candidato** (até o teto): abre a página de detalhe,
   extrai deterministicamente a URL oficial (o href do âncora
   公式 externo — portal/rede social não conta) e chama o olho
   pra julgar: é uma casa concreta? tem uso diurno? nome e
   município **copiados da página** (a validação confere que
   os dois aparecem no texto — nome/município que o olho
   inventar derruba o candidato).
4. **Verde** = pelo menos `minimo_confirmados` confirmados:
   grava a saída no formato da fila da fatia (`lugares[]` com
   `id`, `nome`, `municipio`, `prefeitura`, `url_oficial`,
   `fonte_lista{nome,url}`), marcada `semente: true`,
   `lida: false`, `gerado_por: construtor`.

## Olhos (os mesmos da frota, nenhuma chave nova)

O executor reusa o transporte de texto da avaliação
(`avaliacao/provedores.py`): Groq → Gemini → OpenRouter →
Cloudflare, com os segredos que o repo já tem (`GROQ_API_KEY`,
`GEMINI_API_KEY`, `OPENROUTER_API_KEY`,
`CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID`) e os
candidatos espelhados de `avaliacao/executor.py`. Um modelo
por vez: o primeiro que responde executa a obra; se cair, o
próximo assume e a troca fica no relatório. A busca de páginas
reusa a camada educada da sala de análise
(`analise/motor/busca.py`, ≥4 s/host, Jina quando bloqueia).

## Parada é desfecho, não falha

Receita inválida, fonte reprovada, olho indisponível, teto
estourado, semente fraca: a obra **para**, grava o relatório
com o motivo e **não publica entrega nenhuma**. O workflow
termina verde com o relatório commitado — quem lê o relatório
decide o próximo passo. Dúvida nunca vira chute.
