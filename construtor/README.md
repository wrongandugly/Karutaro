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
- `transformacoes/<id>.py` — os programas que o olho escreveu
  pras receitas da classe `transformacao` e que passaram no
  gabarito. São a obra durável: reexecutar a mesma
  transformação depois roda o programa guardado, **sem olho**
  (`python3 -m construtor.executor --reexecutar <id>`).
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
| `classe` | a classe de obra: `fila-semente` ou `transformacao` |
| `estado` | `pendente` = aguardando o construtor |
| `titulo`, `objetivo` | o que a obra é e pra quê |
| `fontes` | (fila-semente) entradas nomeadas: `nome` (quem publica a lista), `prefeitura`, `entradas` (URLs das páginas de lista), `padrao_detalhe` (regex do URL de detalhe de cada casa) |
| `saida` | (fila-semente) caminho da entrega dentro do repo |
| `limites` | tetos DUROS por corrida — fila-semente: `max_chamadas_olho`, `max_paginas`, `max_candidatos`, `tempo_max_seg`; transformacao: `max_chamadas_olho`, `max_tentativas`, `tempo_max_seg` — estourar qualquer um para a obra sem publicar |
| `minimo_confirmados` | (fila-semente) mínimo de candidatos confirmados pra semente valer publicação |
| `minimo_por_fonte` | (fila-semente, opcional) mínimo de confirmados de CADA fonte aprovada — metade da receita não se declara pronta |
| `entradas` | (transformacao) arquivos/globs do repo que o programa pode LER |
| `transformacao` | (transformacao) objeto com `descricao` (o que o programa faz) e `regras` (lista de regras exatas — é daqui que sai a fidelidade da transformação) |
| `saidas` | (transformacao) os ÚNICOS arquivos/globs que o programa pode gravar — tocar fora deles reprova a obra |
| `suites` | (transformacao) comandos de teste que rodam na cópia depois do programa (todos precisam passar) |
| `gabarito` | (transformacao) a verificação objetiva: `identicos` (globs que precisam sair byte a byte iguais ao estado anterior) e/ou `contagens` (por glob de JSONs: quantos itens têm o campo, soma dos tamanhos, distribuição por rótulo) |
| `pronto_quando` | o que constitui "pronto" (a parte mecânica — portões, tetos, gabarito — o executor confere) |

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

## A classe `transformacao` (a segunda classe, 2026-12-07)

Transformação determinística de arquivos do repo: a receita
diz **o quê** (descrição + regras exatas), e quem escreve o
programa é o olho. O mecanismo:

1. **O olho escreve o programa**: recebe a spec, uma amostra
   estrutural determinística das entradas (chaves e um item
   de exemplo de cada arquivo — é assim que ele conhece os
   campos sem ninguém colar arquivo na mão) e as regras da
   receita, e devolve UM programa Python completo, só
   biblioteca padrão.
2. **O executor testa numa cópia**: roda o programa numa
   cópia descartável do repo e confere, nesta ordem — o
   programa saiu limpo; **não tocou em nada fora das
   `saidas` declaradas** (a cerca é mecânica: compara a
   árvore inteira, arquivo a arquivo, antes e depois); as
   `suites` da receita passam; o **gabarito** confere
   (arquivos `identicos` byte a byte + contagens objetivas).
3. **Conserto dentro do teto**: reprovou, o erro volta pro
   olho com o programa anterior e ele reescreve — até
   `max_tentativas`. Cada tentativa e cada erro ficam no
   relatório. Esgotou = **parado, sem publicar nada**.
4. **Verde publica**: o programa vai pra
   `transformacoes/<id>.py` e as saídas alteradas pra raiz.
   Reproduzir o estado já publicado é verde legítimo: saída
   nenhuma regravada, e o relatório diz isso.

**Reexecução sem olho**: o programa guardado é a
transformação. `python3 -m construtor.executor --reexecutar
<id>` roda o programa pelo MESMO caminho de verificação
(cópia, suítes, gabarito) e publica as saídas no verde — sem
chamar olho nenhum. É o caminho pra refazer a transformação
quando as entradas mudarem (ex.: chegaram evidências novas
de foto): a receita não muda, o programa não muda, só o dado.

O que uma receita de transformação pede do Jarbas: a
**descrição exata** (os campos, a normalização, a
serialização — a fidelidade mora nas `regras`), as `saidas`
certas (a cerca) e um **gabarito que um computador confere**
(contagens e/ou arquivos idênticos). Sem gabarito objetivo, a
receita nem valida.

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

## Piloto (2026-12-07) — provado no Actions, com um bug no meio

