# ARMADILHAS DO KARUTARO — o mapa dos erros previstos

> Criado em 2026-11-30, a pedido do Fabricio: *"preveja as coisas que ele
> pode errar e crie armadilhas e soluções antes de acontecer."*
>
> Doutrina da casa: o robô caça e entrega sozinho; cada erro que ele já
> cometeu (ou que o QA consegue prever) vira **código** — guarda
> determinística primeiro, segundo olhar barato quando precisa de olho,
> e registro de tudo no campo `armadilha` da entrega, que é a lista que
> o Jarbas amostra. NÃO DIZ é sempre uma saída honrosa: na dúvida, a
> armadilha rebaixa — nunca deixa passar um veredito que a prova não
> sustenta.

## As que já existiam

| Erro previsto | Armadilha | Conduta |
|---|---|---|
| Página sem a citação literal ganhava veredito | **Coleira** (`_quote_ok` + leash no `eye_read_page`) | Citação que não está na página (NFKC + âncora de 12 caracteres + 85% de similaridade) → veredito cai pra NÃO DIZ |
| "Está fechada?" = SIM citando o horário de funcionamento (3 das 4 releituras de Gunma) | **Guarda de fechamento** (`_fechamento_guard`) | SIM em fechamento só sobrevive com marcador de fechamento TOTAL na citação e nenhum marcador de parcial/aberto; senão vira NÃO ou NÃO DIZ |
| Fechamento TOTAL de um ANEXO lido como fechamento da estação (129 ほろかない: "せいわ温泉ルオント　全館臨時休業のお知らせ" — o 全館臨時休業 era do onsen anexo; 3 outras camadas confirmavam a estação aberta) | **Escopo de instalação** (`_fechamento_sujeito` + `_sujeito_e_estacao`, dentro da guarda de fechamento) | "SIM" só se o SUJEITO do fechamento for a própria estação (ou ninguém for nomeado). Nome próprio de instalação (温泉・レストラン・食堂・売店・ホテル・旅館・センター・パーク…; 館 só com nome pra comparar) como sujeito, sem bater com o nome do lugar → fechamento de anexo = conduta do parcial: vira NÃO e a citação fica como contexto (o fato "o anexo está fechado" se registra, nunca como "estação fechada"). Autorreferência (当館・当施設) conta como a própria casa |
| Página oficial de OUTRO lugar respondendo como alvo (a vizinha Yoshioka nas 4 entregas; até Dōgo Onsen na 109) | **Filtro de assunto** (`_bate_assunto`) | Nome do lugar sem pedaço ≥2 caracteres em comum com o alvo → camada vira `fora_do_assunto` (registro, sem veredito) |
| Entrega com erro/sem lugares tratada como "fresca" e pulada por 20 h (caçada nº 2 de Gunma carimbou 12 estações sem ler nenhuma) | **Guarda de frescor** (em `hunt_fact` e na fila do `main`) | Frescor só vale com `eye == "on"`, sem `eye_error` e com lugares lidos; o resto volta pra frente da fila |
| Olho estourava a cota grátis e a caça morria | **Rotação de olhos** (`eye_json`: Groq 3 modelos → Gemini 3 modelos → OpenRouter dormente) | Baldes por modelo, descanso preventivo, 3 strikes e sai da rodada; ritmo `eye_pace` entre leituras |
| Veredito dizendo o CONTRÁRIO da própria citação (107: banho "sim" citando "足湯 クローズ"; 125: pernoite "sim" citando "ご遠慮" e banho "não" citando o anexo com onsen) | **Armadilha da contradição** (`_armadilha_contradicao` + `_segundo_olhar`) | Regra barata marca o suspeito (negação forte × SIM; afirmação de anexo × NÃO); UM segundo olhar só com o par pergunta+citação: discorda → corrige, ambíguo → NÃO DIZ, olho fora → NÃO DIZ. Teto de 12 olhares/entrega. Casos em `base["armadilha"]` |
| Página mudou e ninguém viu | **Memória viva** (`revisit_facts` + `changes.json`) | Relê os lugares mais velhos (≥48 h, máx. 2/turno), compara vereditos e grita o que MUDOU |

## Pacote preventivo — 2026-11-30

### 1. Entrega vazia nunca se grava + gravação incremental
- **Erro previsto (REAL):** o turno cortou no fim (tempo/cota) e os QUEROs
  129–132 ganharam `results-N.json` com `places=0` — arquivo vazio com cara
  de "entregue".
- **Armadilha:** (a) `hunt_fact` grava o progresso **a cada lugar lido**
  (`_grava_parcial`): snapshot marcado `"parcial": true` +
  `"eye_error": "parcial"` — guarda de frescor, fila e pista expressa
  tratam como NÃO entregue, e o passo de gravar do workflow (`if: always()`)
  comita o que já foi lido mesmo se o turno morrer; (b) `_grava_entrega`
  (usada no `main` e na `corrida`) **se recusa a gravar** entrega de fato
  com zero lugares: a ausência do arquivo é o sinal honesto de "ainda não
  lido", e o diário registra "ficou pra próxima". Produto com 0 fits
  continua gravando (0 fit é entrega honesta).

