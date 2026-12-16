# Fatia de BANHOS — onsen de uso diurno (日帰り温泉)

Robôs que leem as páginas **oficiais** das casas de banho e
montam a ficha no modelo da página do Yorozuya: regra de
tatuagem, banho privativo （貸切風呂）, horário de day-use e
preço — cada fato com **fonte + data + citação verbatim**, no
modelo **PODE / NÃO PODE / NÃO DIZ**. Campo sem evidência é
NÃO DIZ (nunca zero, nunca chute); divergência entre fontes
oficiais = NÃO DIZ no campo + dúvida gravada em `duvidas.json`
pro Jarbas decidir. Nunca experiência inventada: quem escreve
não entrou no banho, e a ficha diz só o que a fonte diz.

## Estrutura (o molde da sala de análise)

- `leitor.py` — o leitor da fatia. REUSA o motor da sala de
  análise (`analise/motor/`): a camada de busca educada
  (`busca.py`, ≥4 s/host, cache por corrida) e a doutrina do
  colhedor multifontes (`colhedor.py`) — escada de fontes
  (oficial primeiro), divergência = NÃO DIZ + dúvida,
  validador de procedência (número sem trecho que o sustente
  não entra). **Extração de texto zero olho (LLM)**:
  determinística, como o colhedor — com UMA exceção estreita
  e com gabarito (2026-12-09): o preço que só existe como
  IMAGEM de tabela, lido por `preco_imagem.py` (o olho
  transcreve, o extrator determinístico decide, e o fato só
  entra confirmado por 2 transcrições).
- `fila.json` — a fila: onsen de uso diurno de **Nagano +
  Niigata**. Sem registro oficial único de onsen, cada
  candidato entra com **procedência nomeável** (a lista
  pública que o nomeia: turismo oficial da província/
  município, associação de onsen, página oficial da casa) —
  sem procedência, não entra. Semente de 10 casas em
  2026-12-07 e expansão no mesmo dia (+16 Nagano, +11
  Niigata = **37 casas**), verificadas uma a uma — ver
  "Fontes da fila" abaixo. A `fonte_lista` de cada casa é
  também a candidata à camada SEGUNDO A FONTE da ficha
  (ver "A CAMADA ROTULADA" abaixo).
- `fontes_secundarias.json` — o **registro do portão de
  termos**: cada fonte secundária com status APROVADA /
  REPROVADA, motivo e data da checagem (termos + robots
  lidos ao vivo). O leitor só consulta fonte APROVADA;
  sem registro, não entra.
- `estado.json` — feitos / estacionados (com motivo) /
  última corrida. Nenhum outro robô escreve nestes arquivos.
- `fichas/<id>.json` — a saída: uma ficha por casa, gerada
  das leituras.
- `montagem.py` — o montador da **página pública dos
  banhos** (`diretorio/banhos.html`, no ar desde 2026-12-07
  com a palavra do Fabricio): monta a página DAS FICHAS
  (nada de HTML à mão), no visual da página das estações —
  contador honesto no topo (lidas de quantas na fila),
  veredito por campo com fonte + data + citação **e o
  rótulo da camada de cada fato** ([OFICIAL] × [SEGUNDO A
  FONTE]), casa da
  fila só como nome, sem veredito. Roda no workflow da
  fatia, depois do leitor: ficha nova entra, a página se
  regenera sozinha. `teste_montagem.py` é a suíte offline
  dele (portão da página no workflow).
- `duvidas.json` — divergências e números sem procedência,
  gravados com a evidência, pra decisão do Jarbas.
- `preco_imagem.py` — o leitor de tabela de preços em
  IMAGEM (2026-12-09): o único olho da fatia, no gatilho
  estreito do preço que não está em texto. Suíte:
  `teste_preco_imagem.py`; gabarito ao vivo:
  `gabarito_preco_imagem.json`.
