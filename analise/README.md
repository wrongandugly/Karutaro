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
