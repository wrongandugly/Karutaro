# Fontes legais de preço de cartas colecionáveis (Pokémon / One Piece) — Japão e mundo

Pesquisa feita em 2026-12-12, só leitura de termos/documentação pública. Nenhuma conta criada, nenhum scraping executado.
Pergunta do Fabricio: "Mas não tem nenhum lugar no mundo que podemos ver os valores, ou no Japão mesmo?"

Legenda: **PROVADO** = lido na fonte oficial hoje · **PROVÁVEL** = fonte secundária consistente/inferência rotulada · **NÃO DIZ** = a fonte pública não afirma.
Vereditos: **USAR** · **USAR COM CONDIÇÃO** · **REFERÊNCIA MANUAL** · **NEGOCIAR** · **NUNCA**

## Resumo

- **Preço japonês em JPY, grátis e licenciado, não existe** (PROVADO por ausência em todas as fontes lidas). Preço JP de verdade mora em SNKRDUNK/Mercari/Yahoo Auctions, e as três proíbem scraping por escrito, sem API pública de preço.
- **Único feed de preço legal ¥0 no Japão: API da Rakuten** (preço+foto+link), com armadilha: bloco isolado, só links Rakuten na parte que usa a API, sem virar histórico republicável.
- **Preço de carta JP com licença comercial escrita existe pago e estrangeiro**: JustTCG US$19/mês (Pokémon Japan + One Piece EN) e PokeTrace US$19,99/mês (Pokémon JP + PSA). Mas é preço de importação EUA/Europa, não preço doméstico JP — exemplo provado: Blastoise AR 081/078 ~US$26–38 no TCGplayer (início de dez/2026) contra ¥1.380 em loja japonesa em 11/12/2026. Rotular mercado/moeda/data sempre.
- **One Piece japonês é o buraco maior**: nenhuma fonte barata cobre com licença clara. Cardmarket cobre JP mas exige acordo escrito; PriceCharting separa JP mas exibição exige licença negociada.
- **Foto/arte não vem com licença de preço** em nenhuma fonte. Arte é de Nintendo/Creatures/GAME FREAK/Bandai e ilustrador.

---

## Japão

### SNKRDUNK — Veredito: REFERÊNCIA MANUAL (link); NUNCA raspar
Sem API pública encontrada; Creator Program é para criador, não feed de preço. Scraping proibido expresso, Art. 7º-13 dos termos:
> 「クローリング、スクレイピング又はこれらと類似する手段により本サービスにアクセスし」
> Fonte: https://snkrdunk.com/terms (consultado 2026-12-12)
Uso comercial sem consentimento prévio proibido (Art. 7º-6). APIs de terceiros que vendem dado SNKRDUNK raspam contra os termos — não legaliza.

### Mercari — Veredito: USAR COM CONDIÇÃO (Ambassador, link manual com PR); NUNCA raspar
Sem API pública para terceiros. Mercari Ambassador é o afiliado oficial, gratuito, link de qualquer produto com PR obrigatório. Scraping/uso comercial externo sem permissão escrita proibido nas Guidelines:
> 「弊社が提供するインターフェイスとは別の手法を用いてサービスにアクセスすること」
> Fonte: https://help.jp.mercari.com/guide/articles/258/ (consultado 2026-12-12)
Ambassador: https://jp-news.mercari.com/info/35061

### Rakuten Ichiba (API) — Veredito: USAR COM CONDIÇÃO (bloco isolado)
API oficial Rakuten Web Service (Ichiba Item Search, Ranking, Price Navi) com suporte a afiliado; "Product Information" inclui nome, loja, URL, imagem e preço (PROVADO). Armadilhas provadas nos termos: na parte do app que usa a API, só links para sites Rakuten (Art. 8º-4); proibido ganhar pela API fora do Rakuten Affiliate e usar outro afiliado no mesmo produto (Art. 10º-4/5); proibido armazenar onde muitos compartilhem (Art. 10º-9) — banco histórico público de preços = risco.
> Fonte: http://webservice.rakuten.co.jp/guide/rule (consultado 2026-12-12)
Gesto: conta Rakuten + registro de desenvolvedor + App ID. Custo ¥0 provável (termos reservam cobrança futura).

