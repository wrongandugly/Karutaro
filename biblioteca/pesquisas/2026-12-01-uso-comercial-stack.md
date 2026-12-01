# Pente fino — uso comercial de tudo que o projeto usa

Auditoria feita em 2026-12-01, só com fontes primárias (páginas oficiais de termos/licenças). Por item: veredito + citação verbatim + fonte + data da consulta (2026-12-01).

Legenda: **PODE** · **PODE COM CRÉDITO** · **RISCO** · **NÃO PODE** · **NÃO VERIFICADO**

---

## 1. MLIT — registro de michi-no-eki + API de transações imobiliárias (不動産情報ライブラリ)

**Veredito: PODE COM CRÉDITO** (a API tem uma frase de crédito fixa, palavra por palavra)

PDL1.0 (licença oficial do governo, Digital Agency):
> 「複製、公衆送信、翻訳・変形等の翻案等、自由に利用できます。商用利用も可能です。」
> Fonte: https://www.digital.go.jp/resources/open_data/public_data_license_v1.0

Termos da API do MLIT, art. 7º (crédito obrigatório, texto exato):
> 「このサービスは、国土交通省の不動産情報ライブラリのAPI機能を使用していますが、提供情報の最新性、正確性、完全性等が保証されたものではありません」
> Fonte: https://www.reinfolib.mlit.go.jp/help/termsOfUse/

Deveres: (a) crédito "出典：国土交通省 不動産情報ライブラリ"; (b) se editar/processar, declarar a edição; (c) nunca apresentar dado editado como se fosse do governo; (d) a frase do art. 7º exibida onde o usuário final possa ver. O registro de michi-no-eki é publicado no site do MLIT sob a mesma PDL1.0.

## 2. e-Stat (API de estatísticas do governo)

**Veredito: PODE COM CRÉDITO** (frase fixa de crédito)

Termos da API, art. 7º:
> 「利用者は、本機能を利用したサービスを提供する場合には、別途定める方法により、本機能を利用している出所等を明示するものとします。」
> Fonte: https://www.e-stat.go.jp/api/terms-of-use

Frase prescrita na página oficial de crédito do e-Stat:
> 「このサービスは、政府統計総合窓口(e-Stat)のAPI機能を使用していますが、サービスの内容は国によって保証されたものではありません。」
> Fonte: https://www.e-stat.go.jp/api/api-info/credit

Uso comercial: sem proibição nos termos; o conteúdo segue os termos do site e-Stat (PDL1.0). Proibido: acesso massivo em curto intervalo (art. 8º).

## 3. MAFF (preços do arroz) e ANRE/METI (pesquisa de preços de combustíveis)

**Veredito: PODE COM CRÉDITO** (PDL1.0 nos dois sites)

MAFF:
> 「権利表記の記載がない限り『公共データ利用規約（第1.0版）』（PDL1.0）に準拠した利用条件の下で、利用することができます。」
> Fonte: https://www.maff.go.jp/j/use/link.html

ANRE:
> 「権利表記の記載がない限り『公共データ利用規約（第1.0版）』（PDL1.0）に準拠した利用条件の下で、利用することができます。」
> Fonte: https://www.enecho.meti.go.jp/about/linksto_thissite/

Dever: citar a fonte (ex.: "出典：資源エネルギー庁ウェブサイト（URL）") e, ao processar, declarar o processamento. Logos/símbolos dos órgãos estão fora da PDL1.0.

## 4. Wikipédia/Wikimedia (CC BY-SA 4.0)

**Veredito: PODE COM CRÉDITO** para fatos e trechos curtos; o ShareAlike morde só em texto adaptado

Deed oficial CC BY-SA 4.0:
> "Share — copy and redistribute the material in any medium or format; Adapt — remix, transform, and build upon the material, for any purpose, even commercially."
> "Attribution — You must give appropriate credit, provide a link to the license, and indicate if changes were made."
> "ShareAlike — If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original."
> Fonte: https://creativecommons.org/licenses/by-sa/4.0/

Na prática: (a) fatos não têm copyright (quem foi nº 1, quem nasceu, o que aconteceu) — republicar o fato é livre; (b) as edições do robô do jornal devem creditar "Wikipédia" com link (já fazem) e, se um dia copiarem parágrafos inteiros adaptados, esse texto adaptado teria de sair sob CC BY-SA; (c) as listas da Billboard e de bilheteria são fatos compilados — o dever real é a atribuição.

