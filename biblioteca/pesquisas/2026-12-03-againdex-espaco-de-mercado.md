# Existe um assento de mercado aberto para ground truth hiperlocal verificado do Japão + benchmark de alucinação?

> **Arquivo da biblioteca do Karutaro** (regra do Fabricio, 2026-11-27: toda pesquisa ensina o robô). Análise competitiva cética encomendada em **2026-12-02** e entregue com relatório datado de 2026-12-03, com pesquisa web em fontes primárias quando possível (releases oficiais, papers, repositórios, vagas) e secundárias sinalizadas; preço atrás de login/venda consultiva está marcado como não verificado onde importa. Arquivado em 2026-12-03; o relatório completo segue sem cortes.

**Veredito:** o assento existe **parcialmente** — é um nicho estreito (uma cunha de entrada), não um mercado vazio. **Ninguém vende hoje o produto exato** — fatos hiperlocais japoneses verificados com fonte oficial, citação literal, data de checagem, janela de validade e casos deliberados de "a fonte não diz", acoplados a um benchmark público de alucinação (confiança média-alta na ausência de ocupante). Mas a **disposição a pagar não tem nenhuma compra documentada** (confiança média-baixa): o vazio é em parte explicado por substitutos gratuitos fortes nas bordas (JamC-QA, llm-jp-eval, Japan Travel MCP), compradores naturais que já têm os dados proprietários (Rakuten, NAVITIME, Zenrin), labs que compram julgamento humano genérico e não fatos de um país (Mercor, Surge) e o governo japonês subsidiando datasets (GENIAC/METI). Barreiras à replicação: baixas-médias. A seção 4 do relatório lista as **condições falsificáveis** que separam oportunidade de ilusão — a primeira: pilotos pagos de verdade dentro de 60 dias de venda ativa.

---

**Análise competitiva cética — 3 de dezembro de 2026**
Método: pesquisa web (índice) em fontes primárias quando possível (releases oficiais, papers, repositórios, vagas) e secundárias sinalizadas como tal. Nenhum preço atrás de login/venda consultiva foi verificado ao vivo — onde isso importa, está marcado como *não verificado*.

> **Legenda usada em todo o relatório:** **[FATO DOCUMENTADO]** = consta de fonte citada. **[INFERÊNCIA]** = leitura/conclusão do analista, não consta de nenhuma fonte. **[NÃO VERIFICADO]** = não foi possível confirmar.

---

## 1. Veredito

### O assento existe **parcialmente** — é um nicho estreito, não um mercado vazio esperando ocupação.

**Confiança: média-alta** quanto à *ausência de ocupante direto idêntico*; **média-baixa** quanto à *disposição a pagar* (é aí que a tese é frágil).

Em uma frase: **[INFERÊNCIA]** ninguém vende hoje o produto exato descrito — fatos hiperlocais japoneses verificados com fonte oficial, citação literal, data de checagem, janela de validade e uma parcela deliberada de casos "a fonte não diz" (NAO_DIZ), acoplados a um benchmark público de alucinação factual —, mas esse vazio é explicado em boa parte por forças que também limitam o valor do assento: substitutos gratuitos fortes nas bordas (JamC-QA, llm-jp-eval, Japan Travel MCP), compradores naturais que já têm os dados proprietários (Rakuten, NAVITIME, Zenrin) ou que compram *julgamento humano genérico* e não *fatos de um país* (frontier labs via Mercor/Surge), e um governo (GENIAC/METI) que subsidia a produção de datasets japoneses, pressionando o preço de qualquer dataset japonês para baixo.

| Componente da tese | Situação | Confiança |
|---|---|---|
| (a) Ground truth hiperlocal verificado c/ proveniência + NAO_DIZ, vendido comercialmente | **Vago** — nenhum ocupante direto encontrado | Média-alta |
| (b) Benchmark comercial de alucinação factual hiperlocal japonesa c/ leaderboard público | **Vago como produto pago**; leaderboards gratuitos de *língua* japonesa já existem (Nejumi, Open Japanese LLM Leaderboard) | Alta |
| Demanda pagante comprovada pelo produto (a) ou (b) | **Não documentada** — nenhuma compra, RFP ou reclamação pública específica encontrada | Média (ausência de evidência ≠ evidência de ausência, mas o ônus é da tese) |
| Barreiras à replicação por incumbentes | **Baixas-médias** — marketplaces já têm oferta de especialistas japoneses; o custo de replicar é uma decisão, não uma impossibilidade | Média-alta |
| Tamanho provável do mercado endereçável inicial | **[INFERÊNCIA]** Pequeno: dezenas de compradores plausíveis, não centenas | Média |

**[INFERÊNCIA] Leitura final:** o assento é real como *wedge* (produto de entrada estreito, vendável para poucos compradores bem escolhidos — sobretudo desenvolvedores de agentes de viagem e equipes de eval de modelos japoneses), e é fraco como *mercado* (não há evidência de categoria orçamentária, de compras repetidas ou de disposição a pagar por fatos que decaem). A seção 4 lista as condições falsificáveis que separariam uma coisa da outra.

