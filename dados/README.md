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
6. **validade.py** — o robô de validade: varre o dataset e mede o
   frescor da evidência de cada fato contra a janela da categoria
   (tabela abaixo), publicando `validade.json` — contagens
   fresco/vencendo/vencido por categoria, % do banco dentro da
   validade, o fato mais antigo e a **fila de revisita** (os
   vencidos, ordenados: página alterada primeiro, depois o mais
   vencido). Fato sem `data_verificacao` utilizável é classe de
   problema própria, listada — nunca tratado como fresco. Para
   fatos da fila cuja URL está no cache de portais da frota
   (`cache-portais.json`), busca a página viva com o buscador da
   frota e compara a assinatura (sha256 do payload extraído)
   com a guardada: diferente = `pagina_alterada: true`. Sem
   cache/falha/teto de buscas = `null` com motivo — nunca chute.
   Cobertura honesta: hoje o cache guarda tabelas de páginas-
   índice de portais (1 entrada), não as páginas das estações —
   a detecção nasce pronta, mas devolve `sem_cache` para
   praticamente toda a fila até o cache cobrir as páginas-fonte.

   | categoria | janela | por quê |
   |---|---|---|
   | preco_datado | 30 dias | preço apodrece rápido; a coleta oficial é semanal/mensal |
   | politica_local | 180 dias | regra de lugar muda com temporada/gestão |
   | nao_diz | 180 dias | a fonte pode passar a dizer (o vigia já viu NÃO DIZ virar PODE) |
   | fato_estacao | 365 dias | fato estrutural muda devagar; ciclo anual das ondas |
   | fora da tabela | 30 dias + sinalizada | nunca um prazo folgado inventado |

   **Vencido = precisa revisitar, NUNCA "errado"**: fato vencido
   continua no dataset, sinalizado — a validade mede o frescor
   da evidência, não a verdade do fato. A fila de revisita é uma
   SAÍDA: ligar a fila às prioridades da caça é o passo de
   ativação, depois do prazo das estações (2026-12-04).
7. **genealogia.py + impacto.py** — o robô de genealogia dos
   dados (data lineage + análise de impacto): constrói o
   **índice reverso de procedência** em `genealogia.json` —
   dada uma página-fonte (URL), ele responde quais fatos do
   dataset foram extraídos dela, quais fichas usam esses
   fatos, quais conjuntos (dataset/benchmark/amostra) incluem
   essas informações e quais métricas do painel são
   específicas daquela origem. O `impacto.py` consome o
   índice: dado um sinal de mudança (página detectada
   alterada pelo robô de validade, flip de veredito gravado
   pelo vigia em `changes.json`, ou URL por argumento
   `--url`), publica `relatorio-impacto.json` com o impacto
   completo daquela página — fatos, fichas, datasets,
   relatórios/métricas a reconstruir e avaliações (perguntas
   do benchmark/amostra) possivelmente afetadas. Sem sinal
   na corrida, o relatório sai vazio com a declaração —
   impacto não se fabrica.

   **A regra de ouro: ligação só com campo gravado.** Fato↔
   página pelo campo `url` da linha; pergunta↔fato pelo par
   `(resposta_referencia, url)` que o gerador grava; fato↔
   ficha por (url + nome) da ficha de origem, ou pela
   reconstrução exata da linha que o empacotador monta
   (hotéis da análise); fato↔arquivo-fonte das estatísticas
   oficiais (e-Stat/MAFF/ANRE, que nascem SEM url por
   desenho — a procedência é a fonte nomeada + a data) pela
   reconstrução exata da linha. Nada é ligado por nome
   parecido ou chute: o que não casa por campo gravado entra
   em `sem_ligacao`, contado e listado com o motivo.

   **O que o índice NÃO cobre (declarado):** famílias sem
   procedência legível por campo ficam fora da cadeia —
   hoje, as métricas do painel são agregadas por arquivo do
   braço (não por página-fonte), então `metricas_painel`
   por URL só lista métrica cuja `fonte_arquivo` é o
   arquivo-origem dos fatos daquela URL (na primeira
   indexação: nenhuma — as agregadas aparecem no relatório
   de impacto, como métricas a reconstruir). Fichas lidas
   cujos fatos não entraram no dataset (ex.: tudo excluído
   por falta de citação) são contadas em
   `fichas_lidas_sem_fato_no_dataset`. Perguntas ligadas a
   fatos sem url (estatística oficial) têm a cadeia completa
   pelo `resposta_referencia`, mas não aparecem sob URL
   nenhuma — contadas em `ligadas_a_fato_sem_url`.

   Consulta manual de impacto:
   `python3 -m dados.impacto --url <URL-da-página-fonte>`
   (depois de `python3 -m dados.genealogia`). O painel ganha
   3 métricas da genealogia (cobertura da cadeia %, URLs
   indexadas, fatos sem ligação) — sem `genealogia.json`,
   viram NÃO DIZ declarado, no mesmo padrão da validade.
