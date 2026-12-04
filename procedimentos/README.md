# Família PROCEDIMENTOS — Piloto nº 1 "Chegar e Morar"

Nova família do braço de dados da Againdex (desenho aprovado pelo
Fabricio em 2026-12-03): o mesmo método das estações — **fonte
oficial, citação verbatim, data, NÃO DIZ** — aplicado a
**procedimentos públicos e regras locais**:

- procedimentos nacionais (mudança de endereço, My Number,
  impostos, registros);
- regras e preços que mudam (tarifas, taxas, horários de serviços
  públicos);
- regras locais por cidade (lixo, estacionamento, balcões).

É a matéria das perguntas em que os modelos mais erram sobre o
Japão — e onde o erro tem consequência real (prazo perdido, taxa
inventada).

## A categoria nova no dataset

`procedimento` (5ª categoria, reconhecida pelo empacotador em
`dados/empacotador.py` e pelo validador). Cada fato é um campo de
um procedimento, com o esquema:

`procedimento · rotulo · nivel · orgao · campo · valor · veredito
· citacao · fonte · url · data_verificacao`

Campos típicos: `prazo`, `onde`, `documentos`, `taxa`,
`consequencia_atraso`, `horario`, `canal`, `categorias`,
`dias_coleta`.

## As duas regras novas

1. **Validade com calendário.** Fato de procedimento vence na
   **virada do ano fiscal japonês (1º de abril)**, mesmo dentro da
   janela de 365 dias — é em abril que o Japão muda suas regras.
   Implementado em `dados/validade.py` como configuração da
   categoria (`VENCIMENTO_FISCAL` + `prazo_efetivo`), com teste.
2. **Veredito em camadas.** Quadro **nacional** (a regra do órgão
   nacional) × detalhe **local** (a cidade) — nunca fundidos.
   Fato local só nasce de página do município; fato nacional, só
   de órgão nacional (portão mecânico `nivel_confere` na coleta).
   Detalhe local que a cidade não publica = **NÃO DIZ no nível
   local**, com o nível nacional intacto.

## Os portões (os da frota)

- só página oficial registrada em `fontes.json`;
- fato afirmado exige **citação verbatim presente na página**
  (o robô busca a página ao vivo e confere a frase);
- sem prova = `nao_diz` gravado, nunca chute;
- **PDF desce pelo olho de papel** (pacote `papel/`, desde
  2026-12-03): texto embutido → OCR com confiança → estaciona.
  O portão é o mesmo (citação verbatim no texto extraído) mais
  o portão de confiança do papel — trecho só em OCR fraco não
  sustenta fato (`OCR_FRACO`). `TETO_OLHO = 0` continua valendo
  pro olho de API/visão; o de papel é CPU nossa, sem cota;
- orçamento declarado: no máximo 12 páginas por corrida, pausa
  educada entre buscas.

## O TESTE DE GYODA — prova viva (2026-12-03)

O robô leu o site oficial da **Prefeitura de Gyoda**
(`www.city.gyoda.lg.jp`, 6 páginas) e produziu `fatos.json`:

- **26 fatos — 21 provados com citação verbatim, 5 NÃO DIZ.**
- **転入届/転居届/転出届**: prazos (14 dias / 14 dias / ~30 dias
  antes), documentos, onde （市民課）, o plantão de domingo do
  転居， e o contraste de canal — 転入 **não** aceita correio,
  転出 **pode** ser online pelo Myna Portal.
- **Lixo (a categoria-bandeira)**: os 6 fluxos de separação e os
  dias de coleta do distrito 行田地区， direto da tabela oficial.
- **My Number em Gyoda**: onde e quando renova o certificado
  eletrônico （市民課； úteis 8h30–17h15, domingo 8h30–12h; sábado
  e feriado **não**), a validade do certificado (5º aniversário),
  as duas senhas exigidas, os canais do pedido do cartão.