---

## 2. Evidência por pergunta

### 2.1 Ocupantes diretos — alguém já vende ground truth / eval factual japonês?

**Resposta curta: não o produto descrito. Os ocupantes adjacentes vendem outra coisa.**

| Empresa | O que vende de fato [FATO DOCUMENTADO] | É o produto (a)/(b)? |
|---|---|---|
| **FastLabel** (Tóquio, 2020) | Plataforma de anotação + serviços de criação de dados; desde 12/mar/2024 vende dataset japonês genérico para desenvolvimento de LLM, "de alta qualidade e direitos limpos", criado do zero, com tarefas de conhecimento geral, inferência e redação. Em 2026 foi selecionada no GENIAC para "AI-ready" de dados de *manufatura* e abriu divisão de Physical AI/robótica. | **Não.** É dataset de treino/instrução genérico e anotação sob encomenda para grandes empresas — não fatos verificáveis sobre facilities/políticas/preços locais, sem proveniência por fato, sem NAO_DIZ, sem benchmark público. |
| **Visual Bank / Qlean Dataset** (amana images) | Datasets comerciais direitos-limpos: imagem, vídeo, áudio, texto — ex.: corpus de fala japonesa de 70 mil+ horas, conversas de negócios; selecionada no GENIAC para ecossistema de dados de IP. | **Não.** Matéria-prima de treino (fala/imagem), não ground truth factual consultável. |
| **Sakana AI** | Lab de modelos: Namazu (LLM japonês), Fugu (orquestração), Marlin (agente de pesquisa), projetos enterprise em bancos (MUFG, SMBC, Daiwa) e defesa. Receita = APIs de modelo e projetos aplicados. | **Não.** É *compradora potencial* de eval, não vendedora de dados/eval. |
| **ELYZA** (grupo KDDI) | Modelos japoneses (ELYZA-Thinking sobre llm-jp-4) e soluções enterprise. Seu model card *usa* benchmarks existentes (JMMLU, JamC-QA, JEMHopQA) — consome eval gratuita, não vende eval. | **Não.** |
| **Turing Inc. (Japão)** | Direção autônoma nível 4/5 (end-to-end), não dados de linguagem/fatos. | **Não** — homônimo do marketplace Turing.com; confusão a evitar. |
| **Karakuri** | Modelos/agentes de atendimento ao cliente em japonês (selecionada GENIAC: "High-Quality AI Agent Models for Japanese Customer Support"). | **Não.** Consome dados de suporte; não vende ground truth. |
| **Stockmark** | LLM de documentos empresariais japoneses; projeto GENIAC explicitamente de "supressão de alucinações" em compreensão de documentos — resolvido *in-house*, com modelo próprio. | **Não** — e é evidência do padrão "comprador constrói dentro de casa" (§2.5). |
| **Preferred Networks / Preferred Elements** | Stack próprio (chips MN-Core, PLaMo); projeto GENIAC de "construção do maior dataset de alta qualidade do mundo" — para si mesma. | **Não.** |
| **ABEJA** | Plataforma de DX/LLM customizado por cliente (PoC → implantação). | **Não.** Serviços, não dataset factual de prateleira. |

**[FATO DOCUMENTADO]** Nenhuma das empresas acima anuncia, nas fontes consultadas, dataset ou benchmark sobre políticas de facilities (tatuagem em onsen, pets, pernoite em estacionamento), preços locais datados ou fatos com citação oficial + janela de validade. **[INFERÊNCIA]** A categoria comercial mais próxima no Japão é "dataset japonês direitos-limpos para treino" (FastLabel, Qlean) — que compete por orçamento de *dados japoneses* em geral, mas não pelo mesmo job-to-be-done.

### 2.2 Substitutos gratuitos/acadêmicos — o que medem e onde param

**[FATO DOCUMENTADO]** O ecossistema gratuito japonês é denso — e mede *língua*, não *mundo*:

| Recurso | O que mede (documentado) | Onde para |
|---|---|---|
| **llm-jp-eval** (consórcio llm-jp, ancorado no NII, 1.500+ participantes academia/indústria) | NLI (Jamp, JaNLI, JNLI…), QA (JEMHopQA, NIILC, JAQKET), leitura (JSQuAD), senso comum (JCommonsenseQA), matemática, tradução, exames (JMMLU), código, sumarização (XL-Sum) | Nenhum dataset de políticas/preços/fatos de facilities. NIILC é QA enciclopédico antigo; JSQuAD é leitura de Wikipedia. |
| **JGLUE/JLUE** (Yahoo Japan + Waseda, LREC 2022) | NLU geral: classificação de reviews (MARC-ja), aceitabilidade (JCoLA), similaridade (JSTS), NLI, QA de senso comum | Pré-LLM, tarefas de compreensão — zero factualidade sobre o mundo real atual. |
| **Japanese MT-Bench / Nejumi Leaderboard** (Weights & Biases Japan; v4 com eixos GLP/ALT, ~35 colunas) | Diálogo multi-turno julgado por GPT-4, tradução, raciocínio, código, segurança, "supressão de alucinação" como eixo genérico | Julgamento por modelo, sem ground truth verificado por fato; nada hiperlocal. É o leaderboard público que um entrante teria de *deslocar em atenção*, mesmo medindo outra coisa. |
| **Open Japanese LLM Leaderboard** (llm-jp + Hugging Face, nov/2024) | 16 categorias / 51+ benchmarks via llm-jp-eval, modelos abertos | Idem: capacidade linguística. |
| **Swallow Leaderboard** (Institute of Science Tokyo) | 10 datasets japoneses + MT-Bench japonês + tarefas em inglês | Idem. |
| **Stability AI jp evals** (lm-evaluation-harness japonês) | JSQuAD, MGSM, XL-Sum, tradução WMT | Idem — harness, não dados novos sobre o Japão real. |
| **Sarashina** (SB Intuitions/SoftBank) | Família de modelos; avaliada nos benchmarks acima | É modelo, não benchmark concorrente. |
| **JamC-QA** (LREC 2026) — **o substituto gratuito mais perigoso para a tese** | 2.309 questões de múltipla escolha de *conhecimento específico do Japão*, criadas do zero por anotadores humanos: cultura, costumes, identidade regional, geografia, história, governo, direito, saúde. O paper mostra que modelos multilíngues bem no MMLU/JMMLU *não* capturam esse conhecimento local. | Prova que a lacuna factual-japonesa é real e reconhecida academicamente — mas é estático, de múltipla escolha, sem proveniência oficial por item, sem data de checagem/validade, sem preços/políticas de facilities e sem NAO_DIZ. E é **grátis**. |
| **Japan Travel MCP / open-travel** (KabuK Style) — **o substituto gratuito mais perigoso para o produto (a) no vertical turismo** | Dataset aberto CC BY 4.0, gratuito, sem API key: 13.394 pontos turísticos × 17 línguas, ~20 mil hospedagens, 690 registros culturais oficiais, cobertura das 47 prefeituras e 1.938 entidades municipais, descrições referenciadas a fontes públicas oficiais japonesas, refresh diário em ciclo de 30 dias, download em JSON/JSONL no Hugging Face. O mantenedor declara: "Not a business. A contribution." | Não é benchmark de alucinação, não publica citação literal por fato nem casos "a fonte não diz", e não garante políticas (tatuagem/pets/pernoite) — mas entrega *de graça* uma fatia grande do valor "dados de turismo do Japão referenciados a fontes oficiais" que um comprador de travel-AI poderia considerar "bom o suficiente". |

**[INFERÊNCIA]** Os substitutos gratuitos não substituem o produto descrito *tecnicamente* — nenhum tem proveniência por fato, validade temporal ou NAO_DIZ. Mas substituem *comercialmente* na medida em que ancoram a expectativa de preço de "avaliação japonesa" em ¥0 e de "dados de turismo japoneses" em ¥0. Quem paga, paga pela diferença (proveniência auditável + atualidade + cobertura de políticas) — e essa diferença precisa ser demonstrada, não presumida.

### 2.3 Marketplaces de especialistas — eles já suprem dados/eval japoneses?

**[FATO DOCUMENTADO] Sim, suprem *julgamento humano japonês*; não, não vendem *banco de fatos verificados*.**

- **Mercor:** vaga pública ativa de *Japanese Linguistic Expert* (US$50/h, remoto) para "um projeto de pesquisa de IA em parceria com um lab líder": avaliar qualidade/precisão de texto japonês gerado por LLM, curar dados linguísticos japoneses, anotar gramática/semântica. Ou seja: se um lab quiser eval japonesa amanhã, o canal já existe e já está contratado.
- **micro1:** vagas de *Japanese Language Expert* (US$20–36/h) e *Japanese Bilingual Expert* — anotação, avaliação de conteúdo EN/JA, transcrição/áudio.
- **Invisible Technologies:** trabalho de avaliação de personalização com faixa específica *Japanese (Japan)* — a localidade é tratada como trilha de contratação, não como produto de dados.
- **Scale AI (Scale Labs):** mantém leaderboard japonês próprio a partir de dataset de 1.000 prompts multilíngues (1.000 prompts/idioma), com taxonomia de avaliação culturalmente nuançada para o Japão, construído com especialistas fluentes. É eval de *conversação/preferência*, não de fatos hiperlocais — mas mostra que até o benchmark "japonês" genérico já tem dono bem capitalizado.
- **Surge AI / Handshake:** nas fontes consultadas, **[NÃO VERIFICADO]** oferta especificamente japonesa equivalente às vagas acima; o modelo de negócio documentado de ambos é o mesmo (pool de especialistas sob demanda), portanto a capacidade é presumível — **[INFERÊNCIA]** tratar como "replicável sob encomenda", não como "inexistente".