8. **memoria.py** — o robô de memória histórica: a camada de
   **consulta temporal** sobre o banco, usando a genealogia
   como mapa de onde cada fato mora. Três derivados, nenhum
   fato editado:

   - **Retratos datados** — a cada corrida, o estado do
     dataset é congelado em
     `memoria/retratos/retrato-<data>-<hash8>.json` (um
     registro compacto por fato distinto: id = hash do texto,
     fato, categoria, url, data_verificacao, fonte), com o
     manifesto em `memoria/indice-retratos.json`.
     **Dedupe por hash**: conteúdo idêntico ao retrato
     anterior NÃO gera cópia nova — a corrida registra
     `sem_mudanca` no manifesto. O repo não infla.
   - **Eventos de mudança** — `memoria/eventos.json` é
     derivado das fontes gravadas: flips de veredito do
     vigia (`changes.json`, com antes→depois por critério) e
     páginas detectadas alteradas pelo robô de validade
     (fila com `pagina_alterada == true`). O **log de
     REVISAO não existe em arquivo no repo hoje** — a fonte
     entra declarada como ausente em `eventos.json`, nunca
     inventada.
   - **O consultor** — cinco perguntas, sempre com o
     retrato/fonte e a data citados na resposta:
     `preco_em(item, data)` (o registro mais recente ≤ data:
     série semanal em ¥ de `indice-vida.json` + IPC mensal
     do e-Stat de `indice-estat.json` + fatos preco_datado
     dos retratos, devolvidos como texto citado, sem
     extrair número por regex) · `quando_mudou(lugar,
     criterio)` (eventos gravados + substituições de fato
     detectadas entre retratos) · `desaparecidos(d1, d2)`
     (diff de presença de lugares entre retratos — sumir do
     retrato NÃO prova fechamento, prova que o banco deixou
     de ter fato do lugar) · `evolucao(item, janela)` (a
     série com primeiro/último e variação) ·
     `situacao_em(lugar, data)` (os fatos do lugar no
     retrato vigente na data, cada um com sua
     data_verificacao).

   **A regra temporal: passado sem registro é "sem
   registro"** — resposta de primeira classe, nunca
   reconstruído por palpite nem interpolado em silêncio;
   quando o valor vem de data vizinha, a resposta diz a
   data real do registro.

   **Desde quando (a profundidade real, sem maquiagem):**
   os retratos começam nesta construção (primeiro retrato:
   2026-12-02, 2.771 fatos distintos — o dataset tem 2.901
   linhas; a diferença são textos de fato duplicados, que a
   memória conta uma vez, pela identidade do texto). Os
   eventos do vigia alcançam 2026-11-28 (12 eventos). Os
   preços têm profundidade própria, maior: a série semanal
   em ¥ começa com a coleta (semana de 2026-11-16, 1 coleta
   gravada até aqui) e o IPC mensal do e-Stat está gravado
   em `indice-estat.json` com **120 meses (2016-11 →
   2026-10)** — "qual era o índice do arroz em 2020" já tem
   resposta real; "quanto custava o arroz em ¥ há 6 meses"
   ainda não (a série em ¥ é jovem — sem registro, dito).

   Consulta manual:
   `python3 -m dados.memoria consultar preco_em arroz_5kg 2026-11-20`
   (e `situacao_em`, `quando_mudou`, `desaparecidos`,
   `evolucao`). O painel ganha 3 métricas da memória
   (retratos, profundidade, eventos) — sem os arquivos,
   viram NÃO DIZ declarado, no mesmo padrão.
