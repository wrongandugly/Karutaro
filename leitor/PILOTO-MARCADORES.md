# PILOTO DE MARCADORES — くるま旅 e ペット同伴可 viram regra?

**Rodada:** 2026-12-03, em sombra. O plano e o portão foram
commitados ANTES da varredura
(`leitor/plano-piloto-marcadores.json`): por marcador,
PASSA só com **precisão de 100% na amostra verificada**
(toda ocorrência aceita conferida à mão no contexto; um
falso positivo aceito reprova) **e** a cadeia de citação
completa conferindo verbatim ao vivo. Nada em produção
mudou: `hunter.py` e as ondas intocados, nenhum fato
alterado — este piloto mede regras, não as aplica.
A conta inteira está em
`leitor/relatorio-piloto-marcadores.json`; as conferências
manuais, em `leitor/verificacoes-piloto-marcadores.json`.

## O que a frase do programa garante (a descoberta prévia)

くるま旅 é o programa da **一般社団法人日本RV協会 (JRVA)**,
site oficial kurumatabi.com. A cadeia de citação proposta
tem dois elos, os dois verbatim do site oficial:

1. **A página da estação / a lista** afirma que ESTA
   estação tem a instalação (o elo do fato);
2. **A regra do programa** (banner oficial de
   kurumatabi.com): 「くるま旅施設は、車中泊可能な駐車場です。
   キャンプ行為はできません。マナーを守ってご利用ください。」

Ser くるま旅施設 registrada (ou RVパーク certificada, o
nível com 8 condições JRVA) significa, **pela definição do
próprio programa**, ser um estacionamento onde é possível
dormir no carro — na área da instalação (tipicamente paga
e delimitada; **não** é o estacionamento geral da
estação). Ressalva do próprio programa, que o fato precisa
carregar: 「休業中のくるま旅施設がございます」 — há
instalações suspensas; o programa manda confirmar antes
de usar. O fato que a regra produz é, portanto,
**"membro do programa くるま旅 (JRVA)"**, nunca um PODE
seco.

## O método

- **Corpus A (o repo):** as citações guardadas das **549
  fichas** (`diretorio/wave-*.json`) e das **211 entregas**
  do olho (`results-*.json`) — tudo que a frota já leu.
- **Corpus B (fresco):** **64 estações** de 8 províncias
  (Hokkaido, Aomori, Akita, Iwate, Miyagi, Gunma, Tochigi,
  Ibaraki — a piscina conversível: car_sleep ou pet em
  NÃO DIZ), **322 páginas** da camada oficial buscadas ao
  vivo (teto de 8 por estação; 16 falhas de busca).
- **K1 (população):** as 549 estações casadas contra a
  **lista oficial do programa** buscada ao vivo (782
  linhas de instalação extraídas).
- **302 ocorrências** dos dois marcadores no total; TODAS
  as aceitas e TODOS os casamentos foram verificados à
  mão, um a um, no contexto.

## Vereditos por marcador

### K1 — a lista oficial: v1 e v2 NÃO PASSAM; v3 PASSA

A regra foi medida em três versões (a v1 é a do plano; v2
e v3 são os refinamentos que a verificação forçou — os
números das três ficam):

| versão | aceitas | conferem | falsos | precisão | portão |
|---|---|---|---|---|---|
| v1 nome+município | 14 | 6 | **8** | 42,9% | **NÃO PASSA** |
| v2 − konbini, desambigua | 11 | 7 | **4** | 63,6% | **NÃO PASSA** |
| v3 só a forma `道の駅<nome>` | 6 | 6 | 0 | **100%** | **PASSA** |

Os falsos positivos da v1 são de duas classes, todos
instalações de TERCEIROS que compartilham o nome do lugar:

- **Estacionamento de loja de conveniência** （コンビニ
  RVパーク ローソン): とみうら （富浦インター店), 三本木
  （大崎三本木店), ちちぶ （秩父下寺尾店), みなの
  （秩父皆野北店） — a v2 os elimina com a guarda de tipo;
- **Instalação nomeada pela LOCALIDADE, não pela
  estação:** はしかみ (o "RVパークみちのくはしかみ" é o
  pátio de uma oficina de funilaria, 道仏字笹畑53-15; a
  estação fica em 耳ヶ吠3-3), おだいとう (fazenda a
  ~4,4 km da estação), しもつま (o complexo de onsen
  ビアスパーク, vizinho distinto da estação), おながわ
  (operado pela 兼宮商店； a estação fica em outro
  endereço). Nome+município **não** distingue esses casos
  — a v2 também cai neles.

O número mais grave: das 187 estações em NÃO DIZ de
pernoite, a v1 "converteria" 5 — **as 5 eram falsas**
（はしかみ, とみうら, しもつま, 三本木, おながわ）. Promovida,
a regra frouxa só produziria PODE errado.

A **v3** aceita só a entrada que o próprio programa
nomeia **`道の駅<nome da estação>`** (a convenção dele pras
instalações DA estação), com município confirmando e
exatamente uma confirmada. As 6 aceitas, todas
verificadas: **ならは · 猪苗代 · 六合 · よしおか温泉 ·
尾瀬かたしな · しらぬか恋問館**. Ambíguos: 0.

