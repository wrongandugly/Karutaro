# Sala de análise — os escritores (analistas)

Páginas de ANÁLISE escritas por robôs: ficha verificada + fatos
das OTAs + notas por rubrica pública calculável + texto-molde
que só usa fato verificado. Nunca experiência inventada: quem
escreve não dormiu no lugar, e a página diz isso.

## A sala de redatores

Um motor, vários escritores — nunca o contrário:

- **Motor compartilhado** (`motor/`): busca/cache com educação,
  adaptadores de OTA (Jalan primária, Rakuten secundária),
  dicionário de pictogramas/rótulos, rubricas, texto-molde,
  molde da página e o pipeline de um lugar (`processa.py`).
  Fonte única: escritor nenhum copia código do motor.
- **Escritores** (`escritores/`), cada um com fila, estado,
  pasta de páginas, workflow e grupo de concorrência próprios.
  **Nenhum arquivo é escrito por dois escritores.**
  - `escritor.py --shard hoku|chubu|nishi` — hospedagens/banhos
    do backlog já lido pela frota, fatiado por região
    (Hokkaido+Tohoku / Kanto+Chubu / Kansai+oeste).
  - `hoteis.py` — hotéis: a lista nasce da colheita das páginas
    de ranking de área do Jalan (piloto: Yudanaka/Shibu +
    Nagano cidade), pulando o backlog e a lista de bloqueio.
  - `transporte.py` — comparações de conforto de transporte a
    partir de tabelas de especificações com fonte
    (`dados/transporte-*.json`); não busca nada na rede.
- **Índice** (`indice.py`): reconstruído do disco a cada 30 min
  (a fonte da verdade são os arquivos de página) — gera
  `index.html`, `catalogo.json` e `desconhecidos.json`.

## Orçamento de educação (frota inteira)

O teto de pedidos às OTAs é da FROTA, não de cada escritor:

- cada processo espera **≥ 4 s** entre pedidos ao mesmo host
  (`ANALISTA_INTERVALO_SEG`);
- lote máximo de **3 lugares por corrida** e por escritor
  (`ANALISTA_LOTE`);
- por lugar: ≤ 1 página Jalan + ≤ 1 página Rakuten + páginas de
  área/ranking compartilhadas pela corrida (≤ 2);
- os gatilhos são pushes em filas distintas (ritmo humano) e
  cada escritor tem seu grupo de concorrência.

Teto realista agregado: ~11 pedidos por corrida de escritor,
corridas espaçadas — na prática, menos de 1 pedido a cada 4 s
para a frota inteira, e zero chamadas de olho (LLM) na v1.

## NOSSA LEITURA — a camada de análise (`motor/leitura.py`)

Sobre a ficha e as notas, cada página pode carregar o bloco
**NOSSA LEITURA — 当サイトの読み**: conclusões calculadas
deterministicamente DOS NÚMEROS DA PRÓPRIA PÁGINA — julgamento
a partir de dado, nunca impressão sem lastro (nada de
"aconchegante"/"delicioso"). Quatro tipos de conclusão:

- **posição**: a nota agregada dentro do conjunto gravado do
  mesmo escritor (outros lugares em `fatos/<fatia>/`) e o preço
  dentro da banda da área (ranking das OTAs). Sem conjunto
  gravado, sem frase — campo imaginado não existe;
- **a troca**: preço × o que a ficha prova que o lugar entrega
  (r = preço ÷ mediana da área + ganhos verificados), com a
  consequência condicional (quem deve pular e economizar);
- **veredito por perfil**: perfil → serve/não serve + o fato
  decisivo (banda oficial de tatuagem, nota de família,
  dia-de-uso, estacionamento, estação, nota do banho);
- **atenção**: desvio de uma norma CALCULADA dos dados
  gravados (ex.: check-out mais cedo que a moda do conjunto,
  com 3+ observações; mãe de avaliações pequena demais).

Se os dados sustentam menos de 2 conclusões, o bloco não
nasce e a página fica como estava. No transporte, a mesma
camada lê os duelos e a comparação de classes: o campo é o
conjunto de veículos/classes gravados em `dados/`.

## Refazer (refresh das páginas publicadas)

Os workflows de escritor rodam com `ANALISTA_REFAZER=1`: além
do lote de lugares novos (máx. 3), cada corrida **reprocessa
os lugares já feitos** com os dados frescos da OTA e o motor
atual. É assim que melhorias do motor (ex.: a NOSSA LEITURA)
chegam às páginas já publicadas pelas corridas normais — e de
quebra os agregados e preços nunca envelhecem além de um ciclo.

## Fontes do transporte (escada, não fonte única)