- **5 NÃO DIZ honestos**: taxa do 転入/転居/転出， consequência do
  atraso do 転入 e taxa de reemissão do My Number — as páginas da
  cidade **não declaram**; nada foi chutado.
- **2 estacionados (PDF)**: a tabela de separação por item
  (a que classifica a garrafa PET) e o calendário anual/dias
  substitutos — publicados só em PDF, fora da v1.
  **Desestacionados em 2026-12-03 pelo olho de papel** — ver a
  seção "O OLHO DE PAPEL EM GYODA" abaixo.

E a **sonda do avaliador, edição Gyoda** (`sonda-gyoda.json`):
20 perguntas no formato do benchmark (categoria `procedimento`),
com as armadilhas do desenho — prazo 14 dias × 1 mês, taxa
inventada, "dá pra fazer online?" — cada uma com gabarito
apontando para o fato/fonte. **O exame não foi rodado nesta
construção**; a sonda está pronta para a próxima rodada do
avaliador.

## A ONDA NACIONAL — o quadro nacional (2026-12-03)

Ordem do Fabricio executada pelos robôs: as fontes nacionais
registradas foram lidas com o mesmo método (`plano-nacional.json`,
teto declarado de **12 páginas**, uma por tema/órgão) e produziram
`fatos-nacionais.json`: **53 fatos de nível nacional — 50 provados
com citação verbatim (100% dos registrados) e 3 NÃO DIZ** — mais
**2 estacionados** declarados. A união da família mora em
`fatos.json` (79 fatos: 53 nacionais + 26 de Gyoda, níveis
separados pelo campo `nivel`).

Por tema:

- **My Number (Agência Digital + J-LIS) — 14 fatos (12 + 2 NÃO
  DIZ).** O contraste-assinatura: o **cartão** vale até o **10º
  aniversário** da emissão (menor de 18: 5º); o **certificado
  eletrônico**, até o **5º**, em qualquer idade. Renovação a
  partir de 3 meses antes, no município — e **gratuita** (J-LIS).
  Senha esquecida se redefine no balcão. Perda: suspensão 24/365,
  reemissão comum exige o 受理番号 da polícia; a **expressa** sai
  em ~1 semana, pedida em até 30 dias, por **¥2.000** (¥1.800 sem
  certificado). NÃO DIZ honestos: a contagem de erros que bloqueia
  a senha e a taxa da reemissão comum **não constam** das páginas
  nacionais lidas.
- **Registro de residente (Agência Digital) — 8 fatos.** O
  引越しワンストップ: desde 2023-02-06 o **転出届 é online em
  todos os municípios** e dispensa a ida à prefeitura antiga; o
  **転入届 continua presencial** e vence em **14 dias** da
  mudança (FAQ oficial) — e não pode ser antecipado. O 転出 é,
  por lei, **antes** da mudança. Saúde/pensão/cuidados podem
  exigir trâmites separados mesmo com o serviço online.
- **Estrangeiro (ISA) — 7 fatos.** 住居地の届出 em **14 dias**
  (chegada e mudança), **junto** com o 転入/転居 no balcão do
  município (não é ida à Imigração); procurador com 委任状；
  reemissão do 在留カード em 14 dias da perda; mudança de
  nome/nacionalidade em 14 dias **na Imigração**; notificação da
  instituição (emprego/escola) em 14 dias.
- **Carteira de motorista (NPA) — 10 fatos.** Mudança de
  endereço/nome: **sem prazo em dias** — a lei manda fazer
  **prontamente （速やかに）**; não fazer pode dar **multa de até
  ¥20.000**. Local/horário/taxa são **delegados** por desenho a
  cada polícia provincial (fato de delegação, não chute).
  Conversão de carteira estrangeira: **3 meses** de permanência
  no país da carteira, isenção **parcial** de provas mediante
  conferência, **sem procurador**, tradução só por órgão
  designado (ex.: JAF). Carteira internacional: 1 ano do
  desembarque ou o vencimento, o menor.