- `preco_json.py` — a rota DETERMINÍSTICA de preços pelo
  JSON oficial da rede (2026-12-09): o degrau do meio da
  escada do `preco_pacote` dos cafés (texto → JSON →
  imagem), só 快活CLUB — a rede publica um JSON de preços
  por loja, e a tabela vigente é escolhida pela regra do
  próprio JS oficial. Suíte: `teste_preco_json.py`;
  gabarito ao vivo: `gabarito_preco_json.json` (14 lojas,
  14/14).
- `repescagem.py` — a segunda passada das ESTACIONADAS
  (2026-12-09): domingo 20:00 JST, orçamento de 24 chamadas
  e teto de 2 tentativas por casa (depois, só na mão com
  --id). Suíte: `teste_repescagem.py`; workflow:
  `.github/workflows/banhos-repescagem.yml`, no mesmo grupo
  de concorrência (`banhos`).
- `teste_banhos.py` — suíte offline da fatia (portão do
  workflow: vermelho trava a leitura).
- Workflow: `.github/workflows/banhos.yml` — grupo de
  concorrência próprio (`banhos`), gatilho por push na fila
  e agenda (ver abaixo).

## A DIVISÃO — peso e prazo (decisão do Fabricio, 2026-12-07)

A frota se divide com peso e prazo, não por relógio:

- **Até a viagem (30/12/2026): banhos = linha principal.**
  A fatia roda no ciclo normal (2×/hora) com lote cheio da
  fase (`LOTE_PRINCIPAL = 4` por corrida). Meta da fase:
  onsen de uso diurno de Nagano + Niigata cobertos antes
  de 30/12.
- **Depois de 30/12: reequilibra pra fechar as estações**
  (faltavam 478 em 07/12). O lote dos banhos cai pra
  `LOTE_REEQ = 1` por corrida — manutenção, sem disputar.
- **REGRA DA VIRADA (final):** quando
  `diretorio/resumo.json` mostrar `montadas >= registro`
  (estações 1.234/1.234), a fatia volta a lote cheio
  (`LOTE_CHEIO = 10`) — **quem fechar primeiro, a frota
  inteira consolida no outro**. Se os banhos fecharem
  primeiro (fila vazia), a fatia simplesmente encerra:
  não há o que consolidar nela.

A fase é calculada a cada corrida por `leitor.fase()` (data
+ resumo das estações) e fica gravada em
`estado.json → ultima_corrida`. `BANHOS_LOTE` no ambiente
sobrescreve o lote (válvula manual do Jarbas).

**Por que nenhum arquivo das estações mudou:** a leitura dos
banhos é determinística (zero olho) e busca páginas em hosts
das casas/associações — não toca a cota de olho (Groq/Gemini)
que é o recurso disputado das estações, nem filas, dados ou
workflows delas. A repartição inteira mora nesta fatia
(cadência + lote por fase). O relatório da construção
registra isso explicitamente.

## Fontes da fila (semente + expansão de 2026-12-07)

Não existe registro oficial único de onsen — a fila nasce de
listas públicas nomeáveis, e cada candidato só entrou com a
página oficial aberta e conferida (day-use explícito ou casa
evidentemente só de banho). As fontes servem como prova de
existência e nome; **preço, horário e regra vêm sempre da
página oficial da casa**, na leitura — nunca da lista.

**Nagano** — Go NAGANO 長野県公式観光サイト (turismo oficial
da província; 12 das 16 casas da expansão), 白骨温泉 公式サイト
(associação de onsen de Shirahone; 2), 小布施文化観光協会
(1), ながの観光net / Nagano CVB (1). **O que elas NÃO
cobrem:** o Go NAGANO é cadastro de pontos turísticos, não
registro de onsen — cobre bem as casas famosas, mas não a
camada de banhos municipais pequenos e 共同浴場 de bairro
(várias cidades têm 1–3 que nunca entraram no cadastro), e
parte das fichas dele está desatualizada (URL antiga, preço
divergente) — por isso ele nunca é fonte de fato da ficha.