9. **grafo.py** — o **AGAINDEX Knowledge Graph**: a camada
   de entidades ligadas sobre a genealogia + a memória +
   o dataset. Em vez de registros separados, o grafo
   conecta **lugares, fontes, fatos, fichas, conjuntos
   (datasets), perguntas, métricas e eventos** — assim,
   uma alteração numa entidade é rastreável por toda a
   rede (pesquisa, comparação e consulta por IA).
   Exporta `grafo.json` (`{nos, arestas, resumo,
   centros}`) e `GRAFO.md` — o resumo legível com os
   tamanhos, os maiores centros (fontes e lugares mais
   conectados) e os limites declarados: a primeira
   janela humana do grafo.

   **Camada derivada, nunca um segundo banco:** a
   verdade continua nas fichas e no dataset; o grafo é
   o mapa, regenerado a cada corrida — ele não edita
   fato, ficha nem os índices de origem.

   **Identidade só por chave gravada** (as mesmas que a
   genealogia usa): fato = o par `(fato, url)` da linha;
   fonte = a URL exata; ficha/lugar = o id que a
   genealogia resolveu (um lugar por ficha que
   reivindica fato); pergunta = o texto (a amostra é
   subconjunto do benchmark — a pergunta é um nó só);
   evento = os campos gravados do evento da memória.

   **Aresta só com registro** — a regra de ouro da
   genealogia, herdada sem afrouxar: fonte→fato pelo
   campo `url`; fato→ficha pela reivindicação da
   genealogia; fato→dataset/pergunta pelo par
   `(resposta_referencia, url)`; fato→métrica quando a
   genealogia ligou a métrica à página e o
   `fonte_arquivo` dela é arquivo-origem do fato;
   fato→evento por (url + nome gravado no prefixo do
   fato); lugar→fato pela reivindicação da ficha. Nada
   de aresta por semelhança de nome, proximidade ou
   inferência.

   **Não resolvido conta, nunca se funde:** dois
   registros com o mesmo nome gravado em fichas de
   famílias diferentes viram nós de lugar DISTINTOS,
   contados em `nao_resolvidos` com o motivo — fundir
   seria palpite de identidade. Fato sem ligação
   (motivos da genealogia), pergunta sem fato, evento
   sem fato e ficha sem fato no dataset seguem a mesma
   disciplina: fora da aresta, dentro da conta.

   **O que ficou FORA da v1 (declarado, não fingido):**
   a identidade geográfica completa (o mesmo lugar em
   famílias diferentes continua como nós distintos até
   o cadastro único do robô geográfico), distâncias e
   arestas entre lugares. Métrica só vira nó quando a
   genealogia a liga a um fato por campo gravado — as
   métricas agregadas do braço aparecem no relatório
   de impacto como "a reconstruir", não como aresta.

   Consultas: `python3 -m dados.grafo vizinhos <id do
   nó | URL da fonte | nome do lugar>` (tudo que se
   conecta à entidade, por tipo de relação) e
   `python3 -m dados.grafo impacto <URL-fonte>` (a
   travessia a partir da fonte + o relatório de
   impacto, delegado a `dados.impacto` — a lógica dos
   sinais não é duplicada). O painel ganha 3 métricas
   do grafo (nós, arestas, % de fatos do dataset no
   grafo) — sem `grafo.json`, viram NÃO DIZ declarado,
   no mesmo padrão.

   **Primeira exportação (2026-12-02, banco vivo):**
   5.821 nós (3.084 fatos · 855 fichas · 855 lugares ·
   763 fontes · 247 perguntas · 14 eventos · 3
   datasets) e 11.823 arestas; 3.084/3.084 fatos do
   dataset no grafo (100,0%); 48 registros não
   resolvidos — todos lugares de mesmo nome gravado
   em fichas distintas, não fundidos; 14/14 eventos
   da memória ligados a fatos; 0 métricas ligadas a
   fatos (nenhuma métrica do painel tem como
   `fonte_arquivo` um arquivo-origem de ficha — o zero
   é o número honesto da regra, não uma falha).