### Suruga-ya （駿河屋） — Veredito: USAR (afiliado próprio)
Afiliado oficial gratuito, sem審査 de entrada; banner e imagem de produto fornecidos para colar; トレーディングカード 3,0%, cookie 14 dias (PROVADO):
> 「当サイトのバナー広告や商品画像等を貼ってください」
> Fonte: https://www.suruga-ya.jp/affiliate.html (consultado 2026-12-12)
Sem feed de preço: preço anotado à mão com data. Marketplace fora do programa.

### Yahoo! Shopping / Yahoo! Auctions — Veredito: REFERÊNCIA MANUAL / confirmar afiliado logado
API pública de busca para desenvolvedor geral não confirmada vigente (NÃO DIZ); afiliado via ValueCommerce (agora NAINS AFFILIATE, renomeado 25/11/2026) PROVÁVEL. Scraping proibido expresso na busca Yahoo:
> 「クロールやスクレイピングといった機械的に情報収集を行う行為…は禁止」
> Fonte: https://support.yahoo-net.jp/PccSearch/s/article/H000015794 (consultado 2026-12-12; é da busca, não do Shopping)

### Card Rush / Hareruya2 / Mandarake — Veredito: NEGOCIAR (sem programa público)
Card Rush: sem API/afiliado público; comparador diz tê-la excluído por falta de contrato de afiliado → contrato negociável PROVÁVEL. Hareruya: termos proíbem copiar conteúdo para outro site e転載 sem autorização (PROVADO):
> 「私達のメール・ホームページの内容の無断転載及び再配布」
> Fonte: https://www.hareruyamtg.com/ja/user_data/rules (consultado 2026-12-12)
Mandarake: nenhum termo/afiliado localizado — NÃO DIZ total, não é permissão.

### Redes de afiliado JP — Veredito: USAR (link/widget, sem feed de preço)
- **A8.net**: lojas de carta participam (ex. 遊々亭 com links a8cv, PROVADO o uso; catálogo só logado). PR obrigatório pela política A8.
- **Moshimo （もしも）**: loja deトレカ Varicaide provada (5% nova compra); かんたんリンク Amazon+Rakuten+Yahoo PROVÁVEL.
- **Amazon Associates JP**: preço/estoque só via link servido pela Amazon ou Creators API; preço digitado à mão proibido; cache máx. 24h (PROVADO, política oficial JP).
- **Rakuten Affiliate**: HTML gerado sem改変, preço com imposto (PROVADO).
- **Selo PR (景品表示法, stealth marketing desde 1º/out/2023)**: quem responde legalmente é o anunciante, mas as ASPs repassam; A8 pede PR de todos, visível. Regra da casa: PR no topo da página + junto de cada bloco de preço/link.
> Fonte: https://www.caa.go.jp/policies/policy/representation/fair_labeling/stealth_marketing (consultado 2026-12-12)

---

## Mundo

### TCGplayer — Veredito: NUNCA (fechada para novos)
> "We are no longer granting new API access at this time."
> Fonte: https://docs.tcgplayer.com/docs/getting-started (consultado 2026-12-12)
Termos antigos proíbem combinar preço TCGplayer com outra fonte e obter preço via terceiro coletor — risco residual para APIs de terceiros que repassam TCGplayer puro.

### PriceCharting — Veredito: NEGOCIAR (melhor graded/PSA)
> "The API and CSV data are licensed for internal use only."
> Fonte: https://www.pricecharting.com/price-guide (consultado 2026-12-12)
Exibir exige licença comercial + permissão escrita; API US$49/mês (Legendary) é só uso interno; valor da licença NÃO DIZ. Pokémon JP provado; grades 1–10, PSA 10 etc. Sem histórico na API. Ao cancelar, purgar dados.

### eBay — Veredito: só vitrine de anúncio; NUNCA como "preço de mercado"
Buy APIs de produção são para parceiros aprovados, sem garantia; Marketplace Insights (vendido) é limited release; acordo proíbe modelar preço com conteúdo eBay:
> "suggest or model prices for items listed on eBay Site" (proibido)
> Fonte: https://developer.ebay.com/join/api-license-agreement (consultado 2026-12-12)
Sem marketplace JP na tabela Buy API.

### Cardmarket (Europa) — Veredito: NEGOCIAR (cobre Pokémon JP e One Piece JP)
> "The presentation of the trading cards and their respective prices require our prior written agreement."
> Fonte: https://www.cardmarket.com/en/WoW/Policies/GeneralTermsAndConditions (consultado 2026-12-12)
Preço EUR, ofertas por condição/idioma. Separação JP desde 2023 PROVÁVEL (fonte secundária).