**Niigata** — にいがた観光ナビ （新潟県観光協会； 5 casas da
expansão + 2 sementes), 妙高観光局 (banhos públicos de
Myoko), 魚沼市観光協会， 村上市観光協会， 越後湯沢観光ナビ,
日本秘湯を守る会， さど観光ナビ. **O que elas NÃO cobrem
bem:** a にいがた観光ナビ é forte em casas grandes e fraca/
desatualizada em banhos municipais pequenos e 野天風呂
gratuitos (preço da 滝の湯 diverge da página atual da
妙高観光局； a 河原の湯 só aparece em página conjunta com a
黄金の湯）, e a cobertura de Sado é centrada em hospedagem —
day-use avulso fora dos ryokan listados praticamente não
aparece em nenhuma dessas fontes.

**Reprovados na expansão (ficaram fora, com motivo):**
せせらぎの湯 （乗鞍高原） — sem fonte-lista independente que a
nomeie e sem operação regular (banho gratuito sazonal, sem
atendente); 駒の湯山荘 （魚沼市） — day-use suspenso/indisponível
hoje, sem confirmação oficial; "白玉の湯 佐取館" como nomeado
— a casa não existe com esse nome em Tsukioka （佐取館 é a
翠玉の湯 de 咲花温泉，五泉市）; entrou no lugar a 白玉の湯 泉慶，
a casa certa, com a correção registrada na nota dela.

## Orçamento de educação

- **Teto de 12 chamadas de página por ficha**
  (`MAX_CHAMADAS` — o padrão da casa): página oficial +
  internas de preço/regra do mesmo site **+ a página da
  fonte secundária, quando consultada — o teto soma as
  duas camadas**. Estourou ou falhou = casa **estacionada
  com motivo**, nunca chutada.
- Busca educada herdada do motor: ≥ 4 s entre pedidos ao
  mesmo host, cache por corrida, UA honesto.
- Lote por corrida conforme a fase (acima); agenda em
  minutos desencontrados dos ciclos das estações.

## A ficha (modelo Yorozuya)

Campos: `day_use` (recebe sem pernoite?), `horario_day_use`,
`preco_adulto` (com `preco_alternativo` quando a página
oficial publica preço noturno/de desconto), `tatuagem`
(PODE / PODE_COM_CONDICAO com banda — `proibido`, `adesivo`,
`so_no_privativo`, `livre` — / NAO_PODE / NAO_DIZ) e
`banho_privativo` (TEM / NAO_TEM / NAO_DIZ). Cada fato:
`{valor, veredito, fonte, url, trecho, casamento, data,
fonte_unica, camada}` — o campo `camada` é o rótulo da
seção abaixo (`OFICIAL`, `SEGUNDO_A_FONTE` ou `null` num
NÃO DIZ). Item não verificável sai da conta — não vira
zero nem média.

## A CAMADA ROTULADA (decisão do Fabricio, 2026-12-07)

A ficha tem **duas camadas de fato, sempre rotuladas** —
extensão do modelo REGRA × PRÁTICA da casa: o objetivo é
trazer a informação, mesmo que ela não seja oficial; o que
não pode é ela vir disfarçada.

- **OFICIAL** — lido da página oficial da casa, com data.
  É o veredito forte, o que o leitor sempre fez.
- **SEGUNDO A FONTE** — fato vindo de fonte pública
  nomeada (a `fonte_lista` da casa na fila: associação de
  turismo, portal especializado, prefeitura), com **nome
  da fonte + data**. Entra só onde a página oficial NÃO
  declara o campo, e só se a fonte passou no **portão de
  termos** (abaixo).

Resolução por campo (em `leitor._resolver_campo`): oficial
sozinha manda; secundária preenche a lacuna; as duas
concordando, fica a oficial (ela confirma a secundária);
as duas **discordando = NÃO DIZ + dúvida gravada** em
`duvidas.json` — a doutrina do colhedor aplicada entre
camadas. A leitura oficial, quando chega ou se renova,
confirma ou corrige a camada secundária. Na página, cada
fato mostra o rótulo `[OFICIAL]` ou `[SEGUNDO A FONTE]` na
linha de fonte, e o texto da resposta nomeia quem declarou
— a camada secundária nunca se apresenta como oficial.
Texto e foto de portal nunca são copiados: entra o fato,
com a citação de procedência guardada na ficha.

**Prova ao vivo (2026-12-07):** na 楓の湯 (kaede-no-yu,
Yamanouchi), a página oficial declarou horário e preço,
mas não o day-use; quem preencheu foi a camada secundária
— `day_use` PODE **[SEGUNDO A FONTE: Go NAGANO]**. E a
doutrina mordeu onde devia: em katakurakan e mimizuku-no-yu
as camadas divergiram no horário (e o preço divergiu
dentro das páginas) — os campos ficaram NÃO DIZ com as
dúvidas gravadas pras decisões do Jarbas.

### Portão de termos das fontes secundárias

Antes de qualquer fonte virar camada, os **termos e o
robots.txt** dela são checados atrás de proibição expressa
de coleta automatizada (scraping/crawling) — o teste que
reprovou a **Nifty Onsen**: os termos da Nifty Lifestyle
(共通利用規約， Art. 8º item 7) proíbem scraping/crawling
sem permissão, e o Art. 11 veda a republicação comercial
do conteúdo. Registro vivo em
`banhos/fontes_secundarias.json` (o leitor consulta o
registro a cada leitura; **sem registro ou sem APROVADA,
a fonte não entra** — default-deny; a Nifty está bloqueada
também em código, nominalmente).

Checagem de 2026-12-07 (termos/robots lidos ao vivo):

| Fonte (host) | Resultado |
|---|---|
| ニフティ温泉 (onsen.nifty.com) | **REPROVADA** — Art. 8º item 7 dos termos da Nifty Lifestyle; porta futura = parceria/permissão |
| Go NAGANO (db.go-nagano.net) | APROVADA — robots sem bloqueio; sem proibição expressa localizada |
| にいがた観光ナビ (niigata-kankou.or.jp) | APROVADA — site-policy lida, sem proibição expressa |
| 白骨温泉公式サイト (shirahone.org) | APROVADA — política lida, sem proibição expressa |
| 上田市公式HP (www.city.ueda.nagano.jp) | APROVADA — guia de uso lido, sem proibição expressa |
| 弥彦観光協会 (www.e-yahiko.com) | APROVADA — sem robots/termos localizados com proibição |
| 越後湯沢観光ナビ (www.e-yuzawa.gr.jp) | APROVADA — privacidade lida, sem proibição expressa |
| 日本秘湯を守る会 (www.hitou.or.jp) | APROVADA — página de uso lida, sem proibição expressa |
| 魚沼市観光協会 (www.iine-uonuma.jp) | APROVADA — privacidade lida, sem proibição expressa |
| 公営国民宿舎 (www.kokumin-shukusha.or.jp) | APROVADA — sem robots/termos localizados com proibição |
| ながの観光net (www.nagano-cvb.or.jp) | APROVADA — privacidade lida (só dados pessoais), sem proibição expressa |
| 小布施文化観光協会 (www.obusekanko.jp) | APROVADA — privacidade lida, sem proibição expressa |
| 村上市観光協会 (www.sake3.com) | APROVADA — robots sem bloqueio; sem proibição expressa localizada |
| 諏訪市観光協会 (www.suwakanko.jp) | APROVADA — política lida, sem proibição expressa |
| 十日町市観光協会 (www.tokamachishikankou.jp) | APROVADA — privacidade lida, sem proibição expressa |
| 湯沢町公式HP (www.town.yuzawa.lg.jp) | APROVADA — sem robots/termos localizados com proibição |
| 白馬村公式観光サイト (www.vill.hakuba.nagano.jp) | APROVADA — política/termos lidos, sem proibição expressa |
| さど観光ナビ (www.visitsado.com) | APROVADA — sem robots/termos localizados com proibição |

"APROVADA" vale só pra camada rotulada (fato com nome +
data, sem copiar texto/foto) e cai se os termos da fonte
mudarem — re-checar antes de confiar de novo.

## Cafés com chuveiro — categoria própria (2026-12-07)

Decisão do Fabricio (2026-12-07): internet cafés japoneses
（ネットカフェ) com chuveiro entram na fatia como **categoria
própria** ("café com chuveiro", separada dos onsen) — banho
no sentido prático: quem dorme no carro, 24h, rede com lista
oficial de lojas. Ficha adaptada, no mesmo modelo da casa
(fato com fonte + data + citação; o que a página não diz é
NÃO DIZ):