10. **registro.py + torre.py** — a **AGAINDEX Control
    Tower**: o supervisor de fluxo **observador** da
    frota inteira. Ele **não controla, não dispara,
    não altera robô nenhum** — observa a operação e
    publica o relatório de saúde (`dados/torre.json`
    + `dados/TORRE.md`, a terceira janela humana, irmã
    do PAINEL e do GRAFO).

    **registro.py** é a peça de adoção: qualquer robô
    chama `registrar(...)` no fim da própria corrida e
    grava uma linha em
    `dados/torre/registro-execucoes.jsonl` —
    `{run_id, familia, inicio, fim, estado, entradas,
    saidas, pendencias_geradas, nota}`, com cada
    entrada/saída assinada por **sha256 do conteúdo**
    (a fórmula dos retratos da memória). É esse livro
    que sustenta o rastreio de versão: resultado →
    hash gravado → run_id que o produziu. Na v1 quem
    adota é o **próprio braço de dados** (o pipeline
    se autorregistra como epílogo, depois do grafo);
    o caminho de adoção das outras famílias é cada
    uma ganhar o mesmo epílogo em construções
    futuras — até lá, família sem linha no livro
    aparece como **"sem registro"**, nunca como
    saudável inventada.

    **torre.py** lê quatro fontes, só leitura: (1) o
    **histórico do GitHub Actions** de todas as
    famílias (API de workflow runs do próprio repo,
    permissão `actions: read` declarada no workflow;
    API inacessível → a torre **degrada** para o livro
    e declara a degradação — estado de corrida nunca
    é fabricado); (2) o **livro de registros**; (3) a
    **genealogia** (quem produz/consome no braço —
    base da detecção de **saídas órfãs**: arquivo
    intermediário produzido que nenhum robô lê;
    produtos terminais e janelas humanas têm o
    consumidor fora da frota por desenho e não
    contam); (4) as **filas com idade** —
    `dificeis.json` (pendência mais velha por
    `primeira_vez`, limiar declarado de 7 dias) e os
    resumos de turno das caças. Convenção de estado
    do Actions: sucesso = completa, falha = falha,
    **cancelada = parcial** (nesta frota, cancelada
    é quase sempre corrida substituída — parcial,
    nunca sucesso). Família sem corrida há mais de
    168h (limiar declarado) é sinalizada **muda** —
    sinal pra olhar, não veredito: família sob
    demanda pode ficar muda legitimamente.

    **Cegueiras declaradas no próprio relatório:** o
    histórico do Actions é uma janela (as 100
    corridas mais recentes do repo — silêncio além
    da janela é declarado, não medido); sem epílogo
    de registro, a torre vê a corrida mas não as
    entradas/saídas assinadas dela; pendências fora
    da pilha de difíceis ainda não têm arquivo de
    idade legível na v1. O painel ganha 3 métricas
    da torre (famílias com corrida recente, saídas
    órfãs, pendência mais velha em dias) — sem
    `torre.json`, NÃO DIZ declarado, no mesmo
    padrão. Como o painel roda antes da torre no
    pipeline, ele lê a torre da corrida anterior.

    **Primeira varredura (2026-12-02, corrida
    46855438538, banco vivo):** o livro de registros
    abriu com a 1ª linha — o autorregistro do braço
    de dados (34 entradas e 15 saídas assinadas por
    hash). Na janela das 100 corridas mais recentes
    do repo, 5 famílias observadas (pages, dados,
    visão, montagem, montador — a janela estava
    tomada pelas corridas do próprio dia: a cegueira
    declarada, visível), todas com corrida recente,
    0 mudas, 0 em falha; 64 falhas/parciais na
    janela, quase todas corridas **canceladas
    substituídas** (a convenção parcial em ação).
    **1 saída órfã real: `relatorio-impacto.json`** —
    produzido a cada corrida e lido por robô nenhum
    (só o Jarbas, no chat). Pilha de difíceis com 4
    itens, a mais velha com 0,5 dia, 0 acima do
    limiar. Rastreio de versão provado na estreia:
    `dataset-v1.jsonl` → corrida 46855438538, hash
    confere. Degradações: **nenhuma** — a API do
    Actions respondeu de dentro do workflow com a
    permissão `actions: read`.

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
- Lugar aposentado não publica: lugar retirado por decisão
  registrada (`dados/exclusoes.json`, com motivo e data — ex.:
  lugar pessoal, 2026-12-03) fica fora do dataset e, por
  consequência, do benchmark, da amostra e dos pares de treino;
  as linhas são contadas por lugar em `metricas.json`
  (`lugares_aposentados`). Aposentadoria é estado reversível por
  decisão — a fonte nunca é apagada nem editada.
- Licenciar para todos, exclusividade nunca (lição do caso
  Scale×Meta).

## Como roda

Automático: qualquer push em `dados/**` dispara
`.github/workflows/dados.yml` (testes → empacotador → gerador →
validador → painel de qualidade → robô de validade → robô de
genealogia → relatório de impacto → robô de memória histórica
→ robô de grafo → grava as saídas via salva.py). O mesmo workflow roda por agenda toda
**segunda às 09:00 JST** — a varredura de validade semanal sai
antes da coleta da cesta (segunda 10:00 JST).

Manual: `python3 -m dados.empacotador && python3 -m dados.gerador
&& python3 -m dados.validador && python3 -m dados.qualidade &&
python3 -m dados.validade && python3 -m dados.genealogia &&
python3 -m dados.impacto && python3 -m dados.memoria &&
python3 -m dados.grafo` e `python3 -m dados.teste_dados &&
python3 -m dados.teste_qualidade && python3 -m dados.teste_validade
&& python3 -m dados.teste_genealogia && python3 -m dados.teste_memoria
&& python3 -m dados.teste_grafo`.

Peças seguintes (ainda NÃO aprovadas/construídas): leaderboard
público (a vitrine de avaliação, equivalente ao SEAL da Scale) e a
página de licenciamento.

## Cofre (auditoria 2026-12-11)

Benchmark com respostas, dataset, genealogia, grafo, retratos e
pares de treino **não moram mais no repo público**: vivem no
bucket privado `dados-cofre` do Supabase Againdex. O pipeline
gera no runner, `dados/cofre.py --subir` cofrea, e o workflow
apaga as cópias locais antes do commit. Público: métricas,
resumos, painel, validade e a `amostra-50.jsonl` (queimada,
declarada em `AMOSTRA.md`). A corrida de avaliação baixa o
benchmark do cofre (`--baixar`). As 300 perguntas atuais foram
expostas no histórico público até 2026-12-11: tratadas como
queimadas para venda; a leva nova nasce no cofre.