A receita `fila-semente-toyama-ishikawa` rodou **duas vezes**
pelo workflow, ponta a ponta (push → suíte-portão → executor
→ salva):

1. **1ª corrida** (run 47739587175, 12:02–12:06 JST):
   PRONTO **só com Ishikawa** (15 casas). Um bug MEU no
   casamento de robots (a regra `/*?q=` casava com qualquer
   caminho, porque o trecho antes do `*` é vazio) reprovou
   Toyama no portão — sem ser verdade: a liberação humana da
   receita estava certa. A conferência do Jarbas pegou: o
   relatório mostrava a reprovação e a metade faltando.
2. **Conserto**: casamento de robots por segmentos (a
   semântica real: `*` casa qualquer sequência, os segmentos
   precisam aparecer em ordem), regressões na suíte (38 → 44
   checagens) e um campo novo na spec, `minimo_por_fonte` —
   fonte aprovada que rende pouco demais derruba a obra, pra
   nenhuma metade se declarar pronta.
3. **2ª corrida** (run 47740296817, 12:08–12:12 JST):
   PRONTO completo — as duas fontes aprovadas no portão e
   `banhos/fila-toyama-ishikawa.json` com **11 casas**
   (4 Toyama + 7 Ishikawa), cada uma com nome/município
   conferidos na página de detalhe e URL oficial do âncora
   公式. O olho foi o Cloudflare (Llama-4-Scout) nas 21
   chamadas boas: Groq, Gemini e OpenRouter estavam em 429
   (cota de domingo gasta pelas caças) e a rotação absorveu,
   com cada falha registrada no relatório. 9 detalhes de
   Ishikawa ficaram **não julgados** pelo teto de candidatos
   (24) — declarados um a um no relatório; a semente é
   parcial por desenho, e a fila da fatia pode pedir uma
   receita de continuação.

## Prova da classe `transformacao` (2026-12-07) — provada no Actions, com um conserto no meio

A receita `transformacao-pictogramas` pedia o impossível de
disfarçar: reproduzir a camada de pictogramas já publicada
nas fichas (94 estações, 164 pictogramas) com o gabarito mais
duro que há — as 27 ondas **byte a byte idênticas**.

1. **1ª corrida** (13:28 JST): PARADO nas 4 tentativas — os
   olhos responderam **sem o bloco de código cercado**, e a
   extração do programa só aceitava bloco cercado. Um segundo
   defeito apareceu no mesmo relatório: o vermelho perdia as
   tentativas (o `info` da obra não chegava ao relatório).
2. **Conserto**: a extração aceita também o programa cru, se
   compilar (`ast.parse`); o erro de "sem programa" registra o
   começo da resposta do olho; e o `Parado` da classe carrega
   o `info` — relatório de vermelho agora mostra tentativas e
   olho. Regressões na suíte (61 → 66 checagens).
3. **2ª corrida** (13:32 JST): **PRONTO na 1ª tentativa.** O
   gpt-oss-120b estava em 429 (cota de domingo) e a rotação
   passou pro **qwen3.8-27b (Groq)**, que escreveu o programa
   numa chamada só: 120 linhas, só biblioteca padrão,
   autocontido como a receita mandava. Suíte da ativação
   verde, gabarito atingido, e **nenhuma saída regravada** —
   o programa reproduziu o estado publicado byte a byte. O
   programa mora em `transformacoes/transformacao-pictogramas.py`:
   quando chegarem evidências novas, `--reexecutar
   transformacao-pictogramas` refaz a camada sem olho.

O que a classe **ainda não sabe fazer**: a transformação é
sempre um programa Python sobre arquivos do repo — nada de
rede, nada de olho no meio da execução (o olho só escreve o
programa, antes); o gabarito precisa ser objetivo (contagem
ou arquivo idêntico) — transformação sem gabarito
computável, a receita nem valida; e o programa roda com as
permissões do workflow, então a cerca das `saidas` + suítes
+ gabarito são os portões — receita de transformação pede a
mesma confiança de uma receita comum, porque o programa
publicado fica no repo pra conferência.

O que o piloto **ainda não sabe fazer**: conhecia só a classe
`fila-semente` (a `transformacao` chegou depois — ver acima);
não interpreta termos de uso em texto corrido
(o portão é mecânico — robots + acessibilidade — e a
liberação de fonte nova continua decisão humana na receita);
não lê as casas (isso é do leitor da fatia); o julgamento do
olho varia entre corridas em casos de fronteira (uma página
de área com 総湯 foi excluída numa corrida e confirmada na
outra — a semente é marcada não lida justamente porque a
leitura de verdade, com a doutrina completa, vem depois).
