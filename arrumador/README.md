# ARRUMADOR — o robô que executa os consertos da fila do faxineiro

Família criada por ordem do Fabricio em **2026-12-03** ("um para
vir já arrumando logo após o faxineiro"): o **FAXINEIRO**
detecta, quarentena e enfileira (`faxina/fila-releitura.json`);
o **ARRUMADOR** é o consumidor dessa fila — ele **executa** o
conserto. Determinístico nas decisões; a releitura usa texto
primeiro e o olho de papel (`papel/`) quando a fonte é PDF.
Biblioteca padrão apenas.

## As regras de ouro (as da casa)

1. **Nunca apaga nada** — provado em teste, no fonte e no
   comportamento. Correção é **fato novo com procedência**
   (`arrumador/correcoes.json`) ou **estado novo na fila**
   (`resolvido` + `resolvido_em`, o formato que a faxina já
   usa). O valor anterior fica gravado no próprio registro
   (`quote_anterior`/`citacao_anterior`) — nada some.
2. **Citação quebrada não se conserta digitando por cima** —
   ela se resolve **relendo a fonte**. A citação nova só vale
   se for encontrada, verbatim, no texto relido (o portão).
3. **Sem citação nova válida, o antigo não é substituído**: o
   item permanece na fila com o motivo atualizado
   (estaciona-e-segue).
4. **Orçamento declarado por corrida**: teto de itens
   (`ARRUMADOR_TETO_ITENS`, padrão 25 — o tamanho da fila de
   estreia) e **TETO_OLHO = 0 nesta v1**: as releituras são
   texto + papel; o que só o olho resolveria fica na fila com
   o motivo `requer_olho`, sem disputar a torneira das caças.

## O trabalho, por tipo de item

### mojibake (citação com caractere de substituição)
Agrupa os itens pela fonte (a mesma quebra aparece no
`facts.json` e na linha derivada do dataset). Relê a página
oficial com a escada de charset da casa (declarado → UTF-8 →
CP932 — as páginas Shift_JIS do MLIT, que geraram a sujeira,
agora leem limpo), extrai a evidência do critério `closed`
(horário de funcionamento × marcador de fechamento) e, com a
citação nova passando no portão:

- aplica a correção **na fonte da verdade** (`facts.json`): a
  resposta ganha a citação nova, com a anterior preservada no
  registro e `corrigido_por: arrumador`;
- publica o fato corrigido em `arrumador/correcoes.json`;
- fecha os itens da fila (facts + dataset) como `resolvido`.
  A linha do dataset é **gerada** pelo empacotador a partir do
  facts.json: ela se regenera na próxima corrida dele — a
  correção está na fonte, não no arquivo gerado.

Sem evidência válida na releitura (fonte fora do ar, página
mudou, sem horário nem marcador): o item fica, com o motivo.

### impacto (virada de veredito gravada pelo vigia)
Relê a fonte e confere, campo a campo, o veredito atual contra
marcadores determinísticos (presença do termo do campo;
marcadores literais de proibição e fechamento):

- **consistente** → fecha como `conferido_sem_mudanca`, com
  data. Virada pra `nao_diz` confere quando a releitura também
  não encontra evidência do campo (é a lógica do NÃO DIZ da
  casa: a fonte foi lida e não diz).
- **contradição por marcador literal** (proibição, fechamento —
  a classe de grade ○/×) → fato novo em `correcoes.json` e o
  item fecha `corrigido`. O consumo do fato novo pela família
  de origem é o passo seguinte, registrado na própria correção.
- **contradição por evidência mole** (palavra-chave sem
  marcador) → registra `divergencia` em `correcoes.json` e o
  item **permanece** na fila: robô de conserto não vira juiz
  de virada — a decisão é do leitor da família/Jarbas.
- campos sem marcador determinístico nesta v1 (`best_time`,
  `access` e desconhecidos) → o item permanece, com a nota
  `requer o leitor da família`.

## Agenda e encadeamento

O arrumador vem **logo depois do faxineiro**, por dois sinais:

1. **`workflow_run`** — dispara quando a corrida do workflow
   da Faxina termina (a ronda da faxina é a cada 2 dias, 09:00
   JST dos dias ímpares, e publica a fila atualizada).
2. **Agenda de segurança** — `cron: '0 3 */2 * *'` = **12:00
   JST dos dias ímpares**: se o sinal do `workflow_run` falhar,
   o arrumador roda no mesmo dia, 3h depois da faxina, sobre a
   fila como estiver (a corrida é idempotente: item resolvido
   não é retrabalhado).

Efeito prático: a cada 2 dias, a fila que a faxina publica de
manhã é trabalhada na sequência; nada fica órfão se um dos
sinais falhar. Além dos sinais, roda por push no código da
família (`arrumador/**/*.py`) e por `workflow_dispatch`.

## Arquivos da família

- `arrumador.py` — o robô (a corrida inteira).
- `teste_arrumador.py` — os testes (citação inválida não
  substitui · nunca apaga · conferido fecha com data · item
  sem resolução permanece · divergência mole não corrige ·
  marcador literal corrige · orçamento · charset).
- `RELATORIO.md` — o relatório da última corrida (gerado).
- `correcoes.json` — os fatos novos e as divergências, com
  procedência, acumulados (gerado; nada é removido).
- `registro.json` — o histórico das corridas (gerado).

## O que a corrida grava fora da família (declarado)

- `faxina/fila-releitura.json` — **só estados e notas** dos
  itens trabalhados (o arquivo continua sendo da faxina).
- `facts.json` — **só a resposta do critério quebrado**, com
  o valor anterior preservado no registro (é a fonte da
  verdade dos fatos mojibake; a correção mora nela).

## Limites declarados

- **TETO_OLHO = 0**: campo que só o olho settle fica na fila.
- A evidência de fechamento tem **guardas de contexto**
  (lições da estreia, 2026-12-03, cada uma com teste de
  regressão): fechamento de **estrada** na mesma página não é
  fechamento do lugar; **定休日** (dia regular) é operação;
  aviso **condicional** ("pode fechar em alguns casos") é
  hipótese, não fato; horário aceita `9:00～18:00` e
  `9時～17時`. As duas primeiras correções de status da
  estreia nasceram sem essas guardas, foram detectadas na QA
  do construtor, **anuladas no registro** (preservadas, com
  `anulado` e o motivo) e os itens, reabertos e reprocessados.
- A correção de impacto por marcador literal entra em
  `correcoes.json`; **quem a consome no banco da família de
  origem** é o passo seguinte (a genealogia aposenta o antigo
  quando o novo entra — nunca edição silenciosa).
- O nome de lugar que é ele mesmo mojibake (o caso Takayama)
  só é corrigido quando a própria fonte nomeia o lugar de
  forma verificável; sem isso, a citação se corrige e o nome
  fica declarado como não recuperado no relatório.
