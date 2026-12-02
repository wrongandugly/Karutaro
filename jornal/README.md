# jornal/ — o robô do jornal "O SEU DIA" (sala SO FAR)

Robô sem IA e sem chave própria que monta, sozinho, a edição do
dia de nascimento pedido na sala SO FAR: fatos e nascimentos do
feed "On this day" da Wikimedia (pt + en), a música nº 1 da
Billboard Hot 100 e o filme nº 1 de bilheteria dos EUA na data
(listas anuais da Wikipedia EN). Cada camada falha sozinha;
nenhum fato é inventado — camada não confirmada se declara vazia.

## Arquivos

| Arquivo | O que é |
|---|---|
| `monta_edicao.py` | Monta UMA edição: `python3 jornal/monta_edicao.py AAAA-MM-DD` grava `jornal/edicoes/AAAA-MM-DD.html`. Sem argumento, usa o pedido mais novo de `jornal/pedidos/*.txt`. |
| `varredura.py` | A ponte página↔robô (ver o contrato abaixo). Roda pelo workflow `.github/workflows/jornal-varredura.yml`. |
| `teste_jornal.py` | Primeira suíte automatizada da família. Sintética (sem rede, sem tocar linhas vivas): `python3 jornal/teste_jornal.py`. |
| `catalogo.json` | Gerado pela varredura a partir dos arquivos em `edicoes/` (o disco é a fonte da verdade). Formato: `{"prontas": [datas...], "gerado_em": ISO JST, "nota": ...}`. |
| `estado-varredura.json` | Estado persistido da varredura: contador de tentativas + quarentena (B19, abaixo). Commitado pelo workflow junto com edições/catálogo. |
| `edicoes/` | Uma página HTML por data montada. Arquivo existente = edição pronta, para sempre (a varredura pula datas com arquivo). |
| `pedidos/` | Fila antiga de arquivos: um `.txt` por pedido, o nome do arquivo é a data. Entra no mesmo ciclo da fila do banco. |

## Piso de conteúdo (B9)

Antes desta correção, se Wikimedia pt+en e as fontes de
música/filme falhassem juntas, o robô gravava uma edição com
todas as seções "vazio", a varredura marcava `pronto=true` e —
como data com arquivo nunca é remontada — a edição oca era
eterna.

**Variante escolhida (a menor que fecha o buraco): não gravar.**
`monta_edicao.main()` só escreve o arquivo se o **piso** passar:
o feed pt **ou** o en respondeu com conteúdo real (alguma seção
com item com texto/páginas — `piso_conteudo_ok`). Música/filme
sozinhos não passam no piso. Abaixo do piso: nenhum arquivo é
gravado, o montador sai com código **1**, a varredura conta a
tentativa (B19) e a data fica pendente/retentável na próxima
varredura. Com um feed vivo, a edição monta exatamente como
antes (camadas de música/filme podem vir vazias, declaradas).

## Fila: tentativas, quarentena e códigos de saída (B19)

### Mudança de comportamento da fila (ler antes de mexer)

- Cada montagem que **falha** soma 1 no contador daquela data
  em `estado-varredura.json` (`tentativas`). Montagem que
  **acerta** zera o contador da data.
- Ao atingir **5 falhas seguidas** (`MAX_TENTATIVAS`), a data
  entra em **quarentena** no mesmo arquivo: ela **continua
  `pronto=false` no banco** (ninguém finge que foi entregue),
  mas a varredura **não tenta mais montá-la** — sem isso, um
  pedido envenenado queimava até 600 s de montagem a cada
  varredura, para sempre.
- **Liberar da quarentena é manual e deliberado:** tirar a data
  de `quarentena` em `jornal/estado-varredura.json` e commitar.
  Na varredura seguinte ela volta a ser tentada do zero.
- O estado vive num arquivo do repo porque é onde a varredura
  já guarda o seu estado durável (edições + catálogo, commitados
  pelo passo de salvar do workflow — que agora roda com
  `if: always()` e inclui o arquivo de estado).

