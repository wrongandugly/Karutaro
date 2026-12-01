# Scale AI — o modelo, o sistema de qualidade, e como aplicar na Againdex

Pesquisa feita em 2026-12-02, com fontes ao vivo: primárias (scale.com, anúncio oficial da transação) primeiro, depois reportagem reputada (AP, Forbes, Bloomberg via terceiros, Sacra, Reuters via terceiros). Cada número vem com fonte e data; o que é estimativa de terceiros ou rumor está marcado como tal.

**Veredito geral:** a Scale não vende "rotulagem" — vende **confiança medida em contrato**: uma fábrica de dados + um sistema de qualidade que transforma "acredite nos nossos dados" em número auditável (taxa de aceitação, SLA, gabarito). É exatamente a peça que a Againdex já tem em embrião (gabarito, citação verbatim, NÃO DIZ, dois acordos) — e a peça que falta à Againdex não é a fábrica (os robôs já são a fábrica), é a **embalagem de venda**: benchmark público, dataset versionado e uma porta de entrada sem vendedor.

---

## 1. O modelo

### 1.1 Fundação (2016)

- Fundada em 2016 por **Alexandr Wang** (19 anos, saiu do MIT depois do primeiro ano; antes, Quora e Addepar) e **Lucy Guo** (saiu de Carnegie Mellon como Thiel Fellow; antes, Quora e Snapchat), no batch de verão 2016 da Y Combinator.
  > "They first pitched an API for human tasks, then focused on labeling camera and lidar data for self-driving car companies."
  > Fonte: https://corpdigest.com/company/scale-ai/founders (consulta 2026-12-02)
- O pitch original era literalmente **"an API for human labor"** ("uma API para trabalho humano"): o cliente mandava dado bruto por API e recebia de volta o dado rotulado por humanos atrás da API. Segundo a Archetypes, a ideia nasceu de observar que as startups de chatbot ao redor precisavam de dado rotulado e de humanos conferindo — mal servidos pelo incumbente, o Amazon Mechanical Turk.
  > "Wang's insight was to stop building a chatbot and instead sell that data and labor."
  > Fonte: https://archetypes.fyi/founders/alexandr-wang (consulta 2026-12-02)