### pokemontcg.io — Veredito: NUNCA (morta para projeto novo)
> "The Pokémon TCG API is deprecated. New account registrations are no longer available."
> Fonte: https://dev.pokemontcg.io/ (consultado 2026-12-12)
Chaves existentes até 1º/3/2027. Catálogo ocidental, sem JP listado.

### JustTCG — Veredito: USAR COM CONDIÇÃO (pago, US$19/mês) — melhor custo multi-jogo
> "Every paid plan carries a commercial license written into our Terms."
> Fonte: https://www.justtcg.com/ (consultado 2026-12-12)
Pokémon Japan sim (30k+); One Piece só inglês. Condição NM–DMG; graded em beta. Sem foto. Free é não-comercial.

### PokeTrace — Veredito: USAR COM CONDIÇÃO (pago, US$19,99/mês) — melhor Pokémon JP + PSA barato
> "Paid plans permit commercial use only of PokeTrace's analytical pricing data"
> Fonte: https://poketrace.com/pricing (consultado 2026-12-12)
Só Pokémon; JP sim; graded 15 empresas no Pro; histórico 1 ano. Free não-comercial.

### Outras pagas
- **TCG API (tcgapi.dev)**: comercial só Pro US$49,99/mês; Pokémon JP sim, One Piece JP NÃO DIZ.
- **PokemonPriceTracker**: comercial só Business US$99/mês.
- **Scrydex** (sucessor pokemontcg.io): US$29/mês, JP com preço em JPY — PROVÁVEL via comparadores, confirmar termo oficial antes de pagar.

### Datasets/APIs grátis
- **TCGdex (tcgdex.dev)** — Veredito: USAR COM CONDIÇÃO (catálogo JP grátis; preço com ressalva). Japonês entre 10+ idiomas, sem chave, banco MIT:
> "The Database is licensed under the MIT License"
> Fonte: https://github.com/tcgdex/cards-database/blob/master/README.md (consultado 2026-12-12)
Preço embutido Cardmarket EUR + TCGplayer USD, sem JPY, sem graded; licença do preço embutido NÃO DIZ (MIT é do banco, não da fonte do preço nem da arte).
- **optcgapi (One Piece)**: grátis, mas só inglês; licença comercial NÃO DIZ.
- **apitcg**: free 1.000 req/mês; JP NÃO DIZ; licença comercial NÃO DIZ.
- **Limitless TCG**: sem API/licença pública — não coletar.
- **Bulbapedia**: CC BY-NC-SA — não-comercial, incompatível com monetização.
- **Serebii**: sem licença pública; reuso sem permissão = risco.

---

## Recomendação ordenada para a sala de cartas

1. **Ligar primeiro (¥0)**: TCGdex para catálogo/identificação JP + preço EUR/USD rotulado como mercado estrangeiro; Rakuten API como bloco isolado "preço Rakuten agora + link afiliado PR"; afiliados Suruga-ya e Mercari Ambassador para link+foto curados à mão com preço anotado e datado (camada SEGUNDO A FONTE).
2. **Quando houver receita ou decisão de pagar ~US$19/mês**: JustTCG (Pokémon JP + One Piece EN) ou PokeTrace (Pokémon JP + PSA). Gesto: conta + chave + cartão. Guardar termos datados do fornecedor.
3. **Negociar quando a sala tiver audiência**: PriceCharting (graded JP), Cardmarket (One Piece JP), Card Rush/Hareruya2/SNKRDUNK (parceria direta). Audiência primeiro, verificação como fosso — lição SNKRDUNK.
4. **Nunca tocar**: scraping de SNKRDUNK/Mercari/Yahoo/TCGplayer/Cardmarket/eBay; API de terceiro que raspa; pokemontcg.io; preço digitado à mão em link Amazon; foto de carta de loja/publisher como se fosse licenciada.

## Buracos honestos (NÃO DIZ)
- Preço JP em JPY grátis e licenciado: não encontrado.
- One Piece JP com licença comercial barata: não encontrado.
- Direito de exibir imagem da carta JP em site monetizado: nenhuma fonte concede.
- Catálogo/taxas A8 e NAINS, vigência do afiliado Yahoo Auctions: só logado, exige conta do dono.
- Licença comercial de optcgapi/apitcg e termo oficial da Scrydex: não lidos na primária.