### Códigos de saída da varredura

| Código | Significado |
|---|---|
| 0 | Varredura ok. Montagens individuais que falharam ficam pendentes (ou em quarentena) e **não** derrubam o código. |
| 2 | A fila do banco **não pôde ser lida** — segredo `SUPABASE_AGAINDEX_SECRET` ausente ou erro na leitura (HTTP/rede). A fila de arquivos e o catálogo ainda rodam antes de sair. |
| 3 | A fila foi lida, mas algum PATCH de `pronto=true` falhou. Parcial: as edições existem no disco/catálogo e a marcação é retentada na próxima varredura. |

Falhas parciais são logadas com o prefixo `PARCIAL:` — nada de
"workflow verde com nada funcionando".

## Orçamento de tempo e paginação (B21)

O job do workflow tem `timeout-minutes: 20` = **1.200 s**.
`MAX_DATAS` é **derivado** dessa conta, não um número solto
(constantes no topo de `varredura.py`):

```
MAX_DATAS = (ORCAMENTO_JOB_SEG − RESERVA_SEG) // TEMPO_POR_DATA_SEG
          = (1200 − 300) // 600
          = 1
```

- `TEMPO_POR_DATA_SEG = 600`: teto do subprocesso de montagem
  de uma data (o mesmo valor usado em `monta_uma`).
- `RESERVA_SEG = 300`: checkout, setup do Python, leitura da
  fila, catálogo e o passo de salvar no fim.
- Pior caso: 1 × 600 s + 300 s = 900 s ≤ 1.200 s, com folga.
  (Antes: `MAX_DATAS=20` × 600 s = 200 min contra um job de
  20 min.) Se o teto por data mudar, `MAX_DATAS` muda pela
  mesma conta — não aumentar `MAX_DATAS` sem refazê-la. Além
  da conta, a varredura tem uma guarda em tempo real: não
  começa uma montagem que não caiba no que resta do orçamento.
- O passo de salvar do workflow roda com **`if: always()`**:
  se a varredura morrer no meio, as edições já montadas e o
  estado são commitados mesmo assim (o `salva.py` só comita o
  que existe no disco) — sem isso, edição pronta se perdia e
  era remontada na varredura seguinte, gastando duas vezes.
- A leitura da fila **pagina**: `limit=1000&offset=N` até vir
  página curta. O PostgREST corta a resposta em 1.000 linhas
  por padrão; sem paginar, pedidos além da linha 1.000 seriam
  invisíveis para sempre.

## Contrato página ↔ robô (B35)

Este contrato **não existia escrito em nenhum lugar do repo**
até este README. Ele foi montado a partir do código que existe
(`varredura.py`, `monta_edicao.py`, este workflow). O que não
dá para provar a partir deste repo está marcado
**NÃO VERIFICADO NESTE REPO**.

### Quem é quem

- **Página SO FAR** (fora deste repo): o visitante digita a
  data de nascimento; a página grava o pedido no banco e faz
  poll (~25 s, segundo o registro da ponte) consultando o
  status e o `catalogo.json` publicado, trocando o cartão
  "sendo montada" pela edição quando ela aparece.
- **Robô** (este repo): a varredura lê os pedidos pendentes,
  monta as edições que faltam, marca `pronto=true` e regenera
  o `catalogo.json`. O robô fala **REST direto na tabela** —
  ele **não** chama a RPC `jornal_status`.

### Banco: projeto e tabela (o que o robô usa — provado no código)

- Projeto Supabase: o da URL em `varredura.py`
  (`SB_URL = "https://epfntdlcewejocymrmxh.supabase.co"` —
  projeto Againdex). Autenticação do robô: header
  `apikey` + `Authorization: Bearer` com o segredo da variável
  de ambiente `SUPABASE_AGAINDEX_SECRET` (nome apenas; o valor
  vive nos secrets do GitHub, nunca no repo).
