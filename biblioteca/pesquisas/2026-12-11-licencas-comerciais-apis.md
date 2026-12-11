# Repositórios e APIs livres pra uso comercial — pesquisa 2026-12-11

Veredito geral: dá pra montar a Againdex comercial quase toda a ¥0 com licença limpa.
Provado = lido na fonte oficial em 2026-12-11. Provável = fonte secundária consistente.
NÃO DIZ = termo não lido, não chutar.

## Hospedagem (sair do GitHub Pages)
- **GitHub Pages — SAIR.** Provado: "GitHub Pages is not intended for or allowed to be used as a free web-hosting service to run your online business, e-commerce site…" — docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- **Cloudflare Pages — USAR (testar primeiro).** Provado: "All plans come with unlimited sites, seats, requests, and bandwidth", Free "$0 forever", 500 builds/mês, 20.000 arquivos — cloudflare.com/products/pages + developers.cloudflare.com/pages/platform/limits. Comercial expresso: NÃO DIZ (sem proibição; provável permitido). Workers Free 100 mil req/dia.
- **Netlify — TESTAR plano B.** Provado: "Netlify's Free plan has no restriction on commercial use, so you can launch a product and charge for it" — netlify.com/solutions/web-applications. Limite: 300 créditos/mês grátis (apertado).
- **Vercel Hobby — IGNORAR grátis.** Provável forte: "Hobby teams are restricted to non-commercial personal use only." Pro pago.
- Render/Deno/Fly: termos NÃO DIZ nesta rodada; provável piores pra estático.

## Checkout
- **Paddle — 1ª opção MoR.** Provado: "Paddle operates as the Merchant of Record (MoR)", "5% + 50c per transaction" — paddle.com/paddle-101. Verificação pede pricing/terms/privacy/refund no site. Japão+indivíduo: provável, NÃO DIZ oficial.
- **Stripe JP — testar.** Provado: "3.6% per successful transaction for cards", +2% conversão, Konbini 3,6% mín ¥120 — stripe.com/en-jp/pricing. Não é MoR (imposto global é nosso). Sole proprietor JP: provável forte (support.stripe.com).
- **Lemon Squeezy — IGNORAR.** Provado: "no longer accepting new sign-ups and will shut down on March 31, 2027" — docs.lemonsqueezy.com/help

## Dados do Japão (comercial limpo)
- **e-Stat API — USAR.** Provado comercial: 「自由に利用できます。商用利用も可能です」(Governo Padrão 2.0/CC BY) — e-stat.go.jp/node/308. Crédito API obrigatório. Gesto: cadastro + application ID.
- **MLIT reinfolib — USAR, pedir chave já.** Provado PDL1.0: 「無償で利用することができます。提供情報については、自由に無償で利用できます」 — reinfolib.mlit.go.jp/help/termsOfUse. Gesto: solicitação + análise/aprovação. Exceção: mapa-base ZENRIN fora.
- **MLIT 国土数値情報 KSJ — portão por dataset.** Provado: mistura CC_BY_4.0 e 「非商用」 por dataset/ano/prefeitura. **P35 michi-no-eki é 非商用 e de 2019 — IGNORAR comercial.**
- **JMA — USAR retransmitindo.** Provado PDL1.0 comercial; retransmitir previsão como está não é 予報業務； previsão própria exige licença — jma.go.jp/jma/kishou/minkan/q_a_o.html
- **data.go.jp/prefeituras — portão por dataset** (CC BY ou PDL1.0: 「商用利用も可能です」— digital.go.jp/resources/open_data/public_data_license_v1.0).
- **Wikidata — USAR CC0.** Provado: "All structured data … is available under the Creative Commons CC0 License" — wikidata.org/wiki/Wikidata:Copyright
- **Wikipedia texto — testar trecho curto** CC BY-SA 4.0, share-alike rotulado.
- **OSM dados — USAR ODbL** com atribuição; banco derivado distribuído cai share-alike — camada separada da nossa. openstreetmap.org/copyright
- **Overpass público — IGNORAR produção.** Provado: "Usage in commercial apps and websites is against the usage policy in pretty much all cases" — wiki.openstreetmap.org/wiki/Overpass_API. Produção = extrato próprio.
- **Open-Meteo — decidir.** Provado: "The free API is for non-commercial use" — open-meteo.com/en/pricing. Preço oficial NÃO DIZ no lido (provável ~US$29/mês). Alternativa ¥0: JMA.

## Mapas
- **MapLibre GL — USAR** BSD-3 provado. **Leaflet — USAR** BSD-2 provado.
- **Tiles tile.openstreetmap.org — IGNORAR produção.** Provado: "Our tile servers are not [free for everyone]" — operations.osmfoundation.org/policies/tiles
- **OpenFreeMap — USAR principal.** Provado: "Is commercial usage allowed? Yes.", sem limite de views, sem chave — openfreemap.org. Sem SLA: URL trocável.
- **Protomaps self-host — testar plano B** (código BSD-3, tiles ODbL). **CARTO — reserva** (comercial grátis até 1M req/mês provado, depois US$500).
- **Nominatim público — só pontual.** Provado teto 1 req/s do app inteiro.