### 2. O número do veredito tem que estar na citação
- **Erro previsto:** "sim" de preço/hora cuja citação não carrega número
  nenhum — a ficha mostraria um valor que a prova não mostra; ou um futuro
  campo de valor (`valor`/`value`/`price`) divergindo da citação.
- **Armadilha:** `_violacao_numero`, determinística, sem olho. Números são
  canonizados (full-width → half-width, milhar sem vírgula). Campo de valor
  com número fora da citação → rebaixa. Critério de valor (preço/hora) com
  veredito "sim" e **nenhum** número na citação → rebaixa pra NÃO DIZ e
  marca `armadilha: "numero_fora_da_citacao"`. Exceções honestas: 無料
  (grátis é preço por extenso) e 年中無休. O "não" de existência não deve
  número a ninguém — só o "sim" de valor é cobrado.

### 3. Selo oficial só com endereço certo
- **Erro previsto:** agregador ou página de outro município vestindo o selo
  "oficial"; e o site oficial do cadastro (MLIT/portal) morto ou tomado,
  com terceiros herdando a confiança dele.
- **Armadilha:** (a) no ato da leitura, `_selo_endereco_ok`: havendo
  住所/所在地 na página, o município extraído dele tem que ser o do QUERO
  (outro município — **mesmo na mesma província** — rebaixa); sem endereço
  extraído, o município (ou o núcleo sem 郡, ou a província) tem que
  aparecer no texto lido. Rebaixado → camada `fora_do_assunto` + o endereço
  achado fica guardado na ficha (`endereco`). QUERO sem local no nome →
  a armadilha dorme. (b) `_site_oficial_caido`: a URL oficial do cadastro
  (a "página oficial:" dos detalhes da onda) respondendo 404/410 ou
  redirecionando pra **domínio de registro estranho** → `site_oficial_caido`
  na entrega e **todos** os vereditos travados em NÃO DIZ. 403/5xx/erro de
  rede = inconclusivo, não pune.

### 4. Bandeira de sazonalidade
- **Erro previsto:** "tem dog run: SIM" — só de maio a outubro. A ficha sem
  a estação do ano induz viagem furada.
- **Armadilha:** `_sazonal_trecho`: marcadores （冬季のみ/夏季のみ/期間限定/
  シーズン中のみ/〜月のみ/〜月限定/faixa 5〜10月） na citação de um "sim" →
  a resposta ganha o campo `sazonal` com o trecho. Não muda o veredito —
  adiciona a etiqueta.

### 5. Citação-fragmento vai pro segundo olhar
- **Erro previsto (REAL):** a 123 ganhou banho "sim" com a citação inteira
  sendo "温泉施設" — palavra de LEGENDA, que não afirma nada sobre aquele
  lugar.
- **Armadilha:** `_eh_fragmento`: citação com menos de ~40 caracteres, sem
  fim de frase e sem cara de célula completa de tabela/lista (rótulo:valor,
  preço em ¥, faixa de horário são células — curtas, mas completas) entra na
  fila do **mesmo segundo olhar** da armadilha da contradição, com a mesma
  conduta (confirma/corrige/rebaixa; olho fora → rebaixa). Teto próprio de
  8 olhares/entrega; além do teto, mantém o veredito mas marca
  `armadilha: "fragmento"` e registra o caso pra amostragem.

### 6. Fila de releitura por idade
- **Erro previsto:** fato envelhece mesmo sem a página mudar — preço de
  banho de 6 meses atrás continua "verdade" na ficha.
- **Armadilha:** `_releitura_idade`, no fim do turno, depois dos QUEROs da
  fila: QUERO cuja leitura mais recente (na biblioteca) passou de **90
  dias** volta pra fila — os mais velhos primeiro, **máx. 3 por turno**,
  registrado no diário como "releitura por idade". (A memória viva cobre a
  página que MUDOU; isto cobre o que não mudou de página, mas envelheceu.)

### 7. Dedupe canônico na biblioteca
- **Erro previsto (REAL):** a mesma estação lida pelo portal, pelo site
  próprio e pela prefeitura virava 3–6 registros no `facts.json` (a 125
  tinha 6), e a página do diretório não casava as leituras.
- **Armadilha:** `_fatos_mesclar`: chave = nome normalizado (NFKC, sem
  道の駅/pontuação, igual-ou-prefixo) + município; URL igual também funde.
  Quem fica é a leitura mais recente (e o município, uma vez conhecido,
  nunca se perde). Vale na gravação de `hunt_fact` e na da memória viva.