Os números dos duelos vêm de uma escada de fontes, nesta
ordem: (1) oficial da operadora (JR/Odakyu) e do fabricante;
(2) Wikipedia JP como espinha estruturada; (3) imprensa/base
especializada (jrrollingstock,鉄道コム,論文 técnica). Os
números de capa (pitch, configuração, tomadas) são conferidos
em **duas fontes independentes** sempre que alcançáveis;
divergência entre fontes vira NÃO DIZ com o conflito
registrado — nunca uma escolha silenciosa. Cada arquivo de
dados cita, por número, a fonte que o sustenta.

## Dicionário de pictogramas

`motor/dicionario.json` é a única fonte do significado dos
rótulos finitos das OTAs (no Jalan, a grade de amenidades ○/× é
um cadastro-mestre; cada verbete é o próprio rótulo, conferido
contra o texto vizinho da página). Rótulo fora do dicionário
**nunca** é interpretado: o escritor registra em
`desconhecidos` no seu arquivo de fatos e o índice agrega tudo
em `desconhecidos.json`, pro Jarbas decidir.

Booking.com e Agoda foram sondados em 2026-12-02 e ficaram
FORA da v1 (parede anti-robô / casca JS sem dados) — o laudo
está dentro do dicionário. Os adaptadores são por OTA justamente
pra uma terceira fonte entrar sem tocar nos escritores.

## Doutrina (a mesma da casa)

- Nota sai de regra publicada sobre item verificado; item não
  verificável sai da conta; menos da metade verificável = a
  nota inteira é NÃO DIZ; **não há nota geral**.
- Agregados de OTA são citados como número + fonte + data;
  texto de avaliação individual nunca é copiado; foto, nunca.
- Lugar sem página OTA ou com fetch falho é **estacionado**
  com motivo no estado da fatia — nunca chutado.
- Página de hotel: o eixo de tatuagem só existe se houver
  banho compartilhado com política publicada; senão o eixo
  nem aparece (não é NÃO DIZ em massa).

## Colhedor multi-fonte (transporte) — 2026-12-02

`motor/colhedor.py`: o escritor de transporte pesquisa SOZINHO.
A ordem é só a fila `filas/transporte-colheita.json` (dois nomes
= título da Wikipedia de cada veículo + classe comparada).
Escada de fontes determinística: Wikipedia JP por API de
wikitext (infobox `{{Infobox}}`/`{{鉄道車両}}` + corpo) ->
páginas citadas no artigo, pontuadas por regra (oficial da
operadora, fabricante, imprensa especializada; PDF é registrado
como "não lido", nunca chutado). Cada afirmação nasce com o
ESCOPO da frase (classe comparada / outra classe / série /
comparação) — número da classe errada não vaza pra comparada.

**Regra dos dois acordos**: manchete (pitch, layout, tomada,
largura) só é PRIMÁRIA com 2+ fontes independentes concordando
após normalização; 1 fonte = SECUNDÁRIA (vai à tabela com a
fonte nomeada, nunca decide veredito); empate no topo =
conflito -> NÃO DIZ; minoria dissidente sob maioria = primário
mantido + dissenso gravado. Conflitos e dissensos vivem em
`duvidas-transporte.json`. Procedência por número até a página:
a colheita crua fica em `dados/colheita-<slug>.json` e o
validador pré-publicação aborta o pedido se algum número da
página não tiver procedência ou se um secundário vazar pra
comparação. Zero olho. Prova viva: o duelo
ひのとり × アーバンライナー nasceu só dos dois nomes da fila.

## Localizador OTA — 2026-12-02

`motor/localizador.py` + workflow `analista-localizador.yml`
(dispara com push em `filas/localizar.json`): acha o cadastro
dos lugares estacionados "sem localizador OTA" varrendo as
superfícies enumeráveis (índice de áreas de onsen do Rakuten ->
páginas de área cujo rótulo casa com o município/área; rankings
de área do Jalan já conhecidos da frota). Identidade SÓ fecha
com nome + município/área concordando; ambíguo ou sem match o
lugar SEGUE estacionado e a varredura inteira (áreas, candidatos)
fica em `duvidas-localizador.json` — nunca se força casamento.
Confirmado: semeia `jalan_id`/`rakuten_id` na fila e o escritor
da fatia produz a página na mesma corrida. Primeira varredura
(2026-12-02): os 6 estacionados de Chubu são banhos de uso
diurno ou uma pousada fora das OTAs — nenhum match legítimo
existia; todos seguem estacionados, com a evidência gravada.

## Páginas JA não imprimem "NÃO DIZ"

"NÃO DIZ" é o nome interno (PT) do conceito. Nas páginas em
japonês o molde renderiza **公式情報なし** (fato não confirmado
em fonte oficial) e **算定不可** (nota não calculável) — regra
do `motor/molde.py`, herdada por todos os escritores.
Verificado ao vivo em 2026-12-02: zero ocorrências de
"NÃO DIZ" nas páginas JA republicadas.