**Cobertura honesta da v3:** ela converte **0 das 187**
do pool explícito de NÃO DIZ — as 6 já estavam resolvidas
(3 com car_sleep=sim; 3 de ondas de esquema rico, onde o
fato mora no campo `rv_park`: しらぬか e 猪苗代 já o
tinham; **ならは não tinha** — é o fato novo que a regra
entrega). O valor da v3 é o de uma **conferência
permanente de lista** (a lista muda; a regra re-casa a
cada rodada com precisão limpa), não o de uma enxurrada
de conversões.

### K2 — a frase na página da própria estação: NÃO PASSA

**Zero aceitas** em 302 ocorrências (A+B). Nas páginas
oficiais da amostra, nenhuma estação afirma ter a
instalação nas formas com guarda — a evidência do
programa mora nas páginas DO programa (a entrega do
QUERO 103 sozinha gerou 109 ocorrências, todas da
página-detalhe do kurumatabi.com que o olho leu), que é
o território da K1. Como regra de texto de página, a K2
não tem base medida: **NÃO PASSA** (sem aceitas, precisão
indefinida — o portão não promove no escuro).

### P — ペット同伴可 literal: NÃO PASSA

Ocorrências únicas aceitas: **2** — 1 confere, 1 é falsa
→ **50%**.

- **Confere:** さとみ (QUERO 329) — a página oficial de
  turismo de 常陸太田市 afirma sobre a loja da estação:
  「お店の中は、ペット同伴可！」 A citação carrega o
  escopo (o interior da loja).
- **Falso positivo:** 上ノ国もんじゅ (QUERO 124) — a
  frase 「ペット同伴OKの拠点を確認」 é texto genérico de
  instrução da página inicial do portal terceiro
  hokkaido-campingcar.jp ("confira as bases que aceitam
  pet"), não uma afirmação sobre a estação; o próprio
  portal manda o leitor pros RVパークs **próximos**.

E a cobertura: nas 53 estações da amostra com pet em
NÃO DIZ, o marcador converte **0** — o único caso genuíno
（さとみ） já estava resolvido pelo olho. O marcador é
real, mas raro demais e frágil demais de contexto em
prosa: com n=1 genuíno, nenhuma guarda nova se valida.
**NÃO PASSA** neste piloto; uma v2 com guardas de forma
de afirmação exigiria piloto novo com amostra maior.

## Os 4 casos originais, reclassificados

Os casos que motivaram este piloto (o "texto além do
olho" de Aomori) foram re-medidos:

- **174 虹の湖 · 175 わきのさわ · 188 いなかだて
  (くるま旅): FALSOS AMIGOS, confirmados.** A frase
  「くるま旅施設は、車中泊可能な駐車場です」 estava na
  **página de lista do kurumatabi.com**, alcançada por um
  link genérico de 照合資料 que o goodones.jp põe em toda
  página de estação. **Nenhuma das 3 está na lista
  oficial** (K1: fora nas três versões); o próprio
  goodones marca o campo como **未確認**; e a わきのさわ
  está com o prédio em grande parte suspenso, segundo o
  aviso da cidade de Mutsu. Se a leitura do piloto
  anterior tivesse virado fato, seriam 3 PODEs errados.
- **172 しちのへ (pet): não reproduzido.** Dentro do
  teto declarado de 8 páginas oficiais, o marcador não
  reapareceu na fatia fresca, e nenhuma citação guardada
  o traz. Fica como estava: NÃO DIZ.

E a frase-definição flutua pela web: no corpus A ela
aparece citada de um blog de車中泊 (com o aviso de
休業 colado) e da página de uma associação de turismo —
como marcador solto, ela dispararia em qualquer lugar.

## Recomendação (a promoção é decisão do Jarbas/Fabricio)

Promover **somente a K1-v3**, exatamente como
especificada em `leitor/marcadores_novos.py`
(`casar_lista_v3`): entrada nomeada `道の駅<nome>` +
município + exatamente uma confirmada, produzindo o fato
"membro do programa くるま旅 (JRVA)" com a cadeia de
duas citações (a entrada da lista + a definição do
programa, com a ressalva de休業 visível). K2 e P ficam
fora. Nenhum fato foi alterado por este piloto.

## Promoção — executada em 2026-12-07 (decisão do Fabricio)

A recomendação acima foi executada: **somente a K1-v3**
foi promovida. A regra oficial mora agora em
`leitor/marcadores.py` (`casar_lista_kurumatabi_v3` +
`fato_kurumatabi`, com a cadeia de duas citações e a
ressalva), coberta pela suíte de produção
(`leitor/teste_leitor.py`); o `casar_lista_v3` deste
instrumento **delega** pra ela — o piloto mede a mesma
regra que a produção usa, e a implementação como foi
medida fica guardada em `_casar_lista_v3_medida`, de
referência histórica. K2 e P seguem fora. Nenhum fato de
ficha foi alterado pela promoção: quem busca a lista ao
vivo e aplica o fato nas fichas é o passo seguinte.