### 8. Espelho no povo
- **Erro previsto:** o mesmo relato copiado em N domínios (conteúdo
  replicado/press-release disfarçado) inflando o "consenso" da rodada do
  povo — 2+ relatos "independentes" que são um só.
- **Armadilha:** `_espelho_de` dentro de `_rodada_povo`: impressão digital
  = primeiros 200 caracteres normalizados do texto; similaridade ≥ 0,9 com
  relato já aceito → conta como UM (o espelho nem gasta olho), registrado
  em `povo["espelhos"]` e no diário.

### 9. Alarme de doença
- **Erro previsto (REAL):** os turnos das 02:51 e das 03:57 de 2026-11-30
  falharam de madrugada e ninguém soube o porquê até olhar o painel.
- **Armadilha:** estado no `heartbeat.json` (arquivo que o workflow já
  grava — nenhum arquivo novo). "Turno falhou" = exceção que escapou do
  `main` (a etapa fica registrada em `_ETAPA`: revisita, QUERO Nº X,
  releitura por idade, quadro) **ou** rodada em que toda entrega de fato
  veio vazia/com erro. **2 turnos seguidos** → grito na issue de sempre:
  "🩺 DOENTE: 2 turnos seguidos de caça falharam — última etapa: …".
  Turno bom zera o contador. **Limite honesto:** falha na etapa de
  gravar/enviar do workflow (git) acontece depois que o robô sai de cena
  e ele não enxerga — quem cobre o silêncio total é o vigia diário das
  ~09:46.

## Pacote preventivo — 2026-12-02

### 10. Nome de lugar que é erro de página não é nome
- **Erro previsto (REAL):** a página respondeu erro (ou o olho gravou o
  título da aba em vez do nome) e o "nome" do lugar no banco virou lixo —
  a auditoria do Jarbas pegou o benchmark Japan Ground Truth (braço
  `dados/`) com pergunta sobre **"403 Forbidden"** (gltjp.com, lido em
  2026-12-01). A varredura completa com a guarda achou a família inteira:
  **156 linhas em quarentena, 22 registros de nomes-lixo (21 nomes
  distintos)** — domínio no lugar do nome
  ("Wix.com", "tabelog.com", "kawanoakari.com"), o token interno
  **"nao_diz" como nome (80 linhas)**, título de página colado com URL
  ("道の駅おながわ｜…https://www.tohokukanko.jp>attractions>…" e mais
  12), a página de bot-check do Tabelog como nome
  ("tabelog.com (página de verificação de segurança)" — pega na
  leitura de volta, guarda reforçada no mesmo dia), mensagem de erro
  do Jalan como nome de hotel
  ("ただいまアクセスしにくい状況が発生しております", 2 fichas) e nome
  truncado de 1 caractere ("南", da estação 南ふらの).
- **Armadilha:** `nome_lixo` (`dados/nomes.py`), determinística, sem
  olho: frase de erro HTTP/JP, código de status puro ou abrindo o nome,
  domínio/URL no lugar do nome, token interno da frota, nome vazio ou
  de 1 caractere, marca de HTML. Vale em TRÊS pontos do braço de dados:
  na entrada do **empacotador** (facts.json, ondas, fichas de hotel),
  de novo no **gerador** (defesa em profundidade) e como **portão no
  validador** — nome-lixo em dataset/benchmark/amostra derruba a
  corrida, não publica.
- **Conduta:** nome-lixo NUNCA vira fato nem pergunta: a linha é
  excluída, **contada e o nome listado** (`quarentena_nomes_lixo` em
  `metricas.json` e em `benchmark-resumo.json`). O nome certo NÃO se
  inventa: o lugar espera a releitura da fonte e volta com nome limpo.
  Dataset 3.055 → 2.901 fatos; benchmark 244 → 242 perguntas;
  varredura final das 292 perguntas publicadas (benchmark + amostra):
  zero nome-lixo.
- **Fora desta armadilha (outra classe de erro):** nome de
  marca/franquia no lugar do nome do lugar (o olho gravou "Harry
  Potter" e "PAW Patrol" pelos lugares) — não é erro de página, é nome
  errado de lugar certo; fica registrado pra decisão do Jarbas.
- **Falta armar na fonte:** o mesmo `nome_lixo` na porta de entrada do
  `hunter.py` (onde o nome nasce pro facts.json) e do
  `analise/motor/colhedor.py`. Hoje a guarda mora no braço de dados;
  armar na fonte é o próximo passo — sem mexer no comportamento da
  caça no meio do prazo das estações.

## Como conferir

- Cada entrega carrega os casos no campo `armadilha` (lista com lugar,
  critério, veredito antigo → novo, citação, tipo e ação) — é a fila de
  amostragem do Jarbas.
- Suíte de testes offline do pacote (fixtures por armadilha + controles
  negativos + regressão da contradição): 113 verificações, todas verdes
  em 2026-11-30.
