# Cinnamon AI — a veterana japonesa de leitura de documentos (2012–2026)

> **Arquivo da biblioteca do Karutaro** (regra do Fabricio, 2026-11-27: toda pesquisa ensina o robô). Pesquisa feita em **2026-12-06**, a pedido do Fabricio ("Você conhece a empresa cinnamon AI?" → "Fale mais profundamente"), com fontes consultadas ao vivo: Wikipédia japonesa (verbete 平野未来）, deck oficial da empresa no Speaker Deck (dez/2026), perfil de vendor do IDP Software, entrevistas do Disrupting Japan, Tech for Impact Summit, Tracxn e PitchBook.

**Veredito:** a Cinnamon AI （シナモン, Tóquio) é a veterana japonesa de leitura de documentos por IA (IDP — *intelligent document processing*). Fundada por **Miku Hirano**, vende extração de dados de documentos não estruturados (faturas, contratos, formulários) para grandes empresas. A precisão alegada de **99%+ é número do próprio vendor, sem benchmark independente publicado** — o perfil do IDP Software registra, para documentos financeiros, **92,99% de precisão de caractere e 86,17% por item (27 itens de fatura)**. É a diferença entre alegar e provar — e é onde mora a lição pra Againdex (ver seção final).

---

## A fundadora: Miku Hirano

- **Miku Hirano （平野未来）, nascida em 1984, de Asakusa, Tóquio.** Mestrado em IA na Universidade de Tóquio.
- Selecionada **duas vezes no programa Mitou (未踏） do IPA** (2005/2006) — o programa japonês que revela jovens talentos de software. Foi lá que conheceu o cofundador **Hajime Hotta**.
- Em **2006 fundou a Naked Technology**: depois do fracasso de um motor de marketing para SNS, a empresa construiu um **middleware multi-plataforma** (a camada que faz o mesmo app rodar em sistemas diferentes). A Naked Technology foi **vendida à Mixi em 2011**.

## Spicy Cinnamon: o fracasso de Singapura (2012–2016)

- Em **outubro de 2012**, Hirano fundou em Singapura a **Spicy Cinnamon**, para fazer apps de foto e vídeo: o **koala** (fotos) e o **Tuya**, de vídeos de 4 segundos — descrito pelo Disrupting Japan como um **"TikTok antes do TikTok"**.
- **Nenhum dos apps decolou.** Ela demitiu mais da metade dos contratados locais e a empresa quase morreu. A virada veio da pergunta: o que a equipe sabia fazer de raro? A resposta era IA — e o Japão corporativo, atolado em papel, era o mercado.

## O pivô de 2016: vender leitura de documento pro Japão

- Em **2016**, de volta ao Japão, Hirano funda a **株式会社シナモン** vendendo expertise em IA, e monta o **AI Lab no Vietnã (Hanói)** com **~100 jovens pesquisadores de universidades de ponta** — arbitragem clássica: talento bom e barato fora, cliente rico em casa.
- **Flax Scanner** — anunciado em 2017, lançado em 2018: AI-OCR especializado em **documentos não padronizados** (cada empresa tem seu layout de fatura; OCR comum quebra). Ao lado, o **Rossa Voice** (reconhecimento de voz).
- **2019:** Aurora Clipper (extração de informação de texto). **2020:** 100+ projetos de IA acumulados.

## Dinheiro e alianças

Segundo o **deck oficial da empresa (dez/2026)** e os agregadores:

- **2018:** rodada de **~¥900 milhões**. Até **2019**, **Nomura** e **Sumitomo Corp** entre os investidores — **¥1,6 bilhão+ acumulado**.
- **2021:** Suntory entra; aliança com a **Trusco**. **2022:** **Dai-ichi Life**. **2023:** aliança com a **Okamura** e **150+ empresas clientes**.
- **Total levantado: ~US$ 41,3 milhões** (CB Insights). Clientes nomeados: **Toyota, Fujitsu, Daikin, Dai-ichi Life, Sumitomo Pharma**.
- ⚠️ **Divergência registrada:** os números de funding total e de equipe variam por fonte (Tracxn e PitchBook não batem com o CB Insights nem entre si). Tratar ~US$ 41,3M como a referência do CB Insights, não como número auditado.

## Hoje (2026)

- **Dois produtos:** o **Flax Scanner HUB** (três motores de extração: por coordenadas, por aprendizado de características e por IA generativa) e o **Super RAG** (2024; em 2026 ganhou plano *starter* — abertura pra clientes menores — e integrações com Box, busca web e APIs de agente).
- **Virada estratégica de 2026:** agentes de negócio especializados, de objetivo estreito e bem definido.
- **Hirano na mesa do governo:** Growth Strategy Council (nov/2025), grupo de trabalho de IA e Semicondutores (dez/2025), diretora externa da JGC Holdings; **Young Global Leader do Fórum Econômico Mundial (2022)**.
- **Equipe atual na casa de ~100 pessoas** (Tracxn: 81 em ago/2026; PitchBook: 102 em 2025 — fontes divergem). **Sem IPO anunciado.**
- Frase dela no **Tech for Impact Summit 2026**: se fundasse uma empresa hoje, **não precisaria levantar dinheiro** — a IA barateou fundar.

## Relevância pra Againdex

A Cinnamon prova duas coisas ao mesmo tempo. **Primeira:** leitura confiável de documentos e páginas é ativo vendável há uma década no Japão corporativo — empresa grande paga, e paga por anos, pra alguém transformar papel e página bagunçada em dado confiável. **Segunda:** mesmo a veterana do setor vende precisão **alegada**, sem régua pública que a meça. A lacuna de prova independente de precisão é exatamente o espaço do **Japan Ground Truth**: quem medir com gabarito público o que os outros só alegam ocupa o lugar que a Cinnamon deixou vazio.

## Fontes

- **ja.wikipedia.org/wiki/平野未来** — linha da fundadora (nascimento, Mitou, Naked Technology, venda à Mixi).
- **speakerdeck.com** — deck oficial da Cinnamon AI (2026-12-03): rodadas, investidores, alianças, contagem de clientes.
- **idp-software.com/vendors/cinnamon-ai** — perfil de vendor IDP: arquitetura do Flax Scanner HUB, Super RAG, e os números de precisão medidos (92,99% caractere / 86,17% por item em documentos financeiros) contra o 99%+ alegado.
- **disruptingjapan.com** — entrevistas com Hirano: Spicy Cinnamon, koala, Tuya ("TikTok antes do TikTok"), demissões, quase-morte.
- **tech4impactsummit.com/blog/miku-hirano-cinnamon-ai-japan-policy** — Tech for Impact Summit 2026: conselhos do governo, JGC Holdings, a frase sobre não precisar levantar dinheiro hoje.
- **tracxn.com / pitchbook.com** — funding e equipe (com divergência entre fontes, registrada acima).
