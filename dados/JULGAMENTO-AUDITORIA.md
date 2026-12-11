# Julgamento das pendências da auditoria de qualidade — 2026-12-11

Decisões sobre os itens de julgamento de
`dados/AUDITORIA-QUALIDADE.md` (+ o item de fontes da
auditoria comercial), com amostragem real sobre a montagem
local do empacotador em origin/main (mesma que a frota
roda; nenhum fato do cofre é publicado aqui — só contagens,
classes e hosts). Base da montagem: **6.798 linhas**
(auditoria: 6.797; +1 líquido desde então).

## 1. Fatos repetidos com URLs distintas — NÃO é corroboração

Censo: **178 grupos** (auditoria: 177), 873 linhas nos
grupos, **695 linhas extras** além da primeira de cada fato.
Amostra determinística de 20 grupos (passo uniforme sobre
hash do fato) + classificação do censo inteiro por feições
mecânicas (categoria, host igual/distinto, citação
igual/distinta, tamanho do grupo):

| classe | grupos | linhas | extras | leitura |
|---|---|---|---|---|
| A nome colado em massa (>10 URLs) | 10 | 411 | 401 | erro de atribuição |
| B NÃO DIZ, mesmo host | 54 | 152 | 98 | duplicado real |
| C NÃO DIZ, hosts distintos | 86 | 234 | 148 | cobertura de ausência |
| D veredito, mesmo host | 9 | 21 | 12 | duplicado real |
| E veredito, hosts distintos, citações distintas | 18 | 53 | 35 | **corroboração real** |
| F veredito, hosts distintos, mesma citação | 1 | 2 | 1 | cópia/espelho provável |

Amostra de 20: C×9, B×7, E×2, D×1, A×1 — bate com o censo.

**A classe A é o achado.** Um único nome de lugar estava
gravado em **95 URLs** (94 páginas do portal regional de
michi-no-eki do tipo `map_single.php?...single_name=N`,
cada uma de uma estação diferente, + 1 o site próprio):
380 linhas atribuindo páginas de outras estações àquele
lugar. Outro "lugar" era o título do portal de busca de
estações (13 URLs, 52 linhas, tudo NÃO DIZ). Juntos são
58% dos extras. Vender repetido como corroboração seria
falso: corroboração real é só a classe E (18 grupos).

**Regra de decisão (escrita):**
- E = corroboração: conta 1 fato único, N fontes.
- B/D = duplicado real: conta 1; na contagem de únicos,
  vale a linha mais recente (empate: citação maior).
- C = ausência conferida em N fontes: conta 1 fato único,
  N conferências — força de cobertura, não fato novo.
- F = 1 fonte até provar independência das citações.
- A = quarentena: nome em ≥20 URLs distintas nas
  categorias de lugar sai inteiro, contado e listado,
  esperando releitura (o nome certo não se inventa).
  Limiar: o máximo legítimo observado é 8 URLs/lugar;
  procedimento/preço fora da conta (órgão/cidade repetem
  legitimamente). **Implementado** no empacotador
  (`quarentena_nome_em_massa`, 380 linhas fora) +
  `nome_lixo` ganhou título-de-página
  （検索サイト/ポータルサイト/公式サイト/ホームページ/
  検索結果/サイト一覧/公式マガジン) e genérico (`道の駅`
  sozinho): quarentena de nome-lixo 116 → 276 linhas.
- As linhas B–F **ficam** no dataset (são procedência),
  mas a contagem vendável é fato único
  (lugar, tópico, resposta normalizada sem o sufixo
  "(ver citação)") — nunca os extras. Métrica de fatos
  únicos nas métricas/painel: desenhada, não implementada
  (mexe no painel; receita separada).

Pós-regra: repetidos caem pra **150 grupos / 232 extras**.

## 2. Citações curtíssimas (<5 caracteres)

Censo: **43** (auditoria: 42). Amostra de 20 + censo por
token/tópico:

- **Curtas mas suficientes no significado (36):**
  年中無休 ×18 e 無休 ×6 ("sem folga / aberto o ano todo"
  → NÃO FECHOU), 温泉施設 ×9 ("instalação de onsen" →
  TEM onsen), ペット可 ×2 ("pets permitidos" → PODE),
  芋煮広場 ×1 (o nome é a especialidade). Fracas como
  prova isolada (sem sujeito na frase), mas o significado
  sustenta o veredito.
- **Insuficientes (7):** 調整中 ×2 ("em ajuste" não prova
  NÃO FECHOU), 営業時間 ×2 e 定休日 ×1 (título de seção),
  お風呂 ×1 ("banho" ≠ onsen), × ×1 (símbolo sem
  cabeçalho da tabela).

**Regra implementada:** citação <5 só fica nos pares
(citação, tópico) julgados suficientes
(`CITACOES_CURTAS_SUFICIENTES` no empacotador); o resto
sai contado (`citacao_curta_insuficiente`), esperando
releitura com trecho maior — mesmo destino do veredito
sem citação. Token novo <5 cai fora até ser julgado.
Efeito: 8 linhas fora (as 7 insuficientes + a da
especialidade, token fora da whitelist), 33 ficam
(2 saíram antes nas quarentinas de nome).

## 3. Fonte não-oficial rotulada "oficial" — confirmado e re-rotulado

Causa provada no código: o empacotador carimbava
`site oficial ({host})` em qualquer URL lida. Censo por
host sobre a montagem:

- **Camada 1 — plataforma inequívoca (256 linhas):**
  Wikipedia 71, Tabelog 40, X 35, Instagram 32, note 18,
  blogs de plataforma (fc2/blogspot/blog.jp/ameblo/
  wixsite/jimdofree/host com "blog") ~35, YouTube 4 etc.
- **Camada 2 — terceiro editorial/OTA/especializado
  (176 linhas):** jornal (tsplus.asahi.co.jp 48,
  kahoku.news 7), Jalan 22 (preço já rotulado com o nome
  da fonte, honesto), portais de pernoite no carro
  (shachuhaku-note/fxtec ~52), agregadores (bus-trip,
  tabirai, camp-go, michikeru) ~40, LINE 7.

Bate com o "≥369" da auditoria comercial (camadas 1+2 =
432 linhas; 410 rotuladas "site oficial").

**Regra implementada (mecânica e segura):** host conhecido
da lista `HOSTS_SEGUNDO_A_FONTE` (ou "blog" no host) →
fonte vira `segundo a fonte ({host})`, o NÃO DIZ passa a
dizer "a fonte consultada não diz", o fato **fica** no
dataset com rótulo honesto, e gerador/treino **não** usam
a linha nos gabaritos "segundo a fonte oficial" (portão
contado nos resumos; defesa em profundidade por host,
mesmo em dataset antigo). Conta oficial em rede social
também rebaixa: pode ser da casa, mas "site oficial" é
falso e a oficialidade não foi verificada — rebaixar é o
lado seguro. Efeito: **386 linhas re-rotuladas** (pós-
quarentinas); gerador ignora 408 (inclui os 22 preços
Jalan).

**Não implementado — decisão de produto:** portais de
michi-no-eki/MLIT, associações de turismo e prefeituras
também são "segundo a fonte" pela regra da casa de
2026-12-07 (OFICIAL = página da própria casa), mas são a
espinha do banco: `.go.jp` 1.446 linhas, `.lg.jp` 425,
hosts com michinoeki/michi-no-eki ~1.398 (método
grosseiro: inclui site próprio de estação), hosts com
kanko/tourism/tabi/travel 476. Rebaixar isso muda a
premissa "fonte oficial" do benchmark inteiro — é
decisão do Fabricio sobre a definição vendida de
"oficial", não conserto mecânico.

## 4. Outras pendências decididas

- **Conflito veredito × NÃO DIZ (achado novo):** 43 pares
  (lugar, tópico) com respostas distintas; 39 são veredito
  afirmado numa fonte × NÃO DIZ em outra. A pergunta do
  benchmark é genérica, então esse NÃO DIZ brigaria com o
  veredito existente. **Implementado:** gerador e treino
  excluem (contado) o NÃO DIZ cujo (lugar, tópico) tem
  veredito afirmado — 40 linhas fora da prova/treino.
- **Conflitos afirmação × afirmação: 4.** Dois são só
  sufixo ("PODE" × "PODE (ver citação)", formatos de
  banhos × facts — normalizar na contagem de únicos, não
  no fato canônico), um é condição perdida
  ("PODE" × "PODE COM CONDIÇÃO", mesmo host), um é
  PODE × NÃO PODE no mesmo portal de pernoite (camada
  SEGUNDO A FONTE, já fora da prova; releitura pendente).
- **NÃO DIZ 56% (item 1 da auditoria):** pós-regras,
  3.492/6.250 = **55,9%**. Recomendação: manter a
  proporção e vender a leitura (é a assinatura); parte do
  NÃO DIZ era ruído de atribuição e já saiu. Rebalancear
  é decisão de coleta do Fabricio.
- **Política local fina (item 4):** confirmado e pior —
  345 → **267 linhas** no dataset (75 eram atribuição
  errada em massa), pool da prova 250 pra alvo de 120
  (margem 2,1×). A próxima leva pede coleta nova de
  política, como a auditoria dizia.

## Efeito total das regras implementadas

6.798 → **6.250 linhas** (−548: nome-lixo novo 160,
nome em massa 380, citação curta 8); 386 re-rotuladas
SEGUNDO A FONTE sem sair do dataset. Benchmark continua
**300/300 sem falta** em todas as categorias. Suítes de
`dados/` verdes (testes novos em `teste_dados.py`).
Fonte de origem intocada: tudo é quarentena/rótulo na
montagem, reversível por regra.

## Provado × provável

- **Provado:** censo e amostra acima sobre a montagem
  local; causa do rótulo "oficial" no código; nome em
  94 URLs de portal com `single_name` distinto; efeito
  das regras e suítes verdes.
- **Provável:** que as 94 páginas sejam mesmo de estações
  diferentes (o parâmetro muda por página e as citações
  diferem; o nome certo de cada uma só a releitura diz);
  contagens da camada 3 (host contém palavra ≠ natureza
  da fonte); classe F ser cópia (mesma citação, hosts
  distintos — independência não provada).

## Receita pendente (robô, sem julgamento novo)

1. Releitura das URLs quarentenadas (massa + título de
   página) gravando o nome certo de cada página.
2. Releitura das 8 citações curtas excluídas com trecho
   maior; idem o conflito PODE × NÃO PODE do portal de
   pernoite.
3. Métrica de fatos únicos (lugar, tópico, resposta
   normalizada) em metricas/painel.
4. Decisão do Fabricio: definição de "oficial" pra
   camada 3 (portal/associação/prefeitura).