- Primeiro mercado pagante: **carros autônomos** (Cruise foi um dos primeiros grandes clientes; depois Waymo, GM, Toyota, Lyft) — rotulagem de câmera/LiDAR em 3D. Esse trabalho levou a Scale a valuation de US$ 1 bilhão em 2019. Lucy Guo saiu em 2018.
- A virada histórica: em **2019**, a OpenAI usou rotuladores da Scale no trabalho de feedback humano sobre o GPT-2 — o embrião do RLHF. Só a tarefa de sumarização consumiu **60.000 comparações humanas** (número da própria OpenAI, reproduzido em https://okara.ai/blog/scale-ai-revenue-growth). Em agosto de 2023, a Scale virou "parceira preferencial" da OpenAI para fine-tuning do GPT-3.5 (Wikipedia, https://en.wikipedia.org/wiki/Scale_AI).

### 1.2 A escada de produtos (2016 → hoje)

1. **API de rotulagem** (2016–): imagem, vídeo, LiDAR, texto. Núcleo que virou o **Scale Data Engine** — o ciclo collect → curate → annotate → evaluate, com a plataforma **Nucleus** (2020) para gerenciar/versionar datasets.
2. **Redes de contribuidores por nível de habilidade**: **Remotasks** (~2017, visão computacional, trabalho por tarefa em países de custo baixo) e depois **Outlier** (trabalho de linguagem/RLHF com especialistas — gente com diploma avançado em ciência, direito, medicina, código).
3. **RLHF e dados de pós-treino** (2019→): pares prompt-resposta, rankings de preferência, red teaming — virou o coração da receita na era dos LLMs.
4. **Avaliação como produto**: o **SEAL** (Safety, Evaluation and Alignment Lab, laboratório de pesquisa fundado em 2023) publica leaderboards e benchmarks — incluindo o **Humanity's Last Exam**, co-criado com o Center for AI Safety. Em março de 2026 o SEAL foi expandido e rebatizado **Scale Labs** (benchmarks públicos como SWE-Atlas e Voice Showdown). Em outubro de 2025 a oferta já era apresentada em três blocos: **Build AI** (Data Engine), **Apply AI** (GenAI Platform/Donovan) e **Evaluate AI** (Scale Evaluation).
   > "As of October 2025, Scale segments its products into three offerings: Build AI (the Scale Data Engine, the data-labeling and curation business), Apply AI (Scale Donovan and the Scale GenAI platform, for building applications on top of models), and Evaluate AI (Scale Evaluation)."
   > Fonte: https://www.edgepedia.org/scale-ai (consulta 2026-12-02)
5. **Plataforma GenAI empresarial** (Scale GenAI Platform): empresas fine-tunam e avaliam modelos sobre os próprios dados, com humano no circuito.
6. **Governo/defesa**: primeiro contrato com o Departamento de Defesa em 2020; em maio de 2023, o **Donovan** (LLM da Scale) foi implantado na rede classificada do XVIII Airborne Corps — "a primeira empresa de IA" a fazer isso (Wikipedia); em março de 2025, a Scale venceu como contratada principal o **Thunderforge**, o programa-carro-chefe de agentes de IA para planejamento militar do Pentágono, ao lado de Anduril e Microsoft (ValueAddVC, ver §3).

### 1.3 Como vendem

- **Venda enterprise direta, por contrato**, com pilotos: para labs e grandes programas, "a conversa frequentemente se estende a um projeto-piloto, onde uma fatia representativa dos dados é rotulada ou avaliada de ponta a ponta para os dois lados confirmarem vazão, qualidade e preço" (descrição em https://companyview.io/software/scale-ai).
- **Preço por unidade de dado** na ponta self-serve: o produto **Rapid** é pay-as-you-go, sem compromisso mínimo, precificado por unidade rotulada; o **Studio** é o SaaS "faça você mesmo" para quem tem a própria força de trabalho.
  > "Like AWS, Scale charges its customers on usage with two types of plans. One is pay-as-you-go with no minimum commitment and a self-serve platform, priced per data unit labeled."
  > Fonte: https://sacra.com/c/scale-ai/ (consulta 2026-12-02)
- A Sacra descreve a Scale como uma empresa que "monetiza por tarefa, com markup sobre o custo do trabalho", com margem bruta estimada acima de 50% — **estimativa de terceiro, não número oficial** (https://sacra.com/c/scale-ai/).
- Governo: contratos plurianuais e acordos-guarda-chuva (ver §3). Não há tabela pública de preços para o grosso do negócio: **preço é negociado, com SLA de qualidade no contrato** (terceiros descrevem SLAs de acurácia acima de 99% em tarefas complexas de documentos — descrição de terceiro, não documento público da Scale: https://inferensys.com/differences/multimodal-document-ai-and-table-extraction-platforms/document-ai-human-review-platforms/scale-ai-vs-snorkel-flow-data-programming).

---

## 2. O sistema de qualidade — a parte que interessa à Againdex

A própria Scale descreve o sistema em **três níveis** (blog oficial, "How We Engineer World-Class Data at Scale", publicado 2026-06-29, https://scale.com/blog/data-quality):

> "This post details the three levels of quality assurance backing our work: task-level review, which verifies individual annotations; dataset-level evaluation, which gauges a dataset's collective potential to improve model performance; and contributor-level assessment, which measures the skill, integrity, and fit of human annotators."
> Fonte: https://scale.com/blog/data-quality

E o número que resume tudo — a métrica que vira argumento comercial:

> "Producing this data for frontier labs has long been the heart of our work, and today, the labs we work with accept 97% of our data on the first pass."
> Fonte: https://scale.com/blog/data-quality

Os mecanismos, nível a nível:

**Nível 1 — a tarefa (cada item conferido antes de sair).**
- O sistema chama-se **Archie** (Automated Review & Checking with Human-in-the-loop Evaluation): agentes de IA julgam cada anotação contra as regras de qualidade do projeto; humanos cuidam dos casos de borda e definem o padrão.
- **Calibração contra um conjunto de exemplos ideais (= o gabarito deles)**: o "auto-hillclimbing" refina os prompts de avaliação testando-os contra um *dataset de calibração de exemplos ideais* — o juiz automático só entra em produção quando seu julgamento bate com o dos especialistas humanos nas checagens pré-entrega.
  > "Archie uses a process called auto-hillclimbing, an iterative optimization technique that refines evaluation prompts by testing them against a calibration dataset of ideal examples."
  > Fonte: https://scale.com/blog/data-quality
- Nos datasets de raciocínio de nível PhD, o pipeline humano é: tentativa "cega" → revisão "cega" → discussão até consenso → QC final — **"every datapoint receives at least three human touches"** — e uma camada de **autoraters** (debate entre LLMs com juiz) detecta **4× mais respostas incorretas** que um modelo único:
  > "this approach can help us detect four times as many incorrect answers to reasoning problems in our most advanced dataset as using a single model, from 23% to 82%."
  > Fonte: https://scale.com/blog/building_autoraters_for_expert_level_reasoning_data
- Descrições técnicas de terceiros do pipeline clássico de rotulagem acrescentam os outros dois mecanismos canônicos: **consenso** (a mesma tarefa vai para vários anotadores independentes; divergência abaixo do limiar volta para a fila ou escala) e **injeção de itens-gabarito** (*gold-standard injection*: uma fração invisível da fila de cada trabalhador tem resposta conhecida; o desempenho nesses itens gera a nota de acurácia que libera ou bloqueia o trabalhador para tarefas de maior valor), mais **auditoria por amostragem** de um nível revisor separado, que pode disparar re-rotulagem retroativa de lotes (https://codeswiftr.com/blog/scale-ai-engineering-deep-dive/ — descrição de terceiro, não documento oficial).

**Nível 2 — o dataset inteiro (o conjunto presta?).**
Mesmo com cada item certo, o conjunto pode ter buracos. O framework de qualidade de dados da Scale mede diversidade, relevância/naturalidade, dificuldade/similaridade e generalização (inclui detectar *reward hacking*) e combina tudo num **escore composto que prevê o impacto do dataset no modelo do cliente antes do treino** (https://scale.com/blog/data-quality).

**Nível 3 — o contribuidor (quem fez é confiável?).**
Verificação de integridade (detectar resposta gerada por outro LLM, padrões de comportamento de baixo esforço, spam) + um modelo de **encaixe contribuidor-projeto** que casa habilidade comprovada com a tarefa e progride o contribuidor conforme ele prova capacidade (https://scale.com/blog/data-quality).

**A lição estrutural:** a Scale não diz "nossos dados são bons". Ela diz: "nossa taxa de aceitação de primeira é 97%, medida pelo cliente; cada item passa por N toques; o juiz automático é calibrado contra exemplos ideais e auditado". **Qualidade virou número, número virou cláusula, cláusula virou contrato.** É isso que um laboratório compra — não o rótulo, a *medição* do rótulo.

---

## 3. Os números (todos atribuídos e datados)

**A transação Meta (junho de 2025):**
- Em 12 de junho de 2025, a Scale anunciou investimento da Meta de **US$ 14,35 bilhões**, avaliando a Scale em **mais de US$ 29 bilhões**; a Meta ficou com **49% sem direito a voto**.
  > "On June 12, 2025, Scale AI, Inc., the humanity-first AI company, announced a $14.35 billion investment from Meta Platforms, Inc. that values Scale at over $29 billion."
  > Fonte: https://www.wsgr.com/en/insights/wilson-sonsini-advises-scale-ai-on-dollar1435-billion-investment-from-meta.html (escritório que assessorou a Scale; consulta 2026-12-02)
- Wang saiu para liderar os esforços de superinteligência da Meta (Chief AI Officer, chefe do Meta Superintelligence Labs), mantendo assento no conselho da Scale; Jason Droege (CSO) assumiu como CEO interino. Os proventos do investimento foram **distribuídos a acionistas e detentores de equity** — ou seja, boa parte do dinheiro foi liquidez para quem já estava dentro, não caixa de operação (anúncio oficial via WSGR, mesma fonte).
  > "As part of this, we will deepen the work we do together producing data for AI models and Alexandr Wang will join Meta to work on our superintelligence efforts."
  > Fonte: Meta, reproduzido em https://techxplore.com/news/2025-06-meta-major-investment-scale-ai.html (AP, 2025-06-13)
- Antes disso: Series F em maio de 2024, **US$ 1 bilhão** liderado pela Accel, valuation de **US$ 13,8 bilhões** (múltiplas fontes; ex. https://www.revenuememo.com/p/scale-ai-funding). Capital levantado antes da Meta: ~US$ 1,6 bilhão no total.

**Receita (empresa privada; números declarados pela empresa à Forbes em maio de 2026, não auditados):**
- 2022: **US$ 290 milhões** · 2023: **US$ 760 milhões** · 2024: **US$ 870 milhões** · 2025: **pouco menos de US$ 1 bilhão** · expectativa 2026: **acima de US$ 1 bilhão**.
  Fonte: https://valueaddvc.com/blog/how-does-scale-ai-make-money-data-labeling-rlhf-and-the-meta-14-3b-stake (compilando Forbes, consulta 2026-12-02)
- ⚠️ **Divergência registrada:** estimativas de terceiros (Sacra) apontam ~US$ 2 bilhões em 2025 e *run rate* anualizado de US$ 1,5 bilhão no fim de 2024 — acima dos números que a própria empresa declarou depois. Tratar US$ 2 bilhões como **estimativa de terceiro, não confirmada**.
- O negócio de **aplicações** (GenAI Platform/Donovan) chegou a **US$ 200 milhões anualizados** no fim de 2025, segundo a empresa (mesma fonte).

**Governo:**
- Janeiro de 2022: acordo-guarda-chuva de **~US$ 250 milhões** dando a agências federais acesso ao ferramental da Scale (Wikipedia).
- Total de **teto de contratos do Departamento de Defesa acima de US$ 800 milhões** somando os programas (ValueAddVC, mesma fonte acima).
- Mix de receita estimado por terceiros: ~60% rotulagem/RLHF, ~20% governo/defesa, resto plataforma/aplicações — **estimativa, não oficial** (ValueAddVC).

**Escala humana:**
- ~**1.300 funcionários** diretos operando plataformas, clientes e pesquisa (https://www.companyview.io/company/scale-ai — compilação de terceiro).
- **Outlier: mais de 900 mil contribuidores cadastrados, em 50 países, e mais de US$ 500 milhões pagos** — números da própria Outlier reproduzidos em https://seminal.ai/reference/categories/data-labeling-rlhf-human-evaluation-vendors/. A Scale declara ter pago **US$ 1 bilhão a contribuidores no mundo** (declaração da empresa, via https://fundraisingfox.com/companies/scale-ai).
- Clientes nomeados publicamente ao longo da história: **OpenAI, Google, Microsoft, Meta, General Motors, Time**, além do governo dos EUA e do Catar (Wikipedia).

**O custo da transação (a parte que o release não conta):**
- Em poucas horas após o anúncio, **o Google pausou múltiplos projetos com a Scale**, e OpenAI e xAI também pausaram trabalhos, segundo a Business Insider (junho de 2025, via https://www.facebook.com/Insiderinventions/posts/pfbid0vvBqWqqBvxGxvGG3XzxbF4icZvDhs4VHSjzhpJF5UL3kgEaMgtzjQD7JkyRh1hkXl); trackers posteriores registram que **a OpenAI saiu** da base (https://ai-prediction.malacka.cz/impact/scale-ai — marcado como reportado, não confirmado pela Scale).
- Em julho de 2025, a Scale cortou ~14% do quadro (~200 funcionários e ~500 contratados), citando expansão excessiva do negócio de dados generativos (reportado; via https://www.equationseries.com/books/ai/chapters/9/).
- Liderança posterior: reporta-se que **Francis deSouza** assumiu como CEO em agosto de 2026 (múltiplos trackers; não verificado em fonte primária nesta pesquisa).

---

## 4. Por que era defensável — e onde o fosso realmente mora

1. **Não era o dado; era a operação.** Qualquer laboratório *poderia* rotular internamente — e os maiores tentaram. O que não se improvisa é: recrutar, certificar, auditar e pagar centenas de milhares de contribuidores em dezenas de países, com SLA, em semanas. O fosso é **logística de gente + medição de qualidade**, não tecnologia de rotulagem (o Mechanical Turk existia desde 2005 e perdeu exatamente na falta de controle de qualidade).
2. **A medição virou linguagem de contrato.** Taxa de aceitação, escore de dataset, auditoria — o cliente compra um número pelo qual pode cobrar. Isso cria custo de troca: trocar de fornecedor é trocar o *sistema de medição* embutido no seu pipeline de treino.
3. **Estar no meio do fluxo de todos.** A Scale via, de dentro, o que cada laboratório estava tentando melhorar — posição de inteligência de mercado impossível de copiar de fora.
4. **Governo como âncora:** contratos de defesa são longos, com barreiras de credenciamento (redes classificadas) que concorrente novo não atravessa rápido.
5. **A fragilidade embutida — neutralidade.** O fosso dependia de a Scale ser *de todos*. Quando a Meta comprou 49%, os rivais da Meta saíram: **o ativo que valia US$ 29 bilhões incluía a neutralidade, e a transação a destruiu parcialmente em dias.** Lição direta para qualquer empresa de dados: quem compra um pedaço de você pode valer menos que a confiança de todos os outros.

---

## 5. Mapa de aplicação — Scale → Againdex, peça por peça

| Peça da Scale | Ativo Againdex hoje | Estado | O que falta construir |
|---|---|---|---|
| Fábrica de dados (Data Engine) | Frota de robôs no GitHub Actions: leitores de estações (454/1.234 fundas), base de banhos (~1.050), cesta de preços, colhedor multifontes, escritores de análise | **EXISTE — e é melhor que a dela num eixo:** custo marginal zero, sem exército humano | Versionar a saída como *dataset* (snapshot datado, changelog), não só como páginas |
| Gabarito / conjunto de calibração | Gabarito de estações (respostas verificadas usadas para testar os olhos) + citações verbatim com fonte e data em cada ficha | **EXISTE** | Formalizar como "conjunto de calibração público": é o equivalente direto do *calibration dataset of ideal examples* do Archie |
| Consenso / dois acordos | Regra dos dois acordos do colhedor (2 fontes independentes ou o item não decide) | **EXISTE** | Estender a regra como *política de qualidade publicada* do dataset (o "SLA" da Againdex) |
| Auditoria e taxa de aceitação | QA por amostragem do Jarbas; laço de lições (Reflexion com portões: gabarito 3/3, canário de 5 entregas) | **EXISTE, mas não é medido como número público** | Publicar a métrica: ex. "% de fichas com citação verbatim válida", "% de divergências por 100 leituras" — a versão Againdex do "97% first pass" |
| NÃO DIZ como disciplina | Veredito NÃO DIZ nunca chutado; dúvida registrada com evidência e escalada | **EXISTE — é o diferencial** | Virar item de venda: benchmarks de IA quase nunca têm "a fonte não diz" como resposta correta; é o que torna o teste honesto |
| Avaliação / SEAL (leaderboard público) | **NÃO EXISTE** | **FALTA — é o primeiro produto (§6)** | Benchmark Japan Ground Truth + leaderboard público |
| Rede de contribuidores (Outlier) | Robôs + relatos do povo rotulados (QUEM PAGOU DIZ / QUEM FOI DIZ, nunca viram veredito) | **EXISTE em forma robótica** | Manter assim: contribuidor humano em escala é a parte NÃO transferível (§7) |
| Venda enterprise com SLA | Nada | **FALTA, de propósito** | Substituir por porta inbound: amostra grátis + leaderboard + API self-serve (§6) |
| Governo/defesa | Nada (e nada a caminho) | **NÃO SE APLICA** | — |
| Biblioteca de método | `biblioteca/` do Karutaro: pesquisas com veredito + citação + fonte + data | **EXISTE** | É o "caderno de padrões" que a Scale guarda interno; na Againdex pode ser público como prova de método |

---

## 6. O primeiro produto de dados — "Japan Ground Truth" (spec)

**O que é:** um benchmark de perguntas sobre o Japão real que as IAs de hoje erram — políticas de lugares (tatuagem, pet, criança, pernoite), preços conferidos com data, fatos de estações e banhos — cada pergunta com **resposta verificada pela frota, citação verbatim, fonte e data**, incluindo perguntas cuja resposta correta é **"a fonte oficial não diz"**.

**Por que esse produto primeiro:** é a peça SEAL da Againdex. A Scale descobriu que avaliação é a porta de entrada perfeita: não exige que o cliente entregue os dados dele, demonstra a sua qualidade com o *seu* dado, e o leaderboard público faz o marketing sozinho. E é o único produto da escada que nasce 100% do estoque que a frota já tem.

**Formato que comprador espera (padrão da categoria):**
1. **Dataset versionado** (JSONL/CSV): pergunta, resposta de referência, citação, fonte, data da verificação, categoria, nível de dificuldade. Versão v1.0 com changelog — benchmark sério é versionado porque a resposta muda (preço muda, regra muda).
2. **Harness de pontuação aberto** (script que roda o modelo, compara com a referência e devolve acurácia por categoria) — é o que transforma "um arquivo de perguntas" em "infraestrutura de avaliação".
3. **Leaderboard público**: GPT/Claude/Gemini/modelos japoneses × categorias (políticas de lugares / preços / geografia prática), com data da corrida. Cada atualização é um evento público — a máquina de inbound.
4. **Amostra grátis**: 50 perguntas abertas; o conjunto completo licenciado.

**Tamanho de partida:** **300 perguntas** na v1 (não 3.000): 120 de políticas de lugares (do banco de banhos/estações já lido a fundo), 80 de preços com data (cesta + relatos conferidos), 60 de fatos de estações, 40 de "não diz" deliberadas (a categoria que nenhum benchmark tem e que mede alucinação de verdade). Crescer para 1.000 só depois da primeira corrida pública — profundidade verificada vale mais que volume.

**Compradores realistas (nesta ordem de probabilidade):**
1. **Startups de IA de viagem/Japão** e produtos de concierge/roteiro por IA — precisam exatamente deste *ground truth* e não têm frota para construí-lo.
2. **Times de avaliação de modelos com foco em japonês/localização** (labs médios, empresas japonesas de IA) — compram conjuntos de avaliação de nicho.
3. **Agregadores/roteadores de modelos** que publicam comparações por domínio.
4. Labs de fronteira: **não são o primeiro comprador** — ciclo enterprise longo; chegam (se chegarem) pelo leaderboard, não por abordagem.

**A rota sem vendedor (inbound):** leaderboard público com corrida trimestral → amostra grátis com o método aberto (a biblioteca como prova) → página "licencie o conjunto completo / peça um domínio sob encomenda" com formulário (a frota já sabe operar formulário sem login) → a casa Againdex como vitrine permanente da qualidade ("cada número da casa tem fonte e data — o mesmo banco alimenta o benchmark").

---

## 7. Riscos e o que NÃO transfere

1. **Venda enterprise não transfere.** O grosso da receita da Scale nasceu de relacionamento, piloto negociado e contrato com SLA assinado por gente. A Againdex não tem (nem quer) equipe de vendas; por isso a escada começa pelo produto *self-serve/inbound* (benchmark + leaderboard), não pelo contrato. Quem prometer "vender dataset para a OpenAI" no mês 1 está vendendo ilusão.
2. **Operação humana em escala não transfere — e não precisa.** O fosso da Scale era logística de gente; o da Againdex é o oposto: **robôs a custo marginal zero com disciplina de fonte**. Não tentar imitar Outlier; o "contribuidor" da Againdex é a frota + relatos rotulados do povo.
3. **Escala de estoque.** O banco atual (centenas de fichas fundas, ~1.050 banhos na base, séries de preços começando) é **profundo e estreito** — vale como benchmark de nicho e prova de método, não como "dataset de treino" em volume. O valor está na *taxa de erro que ele expõe*, não no tamanho.
4. **A lição da neutralidade.** Se um dia um único comprador grande quiser exclusividade ou participação, o caso Scale ensina o preço: os outros clientes fogem em dias. Para a Againdex, a regra prática é: **licenciar para todos, exclusividade nunca** (ou só por domínio/tempo com os olhos abertos).
5. **Cuidado legal — fato × republicação (da auditoria de 2026-12-01, commit a588036):**
   - **Fatos são livres**: preço conferido, política publicada, número oficial — podem compor dataset próprio com crédito. MLIT e e-Stat exigem as **frases fixas de crédito palavra por palavra** onde o dado deles é usado; MAFF/ANRE são PDL1.0 com citação.
   - **Conteúdo alheio não é o produto**: texto de review de OTA, fotos e descrições de Jalan/Rakuten/Booking **não** entram no dataset — entram os **fatos extraídos e a nossa verificação** (a camada Againdex), com fonte e data. A Booking, aliás, é parede anti-robô e a Agoda é casca JS: nem tecnicamente nem juridicamente são minas de conteúdo.
   - **O dataset envelhece**: preço e regra mudam; benchmark vendido sem data de verificação e sem ciclo de re-conferência vira passivo. A vigia da frota é o mecanismo de frescor — e deve constar do produto ("re-conferido em").
6. **O risco de palco:** um leaderboard público que expõe erro de modelo grande atrai atenção — inclusive contestação. Mitigação embutida no desenho: cada resposta tem citação verbatim + fonte + data; erro nosso se corrige em público com changelog (a casa já opera assim).

---

## 8. Esboço de 90 dias (se o pivot for a prioridade)

**Dias 1–30 — Medir e embalar o que já existe.**
- A frota congela a v1 do banco como *dataset versionado* (snapshot + changelog) das fichas fundas já verificadas.
- Jarbas define a **política de qualidade publicada** (dois acordos, citação verbatim, NÃO DIZ, re-conferência) — o "SLA" da Againdex, em página própria.
- Construir o **conjunto de 300 perguntas** do Japan Ground Truth a partir do banco (robôs extraem; Jarbas audita por amostragem, como no gabarito).
- Métrica pública nº 1 no ar: taxa de fichas com citação válida e divergências/100 leituras.

**Dias 31–60 — A primeira corrida.**
- Harness de pontuação aberto; primeira corrida com os modelos acessíveis (APIs gratuitas/baratas primeiro) e **leaderboard público v1** no ar, ligado à casa.
- Amostra grátis de 50 perguntas publicada com o método aberto.
- A casa ganha a página "os dados por trás da casa" apontando para o benchmark (vitrine → prova → produto).

**Dias 61–90 — A porta de dados.**
- Página de licenciamento com formulário (completo sob encomenda por domínio: ex. "todas as políticas de onsen de Nagano, re-conferidas").
- Segunda corrida do leaderboard (virar ritual trimestral desde já) + primeiro domínio sob encomenda montado pela frota como demonstração (um domínio completo, publicado como estudo de caso).
- Decisão com dados: se o leaderboard trouxer procura real, o degrau 2 (API/feed licenciado) entra no plano; se não trouxer, o benchmark continua como ativo de marketing da casa e nada se perdeu — a frota seguiu construindo o banco.

---

## Fontes (consultadas em 2026-12-02)

Primárias:
- Scale AI, "How We Engineer World-Class Data at Scale" — https://scale.com/blog/data-quality
- Scale AI, "Building Autoraters" — https://scale.com/blog/building_autoraters_for_expert_level_reasoning_data
- Anúncio da transação (via Wilson Sonsini, assessor da Scale) — https://www.wsgr.com/en/insights/wilson-sonsini-advises-scale-ai-on-dollar1435-billion-investment-from-meta.html

Reportagem e compilações (com os números atribuídos no texto):
- AP via TechXplore — https://techxplore.com/news/2025-06-meta-major-investment-scale-ai.html
- ValueAddVC (compila Forbes/Bloomberg) — https://valueaddvc.com/blog/how-does-scale-ai-make-money-data-labeling-rlhf-and-the-meta-14-3b-stake
- Sacra — https://sacra.com/c/scale-ai/
- RevenueMemo (rodadas e valuations) — https://www.revenuememo.com/p/scale-ai-funding
- Wikipedia, "Scale AI" — https://en.wikipedia.org/wiki/Scale_AI
- Edgepedia — https://www.edgepedia.org/scale-ai
- Seminal.ai (Outlier: contribuidores) — https://seminal.ai/reference/categories/data-labeling-rlhf-human-evaluation-vendors/
- Codeswiftr (descrição técnica de terceiro do pipeline de qualidade) — https://codeswiftr.com/blog/scale-ai-engineering-deep-dive/
- CorpDigest / Archetypes (fundação) — https://corpdigest.com/company/scale-ai/founders · https://archetypes.fyi/founders/alexandr-wang

**Não verificado nesta pesquisa:** preço contratual típico por projeto enterprise (não público); headcount exato atual (só compilações de terceiros, ~1.300); a nomeação de Francis deSouza como CEO em 2026 (reportada por trackers, sem fonte primária aberta); receita 2025 de US$ 2 bilhões (estimativa Sacra, contradita pelos números que a empresa declarou à Forbes).