- `chuveiro` — PODE / NAO_PODE / NAO_DIZ;
- `preco_chuveiro` — preço avulso do chuveiro publicado EM
  TEXTO na página oficial da loja (0 = gratuito);
- `preco_pacote` — menor pacote (pack), pela escada de
  fontes oficiais: texto da página → JSON oficial da rede
  → tabela em imagem;
- `funcionamento_24h` — PODE / NAO_PODE / NAO_DIZ (só vale
  declaração da PRÓPRIA loja; cabeçalho genérico de "lojas
  vizinhas" não é evidência);
- `sala_privativa` — TEM / NAO_TEM / NAO_DIZ （鍵付完全個室).

**Tabela de preços em imagem não é texto**: rede cuja página
da loja publica a 料金表 como imagem (caso da 快活CLUB) tinha
`preco_pacote` = NÃO DIZ honesto. A escada desde 2026-12-09
(decisão do Fabricio): antes da imagem, o degrau
determinístico de `preco_json.py` — a rede publica o JSON
que alimenta a tabela renderizada por JS
(`kaikatsu.jp/public/<loja>.json`), e o MESMO extrator lê
as linhas da tabela vigente (a escolha da tabela replica a
regra do JS oficial da loja: janela datada contendo agora
vence, a sem data é a reserva — a reserva pode ser a tabela
antiga). JSON e página em texto divergindo = NÃO DIZ +
dúvida, sem cair pro olho. Gabarito ao vivo:
`gabarito_preco_json.json` (14 lojas da frota, 14/14).
Só então, se o JSON não resolver, o gatilho estreito de
`preco_imagem.py` tenta a imagem: o olho da frota
TRANSCREVE a tabela e o extrator determinístico lê a
transcrição — fato só entra com citação
(URL da imagem + trecho transcrito) e CONFIRMADO por duas
transcrições com o mesmo valor; tabela +税/税別 (defasada)
não entra. Gabarito ao vivo: `gabarito_preco_imagem.json`
(5 lojas reais, 5/5 — 3 extrações e 2 recusas corretas).