- **Pensão (JPS) — 5 fatos (4 + 1 NÃO DIZ).** Ao sair do
  emprego: procedimento de **categoria 1**; o cônjuge dependente
  perde a categoria 3 junto e faz o mesmo; quem vira dependente
  faz a categoria 3 **pela empresa do cônjuge**. Mudança de
  endereço **dispensa** aviso separado se a マイナンバー está
  ligada ao número de pensão. NÃO DIZ: a página nacional do JPS
  **não declara o prazo em dias** da troca — o número mora na
  orientação municipal (camadas, sem fundir).
- **Auxílio criança (こども家庭庁) — 9 fatos.** O órgão
  competente é a **Agência das Crianças e Famílias** (o tema saiu
  do MHLW em 2023; a fonte foi acrescentada ao `fontes.json`,
  v1.1). Valores: **¥15.000** (<3 anos), **¥10.000** (3 anos até
  o ensino médio), **¥30.000** do 3º filho. Pedido em **15 dias**
  do dia seguinte ao nascimento/mudança — **15, não 14** — e o
  atraso **perde os meses** (sem retroativo). Pagamento nos
  meses pares, 2 meses por vez.

**Estacionados da onda (2):** o quadro legal direto do **MIC**
(base registrada retorna 404 e as páginas do ministério são
Shift_JIS, que o leitor v1 — UTF-8 — não decodifica; os prazos
foram provados via Agência Digital e ISA) e o **prazo de
inscrição do seguro nacional de saúde** (o MHLW publica índice
do sistema e PDFs, sem o prazo em texto corrido — o prazo consta
da regra de execução e é comunicado por cada município).

E a **sonda nacional** (`sonda-nacional.json`): **47 perguntas**
(27 diretas, 20 armadilhas) no formato do benchmark, gabarito
apontando para os fatos nacionais. **Exame não rodado** — pronta
para a próxima rodada do avaliador, junto com a de Gyoda.

Integração conferida na regeneração seguinte: o dataset passou
de 3.548 para **3.601 fatos** (+53 = exatamente a onda nacional),
com a categoria `procedimento` somando os 50 novos provados.

## O OLHO DE PAPEL EM GYODA — os 2 PDFs lidos (2026-12-03)

Ordem do Fabricio: construir a camada 1 (OCR + regras, 100%
nossa, ¥0) e prová-la nos 2 PDFs que o teste de Gyoda tinha
estacionado. A camada virou o pacote compartilhado **`papel/`**
(texto embutido → OCR Tesseract `jpn` com confiança → estaciona;
ver `papel/README.md`). Os dois PDFs tinham **camada de texto
embutida** — nem precisou OCR: método `papel:texto`, página 1,
gravado em `metodo_leitura` de cada fato novo. **5 fatos novos**
entraram em `fatos.json` (a família passa a 84 fatos):

- **`item_pet`** — a resposta que a sonda esperava: no regime
  vigente (coluna <新施設稼働まで> da tabela comparativa oficial
  資料2, de 2025-03-15), a **garrafa PET é item principal do
  燃やせないごみ** (não-queimável, 2×/semana) — a tabela a lista
  na célula desse fluxo, após plásticos, embalagens plásticas e
  metais/vidros/cerâmica. O gabarito da pergunta do PET em
  `sonda-gyoda.json` foi atualizado com o fato e a citação.
- **`item_pet_futuro`** — no regime pós-nova-usina (proposta da
  secretaria,稼働 prevista para 2028-04-01), o PET ganha fluxo
  próprio 資源物【ペットボトル】 (2×/mês) e os plásticos do
  queimável passam a excluí-lo expressamente
  （ペットボトルを除く）. Quem responder o regime futuro como
  regra atual erra a sonda — a armadilha ficou mais afiada.
- **`dias_substitutos`** — calendário 令和8年度： coleta em
  feriado tem **coleta substituta （振替収集） nas datas da
  tabela oficial**; fora das datas listadas, não há substituição.
- **`dias_substitutos_fim_de_ano`** — o período de fim de ano
  da tabela vai de **29/12 a 3/1**.