## 5. GitHub — conta grátis, Actions, Pages

**Veredito: PODE (código/Actions) · RISCO (Pages como casa de site comercial)**

Termos adicionais do GitHub, seção Pages:
> "GitHub Pages is not intended for or allowed to be used as a free web hosting service to run your online business, e-commerce site, or any other website that is primarily directed at either facilitating commercial transactions or providing commercial software as a service (SaaS)."
> "Some monetization efforts are permitted on Pages, such as donation buttons and crowdfunding links."
> Fonte: https://github.com/github/docs/blob/main/content/site-policy/github-terms/github-terms-for-additional-products-and-features.md (também em https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)

Leitura: repositórios públicos e Actions para o próprio pipeline são uso normal e comercialmente aceitos; o Pages é "vitrine de projetos", não hospedagem de negócio. Site grátis de conteúdo = zona cinzenta tolerada; site que vira negócio (transações/SaaS) = fora dos termos. Correção: migrar a hospedagem pública para Cloudflare Pages/Netlify quando monetizar.

## 6. Supabase (plano grátis)

**Veredito: PODE** (sem cláusula anti-comercial; os limites são de cota, não de licença)

Termos de serviço:
> "Supabase will make available to Customer … access to and use of the Services … Such use is limited to Customer's internal business purposes and the features and functionalities specified in the Order."
> Fonte: https://supabase.com/terms

Nenhuma proibição de uso comercial no plano grátis; os riscos são operacionais: pausa após 1 semana sem atividade, tetos de banco/egress, sem backups baixáveis. O software open-source é Apache-2.0.

## 7. Groq (faixa grátis)

**Veredito: PODE** (com limites: sem revenda, sem uso "de consumidor", termos do modelo mandam no output)

Groq Services Agreement, §3.1:
> "Groq grants you a non-exclusive, non-transferable, and limited right to access and use the Cloud Services … including the right to use Groq's APIs to integrate the Cloud Services and AI Model Services into your Customer Application."
> "Cloud Services and the AI Model Services under this Agreement are not for consumer use."
> "Outputs are Customer Data."
> Fonte: https://console.groq.com/docs/legal/services-agreement

Para o nosso pipeline interno de extração: permitido. Proibido revender/alugar o acesso à conta. Modelos de terceiros (ex.: Llama) seguem os termos do próprio modelo.

## 8. Gemini API (faixa grátis / Unpaid Services)

**Veredito: RISCO** (uso comercial não é proibido, mas tudo que é enviado na faixa grátis alimenta o Google)

Gemini API Additional Terms, seção Unpaid Services:
> "When you use Unpaid Services … Google uses the content you submit to the Services and any generated responses to provide, improve, and develop Google products and services and machine learning technologies."
> "To help with quality and improve our products, human reviewers may read, annotate, and process your API input and output."
> "Do not submit sensitive, confidential, or personal information to the Unpaid Services."
> Fonte: https://ai.google.dev/gemini-api/terms

Correção: antes de receita depender do Gemini, migrar para a cota paga (os termos dizem que no Paid o Google não usa prompts/respostas para melhorar produtos) ou manter no grátis só dado público e não-confidencial — que é o caso atual dos olhos (páginas oficiais públicas).

## 9. OpenRouter (modelos grátis) e Cloudflare Workers AI (Llama 4 Scout)

**Veredito: PODE COM CRÉDITO** (OpenRouter: termos do modelo mandam; Llama: "Built with Llama" se distribuir produto com o modelo)

OpenRouter Terms, §5.1:
> "You acknowledge that the Service enables you, your Authorized Users, and your customers (to the extent you incorporate the Service into your own products and services) access to Models provided by Model Providers."
> Fonte: https://openrouter.ai/terms

Atenção: manter o *prompt logging* DESLIGADO — os termos (§6.2) dão ao OpenRouter licença ampla e perpétua sobre conteúdo com logging ativado.