Arquivos da categoria: `fila-cafes.json` (fila),
`cafes.py` (leitor — reusa o motor e as peças do leitor de
onsen; estado e dúvidas próprios: `estado-cafes.json`,
`duvidas-cafes.json`), `secao_cafes.py` (a seção da página,
render puro), `teste_cafes.py` (suíte offline). As fichas
moram na mesma pasta `fichas/`, com `"tipo":
"cafe_chuveiro"` — a montagem as separa: nunca viram bloco
de onsen, e a página ganha a seção "Cafés com chuveiro" ao
fim dos blocos de onsen, com contador próprio no pulso
("cafés com chuveiro: X lida(s) de Y lojas"). O leitor de
cafés roda no mesmo `banhos.yml`, depois do leitor de
onsen, com o MESMO lote da fase (a divisão 2/3 × 1/3 não
muda: os cafés disputam o lote da fatia, não o das
estações).

### Portão de termos das redes (passo zero, 2026-12-07)

Pergunta do Fabricio: "mas pode pegar desses sites?" —
antes de QUALQUER leitura automatizada de uma rede, os
termos de uso do SITE da rede + o robots.txt são lidos e
conferidos (o mesmo teste que reprovou a Nifty Onsen:
termos da Nifty Lifestyle, Art. 8º item 7, proíbem coleta
automatizada). Rede sem termos localizáveis = NÃO DIZ
jurídico: fica FORA até prova, registrada como pendente.