- **`calendario_distrito_ipponmachi`** — da tabela distrital
  oficial (42 páginas, 令和8年度）: 一本町 com queimável
  seg–qua/sex, não-queimável seg/qui, volumoso na 2ª quarta,
  perigoso na 1ª sexta, latas/vidros na **1ª segunda**,
  papel/tecido no 2º sábado.

**Divergência declarada (sem fundir):** a tabela distrital em
PDF dá latas/vidros de 一本町 na **1ª segunda** do mês; a
tabela-resumo em HTML lida no teste (página 5859) dava **1ª e
3ª segundas** pro mesmo bairro (no PDF, 1ª+3ª é a linha de
二本町）. As duas fontes são oficiais e os dois fatos ficam de
pé, cada um com sua citação e data — o PDF é o calendário
令和8年度 por distrito; a divergência fica registrada aqui e
na conta de alcance do `papel/README.md`, nunca maquiada.

**E o companheiro pequeno:** o leitor ganhou **decodificação
por charset** (`coleta.decodificar_html`: cabeçalho HTTP →
<meta charset> → UTF-8 → reserva CP932; Shift_JIS vira CP932,
com teste). O estacionado do MIC foi atualizado: a metade
charset do bloqueio acabou — o que resta é a URL registrada
retornar 404. O leitor das estações **não** tem o defeito
(usa navegador de verdade via Crawl4AI em `wave.py`, que
resolve charset nativamente) — declarado, sem conserto
desnecessário.

## A VARREDURA DE LICENÇAS — termos lidos e gravados (2026-12-03)

`licencas.py` lê a **página de termos** de cada fonte do
registro e a **edição em dado aberto** da mesma informação, e
grava o veredito **no `fontes.json`** (campos `termos` e
`dados_abertos` por fonte, aditivos) + o relatório legível em
**`licencas.md`**. Veredito só do que foi lido e citado
(citação verbatim conferida ao vivo, o portão de sempre):
licença aberta explícita (PDL/termos padrão do governo/CC,
nomeados no texto) · termos lidos · termos restringem ·
**NÃO DIZ de licença** (sem página legível ou página que não
declara — nunca inferido do silêncio). A licença do canal
aberto é da edição aberta e **não funde** com o veredito dos
termos do site. Resultado da 1ª varredura (11 fontes):
**7 licenças abertas explícitas** （公共データ利用規約
adotada nos termos de Digital, MIC ×2, ISA, MHLW, CFA e
gov-online) · **2 termos lidos** (J-LIS; JPS — que declara
転載フリー） · **1 termos restringem** (Gyoda: o site proíbe
expressamente o uso/reprodução sem autorização — e o mesmo
município publica dado aberto sob PDL no portal de Saitama,
os dois fatos gravados sem fundir) · **1 NÃO DIZ** (NPA: o
rodapé com os termos é montado por script e não foi legível
nesta varredura). A varredura é repetível — roda no workflow
da família e de novo quando uma fonte nova entrar.

## Integração

- `dados/empacotador.py`: `de_procedimentos` lê
  `procedimentos/fatos.json` — fato provado entra como categoria
  `procedimento`; NÃO DIZ entra como categoria `nao_diz`
  (a semântica de sempre do dataset). Fato sem citação é excluído
  e contado. Desde a onda nacional, `fatos.json` é a **união**
  das ondas (Gyoda + nacional) mantida pelo leitor; a onda
  nacional tem também os arquivos próprios
  (`fatos-nacionais.json`, `estacionados-nacionais.json`).
- `dados/validade.py`: janela de 365d + o marco fiscal de 1º de
  abril para a categoria.
- Painel e genealogia absorvem por serem genéricos (conferido:
  categorias são lidas dos arquivos, sem lista fechada nova).
- O workflow da família (`procedimentos.yml`) instala as
  ferramentas do olho de papel (poppler + tesseract `jpn`) e
  roda os testes do `papel/` antes da coleta — a corrida é a
  prova viva da integração.

## Limites declarados

- A leitura é **HTML em texto + PDF pelo olho de papel**;
  PDF sem texto legível (nem embutido nem OCR) continua
  estacionado, agora com motivo `PAPEL_SEM_TEXTO`.
- ~~O teste cobre **um** distrito de coleta como amostra; os
  outros 14 aguardam a palavra do Fabricio~~ — resolvido em
  2026-12-04: a onda Gyoda completa leu os **15 distritos**
  (ver a seção própria no fim deste README).
- ~~O leitor v1 decodifica **UTF-8**~~ — resolvido em
  2026-12-03: decodificação por charset construída e testada
  (ver a seção do olho de papel).
- O portal **gov-online** segue registrado mas não foi usado
  nesta onda: as páginas dos órgãos primários cobriram todos os
  temas com citação direta (gov-online é divulgação; a regra da
  família é citar a fonte primária quando ela existe).
- A varredura de licenças cobre os links das páginas da
  própria fonte + o canal aberto declarado no registro; o
  portal nacional **DATA GO JP** não respondeu desta rede em
  2026-12-03 — a ligação fonte a fonte com ele fica pra
  próxima rodada da varredura (declarado também no
  `licencas.md`).

## A ONDA DE TÓQUIO — metrópole + 23 bairros (2026-12-03)

Ordem do Fabricio ("Leia a de Tóquio então — você não, os
robôs"): a primeira cidade lida pelo molde `leitor/cidades.py`
em produção, e a primeira em DUAS CAMADAS, porque Tóquio não
é uma prefeitura só. O robô da onda é
`procedimentos/coleta_toquio.py`; o workflow é
`.github/workflows/procedimentos-toquio.yml` (mesmo grupo de
concorrência da família — `fatos.json` é compartilhado).

- **Camada metropolitana** (`camada: "metropolitana"`,
  `cidade: "東京都"`): o que o governo metropolitano decide —
  impostos (nos 23 bairros, o 固定資産税 é cobrado pela
  東京都主税局， NÃO pelo bairro: fato provado com citação da
  página oficial da 主税局） e habitação metropolitana
  （都営住宅： seleção regular 4× por ano + seleção mensal).
  O tema **água** ficou ESTACIONADO por desenho
  (`FONTE_INACESSIVEL`): o site da 東京都水道局 desconectou de
  todas as tentativas desta rede — fonte registrada, nenhum
  fato inventado; fica pra segunda onda.
- **Camada dos 23 bairros** (`camada: "bairro"`, bairro
  nomeado em `cidade`): mudança （転入・転居・転出 na prática
  de cada balcão), lixo e o balcão local do My Number, lidos
  das páginas oficiais de cada 区 pelo molde de cidades, com
  orçamento declarado de 8 páginas por bairro.
- **Fontes**: 27 registradas em `fontes-toquio.json`
  (4 metropolitanas + 23 bairros), licenças varridas por
  `licencas_toquio.py` no mesmo padrão da família
  (`licencas-toquio.md`): 11 termos lidos, 10 termos que
  restringem, 6 NÃO DIZ de licença, nenhuma licença aberta
  explícita — silêncio nunca vira inferência.
- **Cobertura da 1ª corrida** (`resumo-toquio.json`):
  **196 fatos** (174 provados + 22 NÃO DIZ) — metrópole 4;
  bairros: mudança 105 (83 provados + 22 NÃO DIZ, a taxa do
  転入 que quase nenhum bairro publica), lixo 39, My Number
  48. **7 bairros completos** (Chiyoda, Minato, Shinjuku,
  Taito, Sumida, Kita, Arakawa), **16 parciais**, **nenhum
  estacionado por inteiro**. 19 estacionados: 17 de detalhe
  de lixo (`TABELA_SEM_FRASE` — o calendário por 町/番地 é
  tabela ou guia por material, sem frase única citável) e os
  2 da água.
- **A sonda** (`sonda-toquio.json`): **120 perguntas** — 72
  diretas, 22 armadilhas de NÃO DIZ e 26 armadilhas-mestras:
  23× nacional × bairro (o 転出 online nacional NÃO dispensa
  o 転入 presencial no balcão do bairro), pares de bairros
  com separação de lixo provadamente diferente (a regra do
  vizinho não vale) e a do 固定資産税 metropolitano.
- **Prova dos portões**: na 1ª corrida, Kita-ku estacionou
  INTEIRO com `FONTE_NAO_OFICIAL` — o registro trazia o
  domínio errado (`city.kita.tokyo.jp`; o certo é
  `city.kita.lg.jp`) e o portão barrou os 9 itens em vez de
  ler fonte não registrada. Registro corrigido, o bairro
  leu completo na corrida seguinte.
- **Gravação resiliente**: `fatos.json` é reescrito por duas
  frentes (família e Tóquio); quando a main anda durante a
  corrida, o passo de gravação reaplica as saídas da onda
  sobre a árvore mais nova e refaz a união — sem rebase
  (rebase conflita no arquivo compartilhado; provado em
  corrida real em 2026-12-03).
- **Segunda onda (declarada)**: o tema água (quando a fonte
  responder); o detalhe de lixo por 町/番地 dos 16 bairros
  parciais (tabelas e PDFs — papel e, onde nem ele ler,
  estacionado com motivo); e a profundidade por bairro no
  padrão de Gyoda.

## A ONDA GYODA COMPLETA — os 15 distritos (2026-12-04)

Palavra do Fabricio ("Pode começar a Gyoda completa",
2026-12-04): o plano de Gyoda ganhou os 14 itens que faltavam
e a família passa a ter o calendário de coleta dos **15
distritos de Gyoda — 15/15**, cada um com os 6 fluxos (queimável,
não-queimável, volumoso, perigoso, recursos latas/vidros,
recursos papel/tecido) da tabela distrital oficial
令和8年度 (`r8chikubetsu.pdf`, 42 páginas, texto embutido —
olho de papel, `TETO_OLHO = 0` como sempre).

- **Números da corrida** (workflow `procedimentos.yml`, run
  47236816416, verde): Gyoda vai de 31 para **45 fatos — 40
  provados + os mesmos 5 NÃO DIZ** do piloto (as taxas e a
  consequência de atraso que a cidade não declara; nada foi
  chutado); a família vai de 280 para **294 fatos**; **zero
  estacionados novos** — o PDF inteiro leu por texto embutido.
- **O molde é o do piloto**: um fato por distrito
  (`calendario_distrito_<distrito>`), citando verbatim a linha
  de abertura da tabela do distrito — a mesma forma do fato de
  一本町. Nos distritos com linhas por bairro, o valor declara
  que é o regime da linha de abertura e que a tabela traz
  exceções pontuais por bairro; nos distritos de linha única
  （全地区）, a tabela vale pro distrito inteiro.
- **Os 15**: 忍 · 行田 · 佐間 · 持田 · 星河 · 長野 · 荒木 ·
  須加 · 北河原 · 埼玉 · 星宮 · 太井 · 下忍 · 太田 · 南河原.
  O 行田 já estava coberto (fato de 一本町 em PDF + o
  `dias_coleta` da página-resumo em HTML); os outros 14
  entraram nesta onda.
- **Nota de procedência （南河原）**: a linha de dias de
  南河原 é **idêntica** à de 星宮 na tabela oficial — os dois
  distritos têm exatamente o mesmo regime. A citação é a
  mesma frase verbatim (presente nas duas tabelas: pág. 3,
  星宮； pág. 4, 南河原） e o `metodo_leitura` grava a primeira
  ocorrência (pág. 3) nos dois fatos; a atribuição por
  distrito foi conferida na leitura em modo layout da tabela.
- **A divergência de 一本町 segue intocada**: PDF diz latas/
  vidros na 1ª segunda; o resumo em HTML dizia 1ª e 3ª — os
  dois fatos continuam de pé, sem fundir (ver a seção do olho
  de papel acima).