- Tabela: **`jornal_pedidos`**, via PostgREST em
  `/rest/v1/jornal_pedidos`.
- Colunas que o robô **lê** (no `select` e nos filtros):
  - `data_nasc` — a data pedida, `AAAA-MM-DD`. É a única coluna
    selecionada (`select=data_nasc`).
  - `pronto` — filtro da leitura: só `pronto=eq.false`.
  - `criado_em` — só para ordenar a fila (`order=criado_em.asc`,
    mais antigas primeiro).
- Coluna que o robô **escreve**:
  - `pronto` ← `true`, via
    `PATCH /rest/v1/jornal_pedidos?data_nasc=eq.<data>` com
    `{"pronto": true}` — ou seja, o PATCH marca **todas as
    linhas daquela data** (pedidos duplicados da mesma data são
    marcados juntos; desde o B35 o robô pede
    `Prefer: return=representation` e conta as **linhas**
    devolvidas no log `banco: N pedido(s) marcados`).
  - O robô só marca `pronto=true` de data cuja edição **existe
    no disco** (`jornal/edicoes/<data>.html`). Nunca marca sem
    arquivo.
- Colunas fora desta lista: o robô não lê nem escreve nenhuma
  outra. **Renomear ou mudar o tipo de `data_nasc`, `pronto` ou
  `criado_em` quebra o robô** — e, até este README existir,
  nada no repo avisaria.

### A RPC `jornal_status` (lado da página)

- A página SO FAR consulta o status de um pedido pela RPC
  **`jornal_status`** do Supabase (é assim que ela sabe se a
  edição ficou pronta sem ler a tabela crua).
- **NÃO VERIFICADO NESTE REPO:** a assinatura da RPC
  (parâmetros, tipo de retorno), as colunas que ela lê por
  dentro e quem a criou/mantém **não aparecem em nenhum
  arquivo deste repo** — a definição vive no banco (Supabase
  Againdex) e o código da página vive fora deste repo. Este
  README registra o nome e o papel; a assinatura exata precisa
  ser conferida no banco/página antes de qualquer mudança.
- Consequência prática do desenho atual: mudar a RPC afeta a
  **página**, não o robô (ele não a chama); mudar uma **coluna
  da tabela** afeta os dois. Quem mexer em qualquer um dos três
  (tabela, RPC, página) deve conferir os outros dois contra
  este contrato.

### Catálogo (robô → página)

- `jornal/catalogo.json`, regenerado a cada varredura a partir
  dos arquivos em `jornal/edicoes/`: `prontas` (lista ordenada
  de datas com edição no disco), `gerado_em` (ISO em JST) e
  `nota`. A página consulta o catálogo para saber se a edição
  já está pronta. O disco é a fonte da verdade — o banco não.

### Fila de arquivos (legado, ainda honrada)

- `jornal/pedidos/*.txt`: o nome do arquivo é a data
  (`AAAA-MM-DD.txt`). Datas válidas e sem edição entram no
  mesmo ciclo (montagem, tentativas/quarentena, catálogo);
  não existe linha no banco para marcá-las.

## Testes

`python3 jornal/teste_jornal.py` — 12 testes sintéticos
(unittest, só biblioteca padrão), um por defeito corrigido:

- **B9:** todas as fontes mortas → nenhum arquivo, saída ≠ 0;
  feeds vazios sem erro → idem; um feed vivo → edição monta.
- **B19:** 5 falhas → quarentena persistida e 6ª varredura pula;
  sucesso zera o contador; fila ilegível → saída 2; segredo
  ausente → saída 2; PATCH falhando → saída 3.
- **B21:** a conta `MAX_DATAS × 600 + 300 ≤ 1200` fecha e
  `MAX_DATAS` é o resultado dela; paginação atravessa uma fila
  sintética de 2 páginas.
- **B35:** duas linhas da mesma data → log conta 2 marcados.