**Custo de replicação vs. o que eles vendem — [INFERÊNCIA] ancorada em fatos:** o que Mercor/Surge/micro1 vendem é *hora de especialista* (US$20–120/h conforme a vaga/fonte). Um banco de alguns milhares de fatos hiperlocais verificados por robô + revisão humana pontual é, para esses players, um projeto de semanas que eles só fariam se um cliente pagasse — eles não têm incentivo a construir inventário especulativo de fatos de onsen. Inversamente, o fornecedor hipotético não tem o canal de vendas para labs que eles têm. **A assimetria é de distribuição, não de produção.** O fosso (moat) do entrante não é "eles não conseguem fazer"; é "eles não vão fazer sem um pedido — e o pedido, se existir, tende a chegar a quem já vende para o lab".

### 2.4 Frontier labs — eval japonesa in-house? Compram ground truth country-specific?

**[FATO DOCUMENTADO]**
- Os labs medem multilíngue com benchmarks *traduzidos/acadêmicos*: **Global-MMLU** (MMLU em 42 línguas, com divisão culturalmente sensível/agnóstica), **MMMLU** (tradução profissional em 14 línguas), **MGSM** (250 problemas de matemática escolar traduzidos para 10 línguas, incl. japonês; já saturado no frontier). Nenhum cobre políticas de facilities, preços locais ou fatos municipais japoneses.
- A **OpenAI** construiu o **SimpleQA** *in-house* (4.326 perguntas factuais curtas, resposta única e *estável no tempo* por desenho, escritas por trainers pagos, graduação correct/incorrect/**not_attempted**) — o parente mais próximo do produto (b), inclusive no espírito do NAO_DIZ ("não tentou" > chute). Dois detalhes cortam contra a tese: (i) foi feito dentro de casa, não comprado de um fornecedor neutro de nicho; (ii) o desenho *exclui deliberadamente* fatos que mudam com o tempo — exatamente a classe (preços, políticas) que o produto (a) quer vender, porque ela é cara de manter.
- Os labs **compram dados externos em escala bilionária — de especialistas generalistas**: Surge com receita reportada de US$1,2 bi em 2024 (Google, Meta, Microsoft, Anthropic entre clientes), Mercor com run-rate >US$2 bi e pagando >US$1,5 mi/dia a contratados (out/2025), e o filing de IPO da Anthropic mostrando alta de US$251 mi em um semestre em "vendor costs related to data quality and performance evaluation services" (valores via fontes secundárias especializadas; **[NÃO VERIFICADO]** nos documentos primários nesta pesquisa).
- **[NÃO VERIFICADO]** Qualquer compra, por qualquer lab, de *ground truth factual específico de um país* (hiperlocal ou não) de fornecedor externo. Nenhuma fonte encontrada descreve essa categoria de compra.

**[INFERÊNCIA]** O padrão documentado é: labs internalizam benchmarks-símbolo (SimpleQA) e terceirizam *trabalho* (RLHF/eval por hora) via 5–6 vendors gigantes. Um fornecedor neutro de nicho não se encaixa em nenhum dos dois canais sem um esforço de venda desproporcional ao tamanho inicial ("alguns milhares de fatos").

### 2.5 Demanda doméstica — empresas japonesas compram eval/ground truth externa?

**[FATO DOCUMENTADO]**
- O ecossistema doméstico é majoritariamente *construtor*, não comprador de eval: consórcio **llm-jp** (NII + 1.500 participantes) produz modelo, corpus e a própria ferramenta de avaliação, gratuita; **GENIAC** (METI/NEDO, desde fev/2024) subsidia compute **e custos de preparação de dados** dos desenvolvedores selecionados (ELYZA, Sakana, ABEJA, Karakuri, Stockmark, Preferred Elements, FastLabel, Visual Bank…) e promove um "ecossistema de dados" com repartição de receita a provedores.
- **Stockmark** trata alucinação como problema de P&D interno (modelo de documentos "com alucinações suprimidas" no GENIAC). **ELYZA** especializa conhecimento japonês sintetizando dados de Wikipedia/Wikidata *in-house*. Nenhuma das duas anuncia compra de eval externa.
- **Rakuten Travel** lançou seu agente de IA (set/2025, busca de hotéis; depois reserva e aluguel de carros) sobre **dados proprietários** — reviews, tendências de reserva, inventário de hospedagens. É o comprador "óbvio" de ground truth de turismo que, na prática, já é dono da matéria-prima e a usa como fosso.
- **tripla** (SaaS de hotéis, TSE Growth) opera o chatbot tripla Bot em ~2.136 facilities (out/2025) respondendo FAQs de hóspedes — **[INFERÊNCIA]** é arquétipo de comprador do produto (a) (precisa de fatos corretos por facility), mas **[NÃO VERIFICADO]** qualquer compra de dados/eval de terceiros; seu incentivo documentado é vender SaaS, e FAQs são hoje alimentadas pelas próprias facilities.
- **CyberAgent, LINE Yahoo, SoftBank/SB Intuitions:** construtores de modelos (CALM, modelos próprios, Sarashina) avaliados nos benchmarks gratuitos — sem evidência de compra de ground truth factual externa nas fontes consultadas.
- O único sinal doméstico de *reclamação sobre avaliação* encontrado é genérico e vem de um vendedor (Appen Japão): benchmarks tradicionais, centrados em acurácia, "podem não avaliar suficientemente" alucinação/segurança, e respostas binárias incentivam "alucinação confiante" — argumento de vendas por red-teaming, não demanda por fatos hiperlocais.
- **Travel-AI global no Japão:** NAVITIME vende dados de mobilidade/inbound para governos e empresas (três modelos: ferramenta, provisão de dados sob projeto, relatórios) e seu app Japan Travel ganhou o Prêmio do Primeiro-Ministro (dez/2025) — incumbente de dados de viagem com canal B2B estabelecido.

**[INFERÊNCIA]** A demanda doméstica existe como *dor* (todo construtor japonês de LLM/agente esbarra em factualidade local — o paper do JamC-QA documenta a lacuna), mas se manifesta como *build* subsidiado (GENIAC) ou *uso do gratuito* (llm-jp-eval/Nejumi), não como *buy*. Não foi encontrada uma única evidência pública de empresa japonesa pagando por benchmark/ground-truth factual externo. Esse é o buraco central da tese comercial.

**Fator de demanda real a favor:** o mercado subjacente é enorme — **[FATO DOCUMENTADO]** 42,68 milhões de visitantes internacionais em 2025 (recorde, +15,8%) e ¥9,45 trilhões de gasto (JNTO/Japan Tourism Agency, via imprensa e agregadores). Erros factuais de agentes de viagem têm custo reputacional crescente. Mas tamanho do mercado *de turismo* não é tamanho do mercado *de ground truth* — **[INFERÊNCIA]** confundi-los é o erro clássico desta tese.

### 2.6 Vendedores adjacentes de dados POI/facility — e a diferença

| Vendedor | O que licencia [FATO DOCUMENTADO] | Diferença vs. produto (a) |
|---|---|---|
| **Zenrin** | Mapas SD/HD/3D de 100% do Japão, ~650 mil registros POI nas 47 prefeituras, ~39 milhões de endereços, GIS; ~1.000 pesquisadores de campo em 70 bases; receita consolidada FY2026 de ¥64,3 bi | POI = nome/endereço/categoria/localização. Sem política de tatuagem/pets/pernoite, sem preço datado, sem citação oficial literal, sem NAO_DIZ, sem janela de validade por fato. É infraestrutura de localização, não camada de verdade verificada. |
| **Google Places API** | Place Details a US$5–25/1.000 requisições por tier de campos (endereço, telefone, site, horários, nível de preço, reviews resumidas) | Campos de "atmosfera" não incluem políticas hiperlocais; termos restringem cache/armazenamento (essencialmente só o Place ID é guardável) — o comprador não constrói um banco próprio a partir dele. É aluguel de consulta, não ativo de ground truth. |
| **Increment P (MapFan), Mapion, NAVITIME** | Mapas/rotas/dados de mobilidade e fluxo (NAVITIME: GPS + buscas de rota para turismo/governos) | Mobilidade e descoberta, não verificação factual com proveniência. |
| **Jalan (Recruit) / Rakuten Travel** | Inventário e preços de hospedagem — como *canais de venda* (OTA), não como produto de dados licenciado a terceiros para eval | Preço existe, mas como oferta transacional viva dentro da OTA, não como fato datado com fonte/validade vendido a desenvolvedores de IA. (Terceiros já raspam Jalan via serviços de scraping gerenciado a partir de ~€169/mês — **[FATO DOCUMENTADO]** existe até substituto barato e cinzento para a fatia "preços de ryokan".) |
| **Japan Travel MCP (grátis)** | Ver §2.2 | Ocupa parte do espaço "dados de turismo c/ fonte oficial" a preço zero. |

**[INFERÊNCIA]** A diferença do produto (a) é real e defensável no papel — *verificação semântica de políticas com proveniência* é uma camada que nenhum vendedor de POI entrega. Mas note o reverso: Zenrin sustenta ~1.000 pessoas de campo para manter fatos de localização atualizados; isso é uma medida do custo de *manutenção da verdade* no Japão que um modelo "robô a custo marginal quase zero" precisa provar que contorna (fontes oficiais mudam de URL, formato e redação; políticas vivem em PDFs e páginas de FAQ heterogêneas).

### 2.7 O caso cético (steelman)

1. **Comoditização e insourcing já aconteceram neste setor — com nome e número.** **[FATO DOCUMENTADO]** A Appen perdeu o contrato do Google (US$82,8 mi, ~30% das vendas de 2023) de uma vez, em jan/2024; a receita caiu 30% em 2023 e mais 14,2% em 2024; o valor de mercado caiu ~99% do pico de 2020, com a própria narrativa do setor atribuindo a dados sintéticos, rotulagem por modelo e pipelines in-house dos grandes compradores. Quem vende "dados para IA" sem fosso de distribuição está exposto a um e-mail do cliente.
2. **Benchmarks decaem rápido.** **[FATO DOCUMENTADO]** Saturação/contaminação são estruturais (AI Index: benchmarks desenhados para durar anos saturam em meses; a OpenAI deixou de reportar o SWE-bench Verified em fev/2026 após auditoria achar problemas materiais em 59,4% de uma amostra e sinais de contaminação em todos os frontier testados). Um leaderboard público de fatos hiperlocais tem vida útil curta *como instrumento* — e, se os fatos são públicos com citação, eles entram no treino/RAG dos avaliados (o sucesso do benchmark destrói o benchmark; resta o negócio de *refresh*, que é custo, não fosso).
3. **O comprador natural já tem os dados.** Rakuten, NAVITIME, Zenrin, Jalan/Recruit: o ground truth de turismo japonês está concentrado em quem o usa como fosso competitivo. **[INFERÊNCIA]** Eles não licenciam de um neutro minúsculo o que já possuem em escala maior — e um neutro minúsculo não pode licenciar *para* eles o que eles têm melhor.
4. **Labs não pagam por nicho country-specific — pagam por hora de especialista e por escala.** Ver §2.4: o gasto documentado vai para 5–6 vendors de bilhões. **[INFERÊNCIA]** "Japão hiperlocal" é, para um frontier lab, uma linha de erro de arredondamento na qualidade do produto global — e, quando importa, o lab manda a Mercor montar uma coorte japonesa (a vaga já existe).
5. **O governo japonês é concorrente subsidiado.** GENIAC paga preparação de dados; llm-jp entrega eval gratuita com 1.500 participantes; JamC-QA e Japan Travel MCP mostram que a academia e a comunidade produzem *de graça* versões "boas o bastante" das bordas deste produto. **[INFERÊNCIA]** Competir com ¥0 subsidiado exige que a camada paga (proveniência + validade + NAO_DIZ) seja não um luxo, mas um requisito — requisito que hoje nenhum comprador documentou ter.
6. **Fatos decaem; a manutenção é o produto — e ela não escala a custo zero.** Preços e políticas mudam sazonalmente; cada fato vendido com "janela de validade" gera uma obrigação de re-verificação. **[INFERÊNCIA]** Com alguns milhares de fatos, a re-verificação periódica é viável; o problema é que o *valor* percebido cresce com cobertura (dezenas de milhares de facilities × várias políticas), e a cauda longa japonesa (ryokan familiares com site em HTML de 2009, PDFs escaneados, regras só afixadas no local) é exatamente onde o robô falha e o NAO_DIZ vira maioria — honestamente rotulado, mas comercialmente menos atraente.
7. **Distribuição de fundador solo contra incumbentes de canal.** FastLabel já vende datasets para as grandes empresas japonesas; W&B Japan já tem a atenção dos avaliadores (Nejumi); Scale/Mercor já têm os contratos-quadro dos labs. **[INFERÊNCIA]** Um fornecedor novo, minúsculo e estrangeiro ao ecossistema (sem presença em Tóquio, sem GENIAC, sem consórcio) enfrenta ciclo de venda enterprise japonês medido em trimestres, com ticket inicial pequeno — a matemática de runway não fecha sem um comprador-âncora prévio.
8. **Neutralidade corta dos dois lados.** **[INFERÊNCIA]** "Licencia para todos" significa que nenhum comprador ganha vantagem com o produto — logo, nenhum tem urgência; e labs tratam eval de terceiros neutros com suspeita metodológica (preferem evals próprias ou de vendors com contrato de confidencialidade), porque leaderboard público de nicho é também superfície de gaming.

**Onde o caso cético é fraco (honestidade analítica):** ele não explica (i) por que o gasto dos labs com vendors de *avaliação* está subindo (filing da Anthropic), (ii) por que a lacuna factual japonesa persiste medida academicamente (JamC-QA) mesmo com todos os substitutos gratuitos, nem (iii) o fato de ninguém — nem Mercor, nem FastLabel, nem Zenrin — ter montado o produto exato, apesar de ele ser tecnicamente montável. **[INFERÊNCIA]** Ausência prolongada de oferta é evidência ambígua: pode significar "sem demanda" ou "demanda pequena demais para incumbentes, do tamanho certo para um bootstrapped".

---

## 3. O contra-caso mais forte, em um parágrafo

**[INFERÊNCIA]** O Japão gastou ¥9,45 trilhões em turismo inbound em 2025 e está construindo, com dinheiro público (GENIAC) e privado, uma geração de agentes que respondem sobre o Japão real — enquanto a melhor evidência acadêmica disponível (JamC-QA) mostra que os modelos *não sabem* o Japão local, e a avaliação gratuita existente mede gramática e tradução, não se um onsen aceita tatuagem. Se agentes de viagem e assistentes japoneses vão responder perguntas factuais em escala, *alguém* terá de manter a camada de verdade — e hoje ela não está à venda em nenhum balcão. O assento existe; a dúvida é se quem sentar nele cobra o suficiente, de gente suficiente, antes de o refresh dos fatos e o ciclo de vendas consumirem a vantagem.

---

## 4. O que teria de ser verdade para o assento valer a pena (condições falsificáveis)

Cada condição é testável *antes* de construir cobertura ampla; se falhar no teste, a tese correspondente morre.

1. **Comprador-âncora nomeável:** pelo menos 2 compradores (ex.: um desenvolvedor de agente de viagem/agregador e uma equipe de eval de modelo japonês) assinam LOI/piloto pago por um banco inicial de ~2–5 mil fatos com proveniência. *Teste:* 20 conversas de venda em 60 dias. Se 0 pilotos pagos → não há mercado, há curiosidade.
2. **A proveniência vale dinheiro mensurável:** em teste A/B com o comprador, respostas ancoradas no banco reduzem erro factual auditado em ≥X% vs. RAG sobre Google Places/Japan Travel MCP gratuitos. Se o gratuito empata, o produto (a) é um recurso, não um negócio.
3. **NAO_DIZ é feature comprável, não defeito:** algum comprador declara (em contrato/piloto) que a taxa de "a fonte não diz" *aumenta* sua confiança/disposição a pagar — ex.: porque seu agente passa a abster-se em vez de alucinar. Se compradores pedirem para "preencher os vazios", o diferencial morreu.
4. **Custo de refresh sustentável:** re-verificação robótica mantém ≥90% dos fatos dentro da janela de validade a custo marginal por fato/mês compatível com preço de licença realista (a medir no piloto). Se a cauda longa exigir humanos por fato, o modelo vira FastLabel pequena — e perde para a FastLabel.
5. **O leaderboard gera inbound, não só vaidade:** em 2 trimestres após o lançamento público, ≥N equipes submetem modelos ou citam o ranking em model cards/negociações. Se ninguém submete, o produto (b) é marketing caro; o negócio é só (a), e deve ser precificado como tal.
6. **Um lab ou plataforma paga por acesso privado/antecipado** (split held-out, refresh prioritário, eval sob NDA) — o único canal por onde fornecedores neutros de eval historicamente monetizam labs. Se em 12 meses nenhum lab paga nada, o segmento "frontier labs" deve ser riscado do TAM.
7. **Não-replicação observada:** 12 meses após o lançamento, nenhum incumbente (Mercor/Scale/FastLabel/W&B Japan) lança produto equivalente. Se um lançar, a janela era de pioneirismo, não de fosso — e a estratégia correta passa a ser vender/parceriar, não competir.

---

## 5. Não foi possível verificar

- Preços reais de licenciamento de dados POI da Zenrin/Increment P/Mapion e de datasets da FastLabel/Qlean (venda consultiva, sem tabela pública).
- Existência de oferta japonesa equivalente na Surge AI e na Handshake (vagas públicas encontradas para Mercor, micro1, Invisible e Scale; ausência nas demais é *não verificado*, não prova de inexistência).
- Valores de gasto dos labs com vendors de dados nos documentos primários (filing da Anthropic, receita da Surge) — citados via imprensa/secundários especializados.
- Qualquer compra privada (sob NDA) de ground truth factual japonês por empresas domésticas ou labs — por natureza, invisível à pesquisa web; a conclusão de "sem demanda documentada" limita-se ao registro público.
- Se o Japan Travel MCP cobre, na prática, políticas específicas (tatuagem/pets/pernoite) em seus "official-page facts" — o dataset anuncia fatos de páginas oficiais de hospedagem/alimentação, mas o escopo exato por campo não foi auditado item a item nesta pesquisa. **Este é o primeiro item a verificar antes de qualquer decisão**, pois ele move o veredito entre "parcialmente existe" e "quase não existe" no vertical turismo.

---

## 6. Fontes

Todas acessadas via índice web em 2026-12-03. Primárias marcadas ★.

1. ★ FastLabel — release de venda de dataset japonês para LLM (PR Times, 12/mar/2024): https://prtimes.jp/main/html/rd/p/000000142.000065427.html
2. FastLabel — seleção GENIAC / divisão de robótica (site oficial de soluções): https://solutions.fastlabel.ai/news/20260515-robotics
3. NTT DOCOMO Ventures — perfil da FastLabel (plataforma de anotação, 90+ empresas): https://www.nttdocomo-v.com/en/news/r8zwa7hsot/
4. ★ Visual Bank/Qlean Dataset — corpus de fala japonesa 70 mil+ horas (PR Times): https://prtimes.jp/main/html/rd/p/000000063.000108024.html
5. ★ JGLUE — paper LREC 2022: https://aclanthology.org/2022.lrec-1.317.pdf ; repositório: https://raw.githubusercontent.com/yahoojapan/JGLUE/main/README.md
6. ★ llm-jp-eval — lista oficial de datasets: https://github.com/llm-jp/llm-jp-eval/blob/HEAD/DATASET_en.md
7. llm-jp — panorama de LLMs e benchmarks japoneses (Nejumi 4, Swallow v2, Open Japanese LLM Leaderboard): https://llm-jp.github.io/awesome-japanese-llm/en/
8. Swallow Project — metodologia de avaliação japonesa e MT-Bench/Nejumi: https://swallow-llm.github.io/evaluation/about.en.html?index=%22__ALL__%22&task=[%22Llama+3+Swallow+8B+Instruct%22,%22Swallow-7b-instruct-v0.1%22]&scatter=%22__ALL__%22
9. ★ JamC-QA — paper LREC 2026 (2.309 questões de conhecimento específico do Japão): https://aclanthology.org/2026.lrec-1.356.pdf
10. Japan Travel MCP — descrição do dataset aberto (LobeHub): https://lobehub.com/mcp/ookami0210-japan-travel-mcp ; dados: https://huggingface.co/datasets/open-travel/japan-travel-mcp-data/tree/main
11. ★ Mercor — vaga Japanese Linguistic Expert (US$50/h): https://work.mercor.com/explore?listingId=list_AAABodU7yrShFAvmm3ZIg6rN
12. ★ micro1 — vaga Japanese Language Expert (US$20–36/h): https://jobs.micro1.ai/post/b0e8fb90-875e-43dc-b725-15072dee832d
13. Invisible Technologies — avaliação multilíngue com faixa Japanese (Japan): https://labelingjobs.net/jobs/invisible-technologies-ai-personalization-evaluation-expert-multilingual
14. ★ Scale Labs — leaderboard/dataset japonês (1.000 prompts multilíngues): https://labs.scale.com/leaderboard/japanese
15. ★ OpenAI SimpleQA — paper "Measuring Short-Form Factuality in LLMs": https://ar5iv.labs.arxiv.org/html/2411.04368
16. Gasto dos labs com vendors de dados (Surge US$1,2 bi/2024; Mercor; filing Anthropic) — secundário especializado: https://trainearn.ai/giant-ais/which-ai-labs-buy-expert-training-data/ e https://ownyourarchive.com/references/ai-data-broker-market-size/
17. Global-MMLU/MGSM — escopo e saturação (secundário): https://awesomeagents.ai/leaderboards/multilingual-llm-leaderboard/
18. ★ METI/GENIAC — seleção de desenvolvedores (Karakuri, Stockmark "supressão de alucinações", ABEJA, Preferred Elements): https://geniac.meti.go.jp/english/geniac_magazine/pdf/kickoffevents_2_1.pdf ; ciclo 4: https://www.meti.go.jp/english/press/2026/0604_001.html
19. ★ Rakuten Travel — lançamento do agente de IA de hotéis (dados proprietários, set/2025): https://global.rakuten.com/corp/news/press/2025/0922_01.html
20. tripla — escala do tripla Bot/Book (secundário sobre resultados FY2025): https://envalith.com/en/companies/5136/overview
21. NAVITIME — negócio de dados de mobilidade/inbound (LBMA Japan): https://www.lbmajapan.com/en/location-weekly-japan-season4-13/navitime
22. Zenrin — perfil e licenciamento POI (~650 mil registros, 47 prefeituras): https://zenrin-europe.com/ e https://akta.pro/company-profiles/000iyhb/zenrin ; perfil corporativo oficial: https://www.zenrin.co.jp/english/ir/pdf/corporate_profile.pdf
23. Google Places API — preços por tier de campos (US$5–25/1.000 Place Details) e restrições de cache (secundários sobre a tabela oficial): https://imisofts.com/blog/google-places-api-pricing/
24. Appen — perda do contrato Google e queda (secundário com fontes CNBC/Appen): https://www.bankruptbyai.com/case-files/appen-trained-its-replacement
25. Saturação/contaminação de benchmarks (AI Index; fim do reporte do SWE-bench Verified): https://github.com/fractalk/ai-auto-wiki/blob/HEAD/topics/ai-capability-benchmarking.md
26. Turismo inbound 2025 — 42,68 mi visitantes / ¥9,45 tri (JNTO/JTA via imprensa): https://www.nippon.com/en/articles/-/19199
27. ★ ELYZA — model card (uso de JamC-QA/JMMLU; conhecimento japonês via Wikipedia/Wikidata in-house): https://huggingface.co/elyza/ELYZA-Thinking-1.0-llm-jp-4-33b
28. Sakana AI — portfólio de produtos/clientes enterprise (secundário): https://www.aistackcurrent.com/companies/sakana-ai/
29. Appen Japão — crítica a benchmarks e "alucinação confiante" (blog comercial): https://appen.co.jp/blogs/ai-safety-evaluation-llm-red-teaming
30. Scraping gerenciado de Jalan — preços de ryokan a partir de €169/mês (substituto cinzento): https://www.scrapeit.io/travel-and-hospitality-scrapers/jalan