## Olhos/modelos (conteúdo selado)
- **Groq — USAR principal.** Provado: "Groq is not permitted to use Inputs or Outputs for training or fine-tuning" — console.groq.com/docs/legal/services-agreement. Ligar ZDR.
- **Cloudflare Workers AI — USAR 2º olho.** Provado: "No training: Cloudflare does not use Customer Content processed by Workers AI to train AI models"; 10.000 Neurons/dia grátis — developers.cloudflare.com/workers-ai
- **Gemini grátis — IGNORAR selado.** Provado: grátis usa dados "to provide, improve, and develop Google products" + revisão humana; pago inverte. Pago se precisar.
- **OpenRouter free — testar com trava** data_collection deny/ZDR; provedor que treina existe ("Trains: Yes" em alguns) — openrouter.ai/providers
- **Mistral free — só com opt-out provado** (provável treina por padrão). **Z.AI Flash grátis — ignorar selado** (treino NÃO DIZ). **Cerebras — ignorar base** (trial expira, cartão). **SambaNova — reserva minúscula** Preview. **GitHub Models — morto** provado: "fully retired" 30/07/2026.
- **Modelos abertos:** Qwen3-VL/Qwen2.5-VL-7B Apache-2.0 (cuidado: 72B licença Qwen, 3B research não-comercial); Gemma 4 Apache-2.0 provável; Mistral Apache só alguns checkpoints; Llama licença própria não-OSI; Sarashina2.2-3B MIT provado; SmolVLM Apache (JP fraco); Florence-2 MIT; moondream3 BSL (não competir hospedado). Regra: licença é do checkpoint baixado, guardar LICENSE.

## OCR/documento/voz
- **PaddleOCR — USAR principal JP** Apache-2.0 provável. **manga-ocr — USAR recorte JP** Apache-2.0 provado. **Tesseract — reserva** Apache-2.0 provado (jpn/jpn_vert). **docling — USAR documento** MIT provado. **Surya — testar:** código Apache-2.0, pesos OpenRAIL-M grátis <US$5M receita/funding provado — github.com/datalab-to/surya. EasyOCR Apache provável.
- **Whisper — USAR** MIT provável. **VOICEVOX — USAR voz JP:** 「商用・非商用問わず無料」 provado, crédito por personagem. Piper: GPL + sem voz JP, ignorar JP.

## Preços/cards/afiliados
- **SNKRDUNK/Mercari/Yahoo Auctions — IGNORAR coleta.** Provado proibição de scraping nos termos (SNKRDUNK Art.7 「クローリング、スクレイピング…」 snkrdunk.com/terms). Sem API pública.
- **eBay Browse API — TESTAR** rota oficial preço+afiliado; produção só parceiros aprovados provado — developer.ebay.com. **PriceCharting — só interno** sem licença de exibição paga provado. **TCGplayer/Pokémon TCG API — ignorar novo** (fechado/deprecated provável).
- **Rakuten API — USAR.** Preço JP + afiliado sem barreira de vendas (provável); armadilha provada: proibido ganhar fora do afiliado Rakuten com o dado (Art.10-4). **Amazon Creators API — depois:** provado exige "at least 10 qualifying sales within the past 30 days". **A8.net — usar/testar** sem審査 de entrada provado. **Moshimo — testar** bloco duplo, sem preço provado.
- **Frankfurter câmbio — USAR.** Provado: "Is the API free for commercial use? Yes, including in paid products", sem cota — frankfurter.dev. **BOJ — consulta prévia se comercial** provado. FRED por série, cautela.
- **Cesta JP oficial PDL1.0:** e-Stat preços, 資源エネルギー庁 gasolina, 農水省 arroz publicado — comercial com出典 provado; base POS bruta é de terceiro, não republicar.
- **Datasets JP:** holiday_jp MIT; ekidata.jp estações comercial provado 「商用で利用していただいてもかまいません」; MLIT N02 ferrovia CC BY provado; zipcloud termos próprios; 日本郵便 CSV.

## Bibliotecas de site
- **Pagefind — USAR** MIT provado (busca estática). MiniSearch MIT provável ~6kB. Fuse.js Apache-2.0 provável.
- **Chart.js MIT provável; uPlot MIT provável ~22kB; ECharts Apache provável pesado.**
- **Motion — USAR** MIT provado: "Motion is fully independent and MIT open source", mini 3,12kB — motion.dev. **GSAP — testar com ressalva:** comercial grátis provado desde 2025, mas licença própria Webflow, não MIT; detalhe NÃO DIZ.

## Top 5 ações (valor/custo)
1. Migrar hospedagem pra Cloudflare Pages (gesto conta+DNS) — destrava comercial a ¥0.
2. Pedir chaves e-Stat + reinfolib já (análise demora) — dado oficial comercial pra cesta/ficha.
3. Trocar previsão comercial pra JMA retransmitida ou assinar Open-Meteo — fecha violação potencial.
4. Travar olhos do selado: Groq ZDR + Cloudflare, OpenRouter deny, Gemini grátis fora do selado.
5. Rakuten API + A8 pra preço/afiliado JP; eBay sandbox pra cards. SNKRDUNK nunca robô.
