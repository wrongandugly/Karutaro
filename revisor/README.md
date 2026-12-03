# REVISOR — o segundo leitor independente da frota

Família criada por ordem do Fabricio em **2026-12-03** ("criar
um revisor para te ajudar"): o revisor é a institucionalização
do gesto que, no mesmo dia, pegou os dois quase-erros da
frota — os fechamentos errados do arrumador e os falsos amigos
do piloto de marcadores foram detectados por **releitura por
outro caminho**, na conferência de amostra de quem construiu.
O revisor transforma esse gesto em robô com agenda: **ninguém
é juiz da própria entrega**. Determinístico nas decisões;
texto primeiro + olho de papel. Biblioteca padrão apenas.

## As regras de ouro (as da casa)

1. **Nunca corrige, nunca apaga, nunca escreve fora da
   família** — provado em teste, no fonte e no comportamento.
   O revisor **acusa com prova**: divergência vira **dúvida
   registrada** (`revisor/duvidas.json`) com os dois lados —
   o que está no banco × o que a releitura achou, com as
   citações dos dois. **Quem decide é o Jarbas; quem corrige
   é a família de origem.** Dúvida aberta não é fechada pelo
   revisor em rodada nenhuma.
2. **Amostra por regra publicada, nunca a dedo** (abaixo).
3. **Orçamento declarado por rodada**: teto de itens
   (`REVISOR_TETO_ITENS`, padrão 24) e **TETO_OLHO = 0 nesta
   v1** — a conferência é determinística primeiro; o que o
   texto não decide vira **sem conferência** (declarado, com
   o motivo), nunca dúvida fabricada. A revisão não disputa
   a torneira das caças.

## A amostra (a regra, publicada)

A cada rodada, sobre a produção desde a rodada anterior:

- **ALTO RISCO — sempre dentro, sem sorteio**: as correções
  ativas do arrumador (`arrumador/correcoes.json` — mojibake
  e impacto não anuladas). As entradas `divergencia` dele já
  são dúvidas registradas — o revisor não duvida duas vezes
  do mesmo item. Se o alto risco passar do teto, o teto cede
  pra ele e o sorteio da rodada é zero (declarado).
- **SORTEIO — o restante**: fatos novos do dataset
  (`dados/dataset-v1.jsonl`) e respostas novas/alteradas de
  `facts.json`, ordenados por `sha256(data|chave)` (semente
  pública, reproduzível), até completar o teto.
- **Rotação (v1.1)**: item com conferência concluída
  (concorda ou dúvida) sai das amostras seguintes; item
  **sem conferência NÃO conta como revisado** — volta ao
  pool da rodada seguinte até ser conferido de fato
  (decisão do Jarbas de 2026-12-03: na estreia, 12 de 24
  itens saíram sem conferência e, pela regra da v1, nunca
  seriam revistos; o histórico das rodadas reconcilia o
  legado — quem só tem sem conferência no histórico sai
  do mapa de revisados). A ficha é a fonte da verdade —
  fato do dataset cujo (url, campo) já entrou como ficha
  é pulado.

## A conferência (por caminho independente)

Quem foi produzido pelo olho é conferido por texto; quem foi
por texto, pela citação contra a fonte ao vivo:

- **C1 · Portão verbatim** — a citação guardada aparece
  verbatim no texto relido? A comparação ignora todo o
  espaço de layout (o revisor lê por caminho diferente de
  quem produziu — texto estático × página renderizada — e a
  segmentação muda os espaços, não os caracteres). Não →
  dúvida `citacao_nao_confere`.
- **Guardas de cegueira** (lições da estreia): página
  **casca** (texto curto demais — portal que monta o
  conteúdo por script) e página em que o lugar **não é o
  assunto** (o nome não abre a página, não aparece no
  início nem se repete — portal com parâmetro posicional
  pode passar a detalhar outro lugar na mesma URL, com o
  nome do item só citado numa lista) saem como **sem
  conferência**, com o motivo — guarda só rebaixa dúvida,
  nunca promove.
- **C2 · Veredito × marcador** — o veredito gravado é o que
  a regra produz da evidência? Nas correções e fichas, a
  regra da família roda sobre a fonte relida (fechamento com
  as guardas de contexto: estrada não é o lugar, 定休日 é
  operação, condicional e exceção são hipótese, 24時間利用 é
  operação); no dataset, sobre a própria citação. Contradição
  → dúvida `veredito_contra_evidencia`, com a força
  registrada (literal × mole).
- **C3 · Correção aplicada** (mojibake) — o `facts.json`
  mostra a citação nova com `corrigido_por` do arrumador?
  Não → dúvida `correcao_nao_aplicada`.
- **C4 · NÃO DIZ × marcador literal** — item `nao_diz` cuja
  fonte relida traz marcador **literal** de proibição do
  campo (classe de grade ○/×) ou de fechamento do lugar →
  dúvida `nao_diz_com_marcador`. **Presença mole
  (palavra-chave) não duvida um nao_diz nesta v1**: menção
  não é prova — a lição do piloto de marcadores, escrita
  como assimetria deliberada.

Sem URL, fonte fora do ar ou campo sem marcador
determinístico: **sem conferência**, com o motivo — nunca
dúvida.

## Agenda e encadeamento

O revisor fecha o ciclo de manutenção: **faxina (09:00) →
arrumador (na sequência) → revisor (depois do arrumador)**,
por dois sinais:

1. **`workflow_run`** — dispara quando a corrida do workflow
   do Arrumador termina (o ciclo é a cada 2 dias, dias
   ímpares do mês).
2. **Agenda de segurança** — `cron: '0 6 */2 * *'` = **15:00
   JST dos dias ímpares**: se o sinal falhar, o revisor roda
   no mesmo dia sobre a produção como estiver (a rodada é
   idempotente pela rotação: item conferido não é
   re-sorteado; o sem-conferência volta até ser conferido
   — v1.1).

Além dos sinais, roda por push no código da família
(`revisor/**/*.py`) e por `workflow_dispatch`.

## Arquivos da família

- `revisor.py` — o robô (a rodada inteira).
- `teste_revisor.py` — os testes (regra de ouro no fonte e
  no comportamento · amostra pela regra · citação que não
  confere duvida · concordância não duvida · correção não
  aplicada duvida · nao_diz com/sem marcador · fonte fora =
  sem conferência · guardas de fechamento).
- `RELATORIO.md` — o relatório da última rodada (gerado):
  amostra item a item, concordância, dúvidas abertas uma a
  uma e o histórico de rodadas.
- `duvidas.json` — as dúvidas registradas, acumuladas
  (gerado; nada é removido — dúvida muda de estado por
  decisão do Jarbas, fora deste robô).
- `registro.json` — o histórico das rodadas e o mapa de
  itens já conferidos (concorda/dúvida; sem conferência
  não entra no mapa — v1.1) (gerado).

## Limites declarados

- **TETO_OLHO = 0**: o que só o olho decidiria fica sem
  conferência nesta v1, declarado item a item.
- A conferência C2 do dataset roda sobre a **citação** (a
  evidência escolhida por quem produziu), não sobre a página
  inteira — página inteira é o caminho das correções e das
  fichas.
- O revisor não fecha dúvidas nem consome a fila de
  ninguém: a saída dele é o relatório e o registro de
  dúvidas, que sobem pro Jarbas.