- **快活CLUB (Kaikatsu Club) — APROVADA.** Termos lidos em
  2026-12-07: a política do site da operadora
  （快活フロンティア, kaikatsufrontier.co.jp/term/) trata de
  dados pessoais, terceiros e links — **nenhuma cláusula
  proíbe coleta automatizada nem reprodução**; o 会員規約 de
  kaikatsu.jp regula a associação às lojas, não o site.
  robots.txt de kaikatsu.jp: só bloqueia
  `/shop/detail/vacancy.html*` (página de vagas) — o leitor
  de cafés NUNCA busca essa página (bloqueio explícito no
  código). Fila a partir da lista oficial de lojas da rede
  (dataset público do próprio site, kaikatsu.jp/shop/data/
  shop.js, lido em 2026-12-07): lojas com o selo de serviço
  シャワー em Nagano + Niigata = **14 lojas** (7 + 7), todas
  com chuveiro gratuito segundo a lista. Uma loja de
  Niigata sem o selo de chuveiro ficou fora — a categoria é
  café COM chuveiro.
- **自遊空間 (Jiyū Kūkan) — PENDENTE DE TERMOS (fora).**
  Nenhum termo de uso do SITE localizável em 2026-12-07
  (sitemap e rodapé conferidos: só o 会員規約 das lojas e a
  política de privacidade da operadora Run System).
  robots.txt só bloqueia wp-admin. Sem termos, não coleta —
  mesmo a rede tendo lojas com chuveiro nas duas províncias.
- **DiCE — PENDENTE DE TERMOS (fora).** Nenhum termo de uso
  do SITE localizável em 2026-12-07 (só a política de
  privacidade no sitemap); robots.txt só bloqueia /manage/.
  E, de qualquer forma, a rede não tem loja em Nagano nem
  Niigata (Hokkaido, Sendai, Saitama, Tóquio, Kanagawa,
  Osaka, Gunma) — fora da v1 por escopo também.

- **コミック・バスター (Comic Buster) — APROVADA (2026-12-16,
  varredura de Yamagata).** Termos do site lidos ao vivo
  (privacypolicy/ご利用規約）: nenhuma proibição de coleta
  automatizada; Art. 2º veda転載 de texto/imagem — fato
  reescrito com citação, nunca cópia. robots.txt ausente
  (404). Yamagata: 1 loja （酒田店, 男女別シャワー付）.
  快活CLUB em Yamagata: 4 lojas, 2 com chuveiro （鶴岡有料・
  山形高堂無料） entraram; 天童・米沢 sem selo de chuveiro
  ficaram fora. 自遊空間 segue pendente de termos e sem
  loja atual em Yamagata; マンボー/ポパイ/DiCE sem loja na
  província.

Outras redes （マンボー, ポパイ etc.) só entram depois de
passar pelo mesmo portão, uma a uma.

**Prova de leitura (2026-12-07):** 快活CLUB 長野昭和通り店
（長野市） — chuveiro PODE (gratuito, ¥0) · preço do pacote
NÃO DIZ (tabela em imagem) · 24h NÃO DIZ (a página da loja
não declara o próprio horário; o "24時間" do cabeçalho de
lojas vizinhas foi recusado como evidência) · sala
privativa TEM （鍵付完全個室) — 1 chamada, zero dúvidas.