Llama Community License (Meta), §1.b:
> "you shall … prominently display 'Built with Llama' on a related website, user interface, blogpost, about page, or product documentation."
> §2: "If … the monthly active users of the products or services … is greater than 700 million monthly active users … you must request a license from Meta."
> Fonte: https://huggingface.co/meta-llama/Llama-3.1-405B-FP8 (texto da licença; a página do modelo no Cloudflare remete a "Terms and License" próprios: https://developers.cloudflare.com/workers-ai/models/llama-4-scout-17b-16e-instruct/)

Uso interno via API (sem distribuir o modelo) está muito abaixo do teto de 700M MAU; o dever de "Built with Llama" nasce ao distribuir produto/serviço que contenha o modelo.

## 10. Nager.Date (API de feriados)

**Veredito: RISCO** (uso comercial exige patrocínio ativo ao projeto)

Repositório oficial do cliente (nager/Nager.Holiday):
> "Commercial use requires sponsorship. If you use this library in a commercial product, please support the ongoing maintenance and data updates by becoming a GitHub Sponsor."
> Fonte: https://github.com/nager/Nager.Holiday

E os termos do serviço vedam usar a informação de feriados para publicar/operar um portal de feriados próprio. Correção barata: patrocínio via GitHub Sponsors (valor definido pelo projeto) ou trocar por fonte governamental (no Japão, o calendário oficial de feriados do Cabinet Office é PDL1.0). Nota: a página integral dos termos do serviço não foi recuperável nesta auditoria; o veredito se apoia na declaração oficial do projeto acima.

## 11. Fontes (Google Fonts / SIL Open Font License 1.1)

**Veredito: PODE**

OFL 1.1, preâmbulo:
> "The OFL allows the licensed fonts to be used, studied, modified and redistributed freely as long as they are not sold by themselves."
> Fonte: https://raw.githubusercontent.com/googlefonts/opensans/main/OFL.txt

Páginas e documentos feitos COM a fonte não herdam a licença; só não se pode vender a fonte sozinha.

## 12. Imagens geradas por IA (capas e mascote)

**Veredito: PODE usar; proteção FRACA (RISCO de exclusividade)**

Cultura (Bunka-chō), FAQ oficial:
> 「AIが自律的に生成したものは、『思想又は感情を創作的に表現したもの』ではなく、著作物には該当しないと考えられます。」
> 「人が思想感情を創作的に表現するための『道具』としてAIを使用したものと認められれば、著作物に該当し、AI利用者が著作者となると考えられます。」
> Fonte: https://www.bunka.go.jp/seisaku/chosakuken/kaizoku/faq.html

Ou seja: imagem puramente gerada (prompt simples, botão) provavelmente NÃO tem copyright no Japão — qualquer um pode usar, inclusive concorrente; com direção humana criativa documentável (intenção + contribuição criativa), pode ser obra do usuário. Os termos dos geradores comerciais em geral cedem ao usuário os direitos de uso comercial do output — mas isso é contrato, não copyright. Defesa real da marca = marca registrada (item 13), não copyright da arte.

## 13. Nomes e marcas — Againdex, Karutaro, MYFUKU, Wrong and Ugly (NÃO registradas)

**Veredito: RISCO (o maior risco estrutural do projeto)**

Lei de Marcas do Japão, art. 8º, §1º (先願主義 — primeiro a depositar):
> 「同一又は類似の商品又は役務について使用をする同一又は類似の商標について異なつた日に二以上の商標登録出願があつたときは、最先の商標登録出願人のみがその商標について商標登録を受けることができる。」
> Fonte: https://www.japaneselawtranslation.go.jp/en/laws/download/4032/14/s34Aa001270305je14.0_r1A3.pdf (Trademark Act, Art. 8)

Risco concreto: qualquer terceiro pode depositar "Karutaro" ou "Againdex" amanhã e passar a ser o dono legal no Japão — podendo até impedir o uso atual. A 先使用権 (uso anterior) exige fama ampla entre consumidores, barreira alta para projeto novo. E karutaro.com segue sem registro: o domínio é barato e some sem aviso.

Passos baratos de proteção: (1) registrar karutaro.com (e variações) já; (2) busca de anterioridade grátis no J-PlatPat; (3) depósito de marca no JPO — taxas oficiais ≈ ¥3.400 (depósito, 1 classe) + ¥28.200 (registro/10 anos, 1 classe), sem弁理士 se fizer sozinho; (4) guardar provas datadas de uso (páginas, posts) desde já.
