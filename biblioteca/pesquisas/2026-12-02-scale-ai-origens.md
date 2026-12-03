# Scale AI — Fundação e História Inicial (2016–2020)

> **Arquivo da biblioteca do Karutaro** (regra do Fabricio, 2026-11-27: toda pesquisa ensina o robô). Pesquisa profunda feita em **2026-12-02**, com fontes primárias e reputadas consultadas ao vivo — o post de lançamento no Product Hunt (29 jun. 2016) lido na íntegra, Y Combinator, TechCrunch, Forbes, Contrary Research, Index Ventures. Arquivado em 2026-12-03; o relatório completo segue sem cortes.

**Veredito:** a Scale nasceu em 2016 de um pivô de uma semana — Wang e Guo (que se conheceram no Quora) abandonaram no meio do batch da YC uma ideia de chatbot para médicos e lançaram uma **"API for human labor"** (US$ 0,50 fixos por chamada, 10 grátis), puxada pela demanda de veículos autônomos (Cruise, primeiro grande cliente segundo o relato retrospectivo do próprio Wang). A Remotasks foi criada **dentro** da Scale em 2017 — não é spin-out. Escada documentada: Série A US$ 4,5M (2017, Accel) → B US$ 18M (2018, Index) → C US$ 100M (2019, Founders Fund, >US$ 1 bi) → D US$ 155M (dez. 2020, Tiger, >US$ 3,5 bi, break-even); receita cresceu 15× em um ano até ago. 2018, **sem número absoluto pré-2020 em fonte reputável**. O relatório separa o documentado da lenda: a câmera na geladeira era para monitorar leite/estoque — o "iogurte roubado" é embelezamento **não verificado**.

---

## Resumo

A Scale AI foi fundada em **2016, em São Francisco, por Alexandr Wang (19 anos, ex-MIT, ex-Quora/Addepar) e Lucy Guo (21 anos, ex-Carnegie Mellon, Thiel Fellow, ex-Quora/Snapchat)**, que se conheceram trabalhando no Quora. A empresa passou pelo **Y Combinator Summer 2016 (S16)** com um cheque padrão relatado de **~US$ 120 mil**.

A ideia original **não era rotulagem para carros autônomos**. Depois de abandonar, no meio do batch, uma ideia ligada a agendamento/chatbot para médicos, os fundadores lançaram — em cerca de uma semana, segundo o próprio Wang — uma **“API for human labor”**: com uma linha de código, um desenvolvedor enviava uma tarefa manual (transcrição, categorização, ligação telefônica, extração) e recebia o resultado feito por humanos contratados e controlados pela Scale. No lançamento no Product Hunt, em **29 de junho de 2016**, os endpoints custavam **US$ 0,50 fixos por chamada**, com 10 requisições grátis.

O pivô decisivo foi de demanda, não de plano: empresas de **veículos autônomos (AV)** — que precisavam de volumes enormes de imagens de câmera e LiDAR rotulados com precisão — viraram o “killer use case”. Wang disse à TechCrunch em 2018: *“This sub-segment of AI, autonomous vehicles, really took off after we launched, and that segment has been the killer use case for us.”* A Cruise, contatada após o lançamento no Product Hunt por intermédio da rede YC, teria sido o primeiro cliente grande, segundo relato retrospectivo de Wang no podcast da YC.

O crescimento documentado é rápido e mensurável pelos marcos públicos: receita crescendo **15× em um ano até agosto de 2018**, com “múltiplos milhões de dólares” vindos de clientes individuais; **~10.000 contractors em 2018 → ~30.000 em 2019**; **~100 funcionários em 2019 → 200 em dezembro de 2020**; e a escada de financiamento **US$ 4,5M (Série A, 2017, Accel) → US$ 18M (Série B, 2018, Index Ventures) → US$ 100M (Série C, 2019, Founders Fund, valuation >US$ 1 bilhão) → US$ 155M (Série D, dezembro de 2020, Tiger Global, valuation >US$ 3,5 bilhões, empresa “break-even”)**.

Em 2017 a Scale criou a **Remotasks**, sua plataforma própria de crowdwork — **não um spin-out independente** — para recrutar, treinar e controlar rotuladores, sobretudo no Sudeste Asiático e na África (Filipinas desde 2017; entidade local Smart Ecosystem Philippines em 2019; também Quênia e Venezuela nas descrições posteriores).

> **Como ler este relatório:** cada seção separa o que está **documentado** em fonte primária ou reputável daquilo que é **lenda não verificada** — repetido em blogs, redes sociais e agregadores, mas sem respaldo nas fontes primárias/reputáveis consultadas. Datas de publicação são dadas quando conhecidas.

---

## Findings

### 1. Os fundadores e a faísca

#### Alexandr Wang — documentado

- Nasceu em **1997**, filho de físicos imigrantes chineses que trabalhavam no **Los Alamos National Laboratory**, em Los Alamos, Novo México. Cresceu em ambiente de física/matemática e competiu em olimpíadas nacionais de matemática e programação. *(Forbes, perfil de Wang — versão republicada/sintetizada em Forbes Europe, 30 nov. 2026, remetendo ao perfil original da Forbes de 2022; Contrary Research, relatório sobre a Scale)*
- Antes da faculdade, trabalhou como engenheiro de software na **Addepar** (fintech) e no **Quora** — segundo a Forbes, já aos **17 anos** estava em Silicon Valley codando em tempo integral; o fundador do Quora, Adam d’Angelo, o aconselhou sobre faculdade (“quatro anos é superestimado, mas dois é subestimado”, na paráfrase da Forbes).
- Entrou no **MIT em 2015** para estudar ciência da computação / machine learning. A Contrary Research, citando a Index Ventures, afirma que ele teve **notas perfeitas no primeiro ano**. **Largou o MIT após um ano, aos 19 anos, em 2016**, para fundar a Scale. *(Contrary Research; Forbes)*
- Na entrevista retrospectiva da Y Combinator (*Light Cone*, 2025, transcrição consultada), Wang conta que trabalhou no Quora em **2014–2015**, frequentou acampamentos de verão da comunidade racionalista da Bay Area ligados a nomes que depois seriam centrais em IA/segurança de IA (ele cita Paul Christiano), e que já aos ~16 anos foi exposto à ideia de que IA seria “a coisa mais importante” da sua geração.

#### Lucy Guo — documentado

- Nasceu em **1994**, criada em Fremont, Califórnia, filha de engenheiros eletricistas imigrantes chineses; aprendeu a programar sozinha ainda criança/adolescente. *(Forbes/Wikipedia, via sínteses consultadas)*
- Estudou **ciência da computação e interação humano-computador na Carnegie Mellon University**. Recebeu a **Thiel Fellowship** — bolsa de **US$ 100 mil** de Peter Thiel condicionada a abandonar a faculdade — e **largou a Carnegie Mellon em 2014**. *(Contrary Research, citando Forbes e Thiel Fellowship; Forbes)*
- A Contrary acrescenta um detalhe pouco repetido: **a primeira empresa de Guo fracassou por questões legais ligadas a entrega de comida feita em cozinhas não comerciais**. Depois, ela estagiou no **Facebook** e trabalhou como **designer de produto no Quora e no Snapchat** — onde é descrita em várias fontes como a **primeira designer mulher do Snapchat**, tendo trabalhado no Snap Maps. Na Scale, Guo liderou **operações e design de produto** (seu título em página da equipe arquivada em 2017 era COO, segundo compilação de registros primários).

#### Como se conheceram

- **Wang e Guo se conheceram trabalhando no Quora.** Isso é consistente em praticamente todas as fontes reputáveis: Contrary Research (“Wang and Guo met working together at Quora and conceived the idea for Scale AI shortly thereafter”), Forbes e Fortune. Não há, nas fontes consultadas, uma versão concorrente crível do encontro.

#### A faísca / insight original — duas histórias que se complementam (e uma lenda)

Há **duas narrativas de origem documentadas**, e elas não são idênticas:

1. **A geladeira (versão Index Ventures / Contrary).** No MIT, Wang quis resolver um problema banal — saber quando repor a geladeira — e construiu uma **câmera dentro da geladeira para avisar quando o leite estava acabando**. Percebeu que não havia dados suficientes/organizados para treinar o sistema para quantificar o conteúdo, e que seus colegas também não construíam produtos de IA por falta de dados bem organizados. Daí a extrapolação: **o gargalo da IA não era o algoritmo, era o dado rotulado**. *(Contrary Research, citando perfil da Index Ventures)*
2. **A dor do produto anterior (versão contemporânea, 2016).** No lançamento no Product Hunt (29 jun. 2016), o próprio Wang escreveu que a ideia nasceu da frustração com o produto anterior, que **dependia de agendar manualmente consultas com médicos**, e da constatação de que setores inteiros (saúde, governo, viagens) eram “tech backwards” e dependiam de telefone — inacessíveis via internet/API. A Scale “começou como uma API para alimentar chatbots” e virou algo mais geral. *(Product Hunt, post de Alexandr Wang, 29 jun. 2016 — fonte primária contemporânea)*

O insight formulado pela empresa na Série C (blog da Scale, 5 ago. 2019) amarra as duas: *“a performance de um sistema de IA depende mais dos dados do que do algoritmo — na maioria dos casos, sem dado rotulado, não há modelo”*, e engenheiros diziam que obter dado rotulado era a parte mais difícil de construir um modelo.

> **⚠️ Lenda não verificada — “o iogurte roubado”:** a versão viral de que colegas de quarto **roubavam o iogurte** de Wang e que ele instalou a câmera para **pegar o ladrão** aparece em vídeos/posts recentes de redes sociais (2025–2026), não no perfil da Index/Contrary, que fala em **repor leite/estoque**. Trate “roubo de iogurte” como **embelezamento não verificado**, não como fato documentado.

---

### 2. O nascimento (2016): Y Combinator e o produto original

#### Quando e onde

- **Fundada em 2016, em São Francisco**, por Wang e Guo, **através do Y Combinator — batch Summer 2016 (S16)**. *(Y Combinator, diretório de empresas: Scale no Summer 2016; TechCrunch, 7 ago. 2018: “debut in July 2016 as part of YC’s summer cohort”)*
- **Data exata de incorporação:** agregadores citam “junho de 2016” / “1º de junho de 2016”, mas **nenhuma fonte primária consultada fixa o dia**. O marco público verificável é a sequência de junho–julho de 2016 abaixo. Marcar “junho de 2016” como **provável, dia exato não verificado**.

#### A ideia com que entraram — e o pivô dentro do batch

- Wang conta, retrospectivamente (YC *Light Cone*, 2025), que aplicou ao YC na mini-onda de **chatbots de 2016**, com uma ideia inicial ligada a **médicos** — descrita em algumas sínteses como “chatbots para médicos” e em outras como um **app de agendamento/booking de médicos**. As duas descrições circulam; o ponto comum e documentado no Product Hunt é que o produto anterior **dependia de trabalho manual de agendamento com médicos** e esbarrava na impossibilidade de escalar esse trabalho humano.
- **No meio do batch, pivotaram.** Wang: eles perceberam que aqueles chatbots/startups precisavam, na verdade, de **esforço humano e dado rotulado** para funcionar e ser verificado — e que o incumbente para isso, o **Amazon Mechanical Turk, era doloroso de usar**. Em vez de construir mais um chatbot, decidiram **vender o trabalho humano/dado** de que todos precisavam.
- Registraram o domínio **scaleapi.com** e, **cerca de uma semana depois**, lançaram no Product Hunt. *(YC Light Cone, 2025; Product Hunt, 29 jun. 2016)*

#### O lançamento público — o que o primeiro produto realmente fazia

**Y Combinator, 26 de julho de 2016 — “Scale is an API for human labor”** (entrevista de lançamento, fonte primária):

- Empresas podiam enviar, por API, **tarefas manuais como extração de dados, ligações telefônicas e categorização** para contractors humanos.
- A promessa diferenciadora: **a Scale contratava os próprios contractors e fazia o controle de qualidade**, para que o cliente pudesse “confiar na primeira resposta” — em oposição ao marketplace aberto e ruidoso do Mechanical Turk.

**Product Hunt, 29 de junho de 2016 — “Scale – Get human tasks done with just one line of code”** (fonte primária contemporânea, aberta e lida na íntegra):

- Posicionamento: *“Power any feature in your app with an on-demand fleet of human taskworkers”* — humanos sob demanda, terceirizando microtarefas como **Image Annotation, Audio Transcription, OCR Transcription, Categorization, Comparison e Data Collection**.
- Wang, no post: *“Right now, we support transcription, categorization, and phone calling in our API, and we plan to expand it as we see use cases.”* Contato direto e founder-led: `alex@scaleapi.com`.
- **Preço documentado:** Lucy Guo, respondendo a um usuário: *“Our current endpoints are $0.50 flat. We’re working on custom pricing for newer endpoints.”* Wang confirmou os **US$ 0,50 fixos por chamada de API**. Para volume alto (um usuário citou 20 mil/mês), Guo ofereceu **preço customizado** por e-mail.
- **Degustação:** Guo: *“We’re currently giving 10 requests free.”*
- **Anti-MTurk explícito:** Guo: *“MTurk is 40% spam. We ensure quality by hiring our own contractors and screening them for quality.”* (O “40% spam” é afirmação da fundadora no lançamento — **não uma estatística auditada**; registre como pitch, não como dado.)
- Casos inesperados já no lançamento: empresas de setores “atrasados” tecnologicamente (governo, viagens) que dependiam de **telefone** — por exemplo, ligar para confirmar horários de funcionamento ou avisar um dropshipper de um pedido.

Portanto, o modelo de preço inicial era **por tarefa/chamada de API (pay-per-call), com preço de tabela simples e negociação por volume** — muito diferente do modelo posterior, de contratos enterprise de seis/sete dígitos e **sem tabela pública** (a página de pricing atual da Scale apenas agenda uma conversa, conforme verificações de 2026 citadas em análises de pricing).

#### Primeiros casos de uso

Documentados para 2016–2018 (TechCrunch, ago. 2018, descrevendo a fase inicial): **categorização/moderação de conteúdo, comparação, transcrição e ligações telefônicas**, além de anotação de imagem. A TechCrunch resume: a Scale se apresentou na estreia como “uma alternativa mais inteligente ao Mechanical Turk”, para demandas de IA que exigiam interação e nuance além da microtarefa típica.

> **O que não se sabe:** nem a entrevista do YC nem o SaaStr (2019) **nomeiam a primeira conta pagante**. Qualquer lista que afirme “o primeiro cliente foi X” sem citar contrato/documento da época deve ser tratada como não verificada — com uma exceção parcial: a Cruise como primeiro cliente *grande* (ver seção 3).

---

### 3. O pivô para dados: veículos autônomos

#### Quando e por quê

- O pivô **não tem uma data de anúncio**; ele emerge entre o segundo semestre de 2016 e 2018, puxado pela demanda. A cronologia publicada da própria Scale (citada em análises GTM) coloca **rotulagem de visão computacional já em 2016** e um **data engine de sensor fusion em 2017**.
- Wang à TechCrunch (7 ago. 2018): o segmento de AV **“decolou depois que lançamos”** e foi o *killer use case*. A lógica: carros autônomos geram volumes gigantescos de vídeo e LiDAR; cada pedestre, ciclista, placa e faixa precisa ser rotulado para treinar percepção; e o padrão de qualidade é de segurança — confundir um saco de papel com um pedestre (exemplo recorrente da Forbes) não é erro aceitável.
- Wang, retrospectivamente (YC, 2025): **“nos primeiros três anos, foco total”** em dados para empresas de carros autônomos.

#### Cruise: o cliente que puxou o pivô — documentado como relato do fundador

- Segundo Wang no podcast da YC (*Light Cone*, 2025) e sínteses desse episódio: **um ex-fundador YC que trabalhava na Cruise viu o lançamento no Product Hunt, procurou a Scale, e a Cruise rapidamente se tornou o maior cliente inicial**, puxando a empresa para a rotulagem de direção autônoma como primeira vertical.
- Isso é **relato retrospectivo do próprio fundador em fonte primária (YC)** — crível como história da casa, mas **não corroborado por um documento contemporâneo de 2016** nas fontes consultadas. Classifique como “documentado como declaração de Wang”, não como contrato verificado.

#### Primeiros clientes AV — quem está realmente documentado, e quando

| Cliente | Documentado em | Observação |
|---|---|---|
| **GM Cruise** | Index Ventures / release Série B, 7 ago. 2018; TechCrunch, ago. 2018 | Listado como “General Motors (Cruise)” |
| **Lyft** (incl. divisão de direção autônoma, depois Level 5) | Index, ago. 2018; TechCrunch 2018 e 2019; blog Scale Série C, 2019 | Executivo da Lyft à Wired (citado em sínteses): *“Scale is basically providing the ground truth for our perception systems”* — Anantha Kancherla, head de software de direção autônoma da Lyft |
| **Zoox** | Index/TechCrunch, ago. 2018 | — |
| **Nuro** | Index/TechCrunch, ago. 2018; blog Scale, 2019 | — |
| **Voyage** | Index/TechCrunch, ago. 2018 | — |
| **nuTonomy** | Index/TechCrunch, ago. 2018 | ✅ Confirmado — não é lenda |
| **Embark** | Index/TechCrunch, ago. 2018 | Caminhões autônomos |
| **Pony.ai, Starsky Robotics** | Wired, 2018 (via sínteses secundárias que citam a Wired) | Não aparecem no release da Index; atribuir à Wired, não à Index |
| **Waymo / Alphabet** | TechCrunch, ago. 2019 (lista de clientes); Forbes (clientes em 2018 incluíam “Alphabet”) | ⚠️ **Não** está na lista AV de ago. 2018 da Index/TechCrunch. Documentado com segurança **a partir de 2019**. Não afirme “Waymo foi cliente fundador em 2016” sem fonte da época |
| **Toyota Research Institute** | Robot Report/SiliconANGLE sobre a Série C, ago. 2019; TechCrunch dez. 2020 (Toyota) | Testemunho de Adrien Gaidon (TRI) sobre vantagem em direção automatizada circula em materiais da Scale |
| **Uber** | Robot Report, ago. 2019; Forbes (clientes 2018) | Aparece em listas de 2019 |
| **Tesla** | — | ❌ **Não aparece em nenhuma lista reputável de 2016–2020 consultada** (Index, TechCrunch 2018/2019/2020). Alegações de “Tesla cliente inicial” em blogs = **não verificadas** |

Fora de AV, já em 2018–2019 estavam documentados **Airbnb e Pinterest** (busca visual/recomendação — TechCrunch, 2018), e em 2019 **OpenAI e Airbnb** ao lado de Lyft/Waymo (TechCrunch, Série C). Um marco subestimado: em **2019 a OpenAI usou rotuladores da Scale para fine-tuning do GPT-2 com feedback humano** — o artigo da OpenAI afirma “We use Scale AI to collect labels” (citado em sínteses que remetem ao paper). Wang confirma (YC, 2025): trabalho com modelos de linguagem da OpenAI começou em **2019**; trabalho com o **Departamento de Defesa dos EUA, em 2020**.

#### Como o “data engine” funcionava no início

Documentado (TechCrunch 2018; blog Scale 2019):

1. **Entrada via API:** o cliente enviava dados brutos, não rotulados, pelos endpoints da Scale — serviços nomeados em 2018: **Semantic Segmentation, Image Annotation e Sensor Fusion** (este último combinando dados de **LiDAR e RADAR** dos clientes).
2. **Combinação ML + humanos:** a Scale usava **machine learning para pré-rotular/assistir** e humanos para o julgamento final. Formulação do blog da Série C (2019): *“Developers use our API to send their raw data to our platform. We then use a combination of machine learning and human insight to label and annotate this data [and pass back] high-quality ground truth data.”*
3. **Seleção e treinamento de contractors por algoritmo:** Wang à TechCrunch (2018): *“We have built a bunch of algorithms and AI to vet and train contractors… we provide feedback and determine if they are getting good enough to do the work, and… our algorithms go through what they are doing and verify the work against our models.”*
4. **Silos e confidencialidade como feature de venda:** para clientes de AV, paranoicos com dados, a Scale garantia **não compartilhar dados entre silos nem vender dados a terceiros**, e em casos sensíveis usava **centros controlados**, com máquinas e acesso controlados pela Scale. Para clientes de web pública (Pinterest/Airbnb), usava uma pool mais ampla de contractors.
5. **Resultado mensurável anunciado em 2018:** **200.000 “milhas de dados”** de carros autônomos já anotadas.

---

### 4. Remotasks e a força de trabalho de rotulagem

#### O que foi, quando — e o que não foi

- **Criada/estabelecida em 2017 pela Scale AI** como sua **plataforma de crowdworking** para produzir dados rotulados de machine learning, com foco em **visão computacional e veículos autônomos**. *(Wikipedia, remetendo a Wired/Washington Post; múltiplas fontes secundárias consistentes: “Scale launched Remotasks in 2017”)*
- **Correção importante:** a Remotasks **não foi um spin-out** no sentido de empresa separada/independente que depois foi adquirida. Nas fontes reputáveis, ela nasce **dentro** da Scale, como **subsidiária/plataforma própria** — o braço de oferta de trabalho (recrutamento, treinamento, pagamento por tarefa) do mesmo data engine cuja demanda era a API da Scale. Se alguma fonte chamar a Remotasks de “spin-off”, trate como imprecisão, salvo documento societário em contrário (nenhum foi encontrado).
- Em **2019**, a Scale constituiu nas Filipinas a **Smart Ecosystem Philippines Inc. (SEPI)** para operar a Remotasks no país. Trabalhadores filipinos já atuavam na plataforma **desde 2017**. *(Washington Post, investigação de 2023 sobre trabalhadores filipinos, via republicação; Wikipedia)*

#### Como o modelo funcionava

- **Recrutamento global de baixo custo:** trabalhadores no **Sudeste Asiático e na África** (descrições consolidadas), com países recorrentemente documentados em reportagens posteriores: **Filipinas, Quênia e Venezuela**. O pagamento era **por tarefa (piece rate)** — de centavos a alguns dólares por tarefa, conforme complexidade, nas descrições de 2023 (The Verge/NY Magazine; Washington Post). **Não projete esses valores de 2023 para 2017 sem ressalva.**
- **Treinamento em “bootcamps”:** a reportagem da The Verge (Josh Dzieza, jun. 2023, “AI Is a Lot of Work”) descreve, para **2019 em Nairóbi**, um instrutor que rodava **bootcamps de anotação com turmas de ~50 recrutas a cada duas semanas**, com **mais da metade desistindo** antes do fim; depois do bootcamp, os aprovados trabalhavam de casa, em projetos com codinomes, sem saber para qual cliente final trabalhavam. É reportagem retrospectiva reputável — boa para o modelo, com a ressalva de ser memória de entrevistados.
- **Funil de qualidade:** curso/teste de qualificação não remunerado ou introdutório, tarefas de treinamento, revisão por pares/revisores e checagens algorítmicas (o mesmo sistema descrito na seção 3). Trabalhadores que passavam treinavam e revisavam os seguintes — “há trabalhadores fazendo a rotulagem, e outros treinando-os e checando o trabalho” (Rest of World, reportagem sobre Venezuela/Filipinas/Quênia).
- **Escala da força de trabalho (funcionários vs. contractors) — números documentados:**

| Momento | Funcionários (full-time) | Contractors/rotuladores |
|---|---|---|
| Ago. 2018 (TechCrunch/Wired via sínteses) | **~35** (número atribuído à Wired) | **~10.000** (TechCrunch) |
| Ago. 2019 (TechCrunch/Bloomberg) | **~100** | **~30.000** |
| Dez. 2020 (TechCrunch) | **200** (plano: ~350 até o fim de 2021) | “dezenas de milhares” |

- **Tensão documentada desde cedo:** reportagens de 2023 (Washington Post, The Verge) — fora do recorte 2016–2020, mas sobre práticas com raízes nesse período — documentaram queixas de **pagamentos baixos, atrasados ou retidos e poucos canais de recurso** nas Filipinas, e a crítica de que a Remotasks **obscurecia sua afiliação à Scale**. A Scale respondeu ao Post que o sistema de pagamento “está continuamente melhorando” e que atrasos são “exceedingly rare”. Registre os dois lados; **não há, nas fontes consultadas, uma investigação equivalente publicada ainda em 2016–2020**.

---

### 5. Dinheiro inicial: seed e rodadas

Todas as rodadas abaixo estão **confirmadas** — os valores que a missão trazia como hipótese estão corretos, com dois ajustes de data (a Série A foi anunciada em **julho de 2017**, embora a participação da Accel seja às vezes datada de maio de 2017; e a Série B **fechou em maio de 2018**, segundo a PitchBook via TechCrunch, mas foi **anunciada em 7 de agosto de 2018**).

| Rodada | Data (anúncio) | Valor | Líder | Outros investidores documentados | Valuation | Fonte principal |
|---|---|---|---|---|---|---|
| **Seed / YC** | Verão de 2016 | **~US$ 120 mil** | Y Combinator | — (cheque padrão do YC à época; a contrapartida de ~7% é a estrutura padrão do YC, citada em agregadores — não confirmada em documento da Scale) | Não divulgado | Contrary Research (citando Crunchbase); YC |
| **Série A** | **16 jul. 2017** | **US$ 4,5M** | **Accel** (Dan Levine entra no board) | Y Combinator, Greg Brockman, Nat Friedman, Ilya Sutskever, Guillermo Rauch (listas de investidores) | Não divulgado | Blog da Scale “Announcing Our Series A With Accel”, 16 jul. 2017 (via compilações que o citam); Accel |
| **Série B** | **7 ago. 2018** (fechamento: maio/2018, PitchBook) | **US$ 18M** | **Index Ventures** (Mike Volpi entra no board) | Accel, Y Combinator, Drew Houston, Justin Kan | **US$ 93,5M post-money** (PitchBook, via TechCrunch — Wang não comentou) | TechCrunch, 7 ago. 2018; release Index Ventures/GlobeNewswire, 7 ago. 2018. **Total levantado até aqui: US$ 22,7M** (TechCrunch) |
| **Série C** | **5 ago. 2019** | **US$ 100M** | **Founders Fund** (Peter Thiel) | Accel, Coatue, Index, Spark, Thrive, Kevin Systrom, Mike Krieger, Adam d’Angelo | **>US$ 1 bilhão** (unicórnio) | Blog da Scale, 5 ago. 2019; TechCrunch, 5 ago. 2019 (citando Bloomberg p/ valuation) |
| **Série D** | **1º dez. 2020** | **US$ 155M** | **Tiger Global** | — | **>US$ 3,5 bilhões** post-money | TechCrunch, 1º dez. 2020 |

Notas:

- Wang disse à TechCrunch na Série C que, idealmente, aquela seria “a última captação” — não foi: 16 meses depois veio a Série D, com valuation ~3,5× maior.
- Peter Thiel, na Série C: *“AI companies will come and go… Scale AI will last over time because it provides core infrastructure to the most important players in the space.”* (Founders Fund, via TechCrunch)
- Mike Volpi (Index), na Série B: a Scale tinha potencial de ser *“the fabric that connects and powers the Artificial Intelligence world”* e, em AV, estava posicionada para dominar a anotação *“regardless of which players ultimately come out on top”* — a tese “pás e picaretas” / vender para todos os lados da corrida.

---

### 6. Números de crescimento inicial, 2016–2020

**Receita — o que é documentado (e o que não é):**

- A Scale **nunca publicou receita auditada** nesse período. Os únicos dados contemporâneos são:
  - **Ago. 2018:** receita cresceu **15× nos 12 meses anteriores**; clientes individuais geravam **“múltiplos milhões de dólares”** de receita. *(TechCrunch, Série B)*
  - **Dez. 2020:** empresa **“break-even”** (equilibrada, sem queimar caixa), segundo Wang à TechCrunch/CNBC; e a receita anualizada teria **mais que dobrado ano a ano no 3º trimestre de 2020** (declaração de Wang à CNBC, sem valor absoluto, via sínteses).
- ⚠️ **Não verificados para 2016–2020:** tabelas de agregadores que atribuem valores fechados de receita a 2016–2019 (ex.: “US$ X milhões em 2018”) **não têm fonte primária** nas pesquisas feitas. Os primeiros valores absolutos reputáveis são posteriores (ex.: ~US$ 250M de run rate no início de 2022, segundo a Forbes, em retrospectiva). **Não cite receita absoluta pré-2020 como fato.**

**Outros indicadores documentados:**

- **Volume:** 200.000 milhas de dados de AV anotadas (ago. 2018).
- **Clientes nomeados por ano:** 2018 — Cruise, Lyft, Zoox, Nuro, Voyage, nuTonomy, Embark, Airbnb, Pinterest. 2019 — + Waymo, OpenAI, Toyota Research Institute, Uber, Nuro. 2020 — + GM e Toyota como montadoras, Nvidia, DoorDash, e **governo** como vertical nova (TechCrunch, dez. 2020).
- **Reconhecimento:** Wang e Guo na lista **Forbes 30 Under 30 de 2018**.
- **Produto além da rotulagem:** em 2020 a Scale lançou discretamente o **Nucleus** — plataforma de organização/curadoria/teste de datasets, descrita por Wang como “o Google Photos para datasets de machine learning” e “o primeiro produto do nosso futuro” — e fez sua **primeira aquisição, a Helia** (startup de 4 pessoas, vídeo em tempo real/redes neurais), para apoiá-lo. *(TechCrunch, dez. 2020)*
- **Valuation:** ~US$ 93,5M (2018, PitchBook) → >US$ 1B (2019) → >US$ 3,5B (2020).

---

### 7. Como vendiam sem uma máquina de vendas

O padrão documentado é **founder-led + developer-first + land-and-expand dentro de poucas contas desesperadas**:

1. **API-first / self-serve como porta de entrada.** O produto nasceu para ser chamado por código, com 10 chamadas grátis e preço de US$ 0,50 — um engenheiro podia testar sem falar com vendas. O e-mail do fundador estava no post de lançamento. Isso é o oposto de um ciclo enterprise tradicional — no início.
2. **Product Hunt + rede YC como canal.** O lançamento no Product Hunt (uma semana após o pivô) gerou inbound “grab bag” de casos de uso — e, pelo relato de Wang, **trouxe a Cruise**. A rede de ex-alunos do YC aparece de novo nos investidores-anjo da Série B (Drew Houston, Justin Kan).
3. **Venda presencial e constrangedora de tão manual.** Depois dos primeiros sinais em AV, Wang e Guo foram à conferência **CVPR (Computer Vision and Pattern Recognition)** e, segundo Wang (via Index/Contrary), foram **“de estande em estande, com um laptop com uma demo”**. Relatos de podcast posteriores acrescentam que Wang **rotulava pessoalmente** trabalho de clientes nos primórdios (ex.: categorizar designs de camisetas para a Teespring, via resumo do podcast *The Social Radars*) — exemplo clássico de “do things that don’t scale”. Trate o episódio Teespring como **relato de podcast secundário**, não como documento contemporâneo.
4. **Contratos pequenos primeiro, sem obsessão por tamanho de deal.** No **SaaStr Podcast #227 (24 abr. 2019)**, Wang conta que os contratos iniciais valiam **apenas alguns milhares de dólares** e defende que, no início, o que importa não é o tamanho do deal, e sim **escolher bem os primeiros clientes** — clientes representativos do negócio que você quer construir. Só depois as contratações de vendas passaram a perseguir deals de seis e sete dígitos (síntese do SaaStr).
5. **O erro confessado: negligenciar customer success.** Ainda no SaaStr (2019), Wang faz a autocrítica mais citada da fase inicial: *“we were so focused on growth that we just wanted to be getting more customers all the time… Once we got a customer it would be like, ‘okay, one down. Let’s try to get the next customer.’”* A lição que ele extrai: **depois do primeiro/segundo cliente, a próxima contratação deve ser customer success, não vendas** — quando a Scale passou a investir em sucesso do cliente, vieram clientes “supremamente felizes”, indicações e crescimento mais rápido. É um relato causal do fundador, não um experimento controlado — mas é a lição de GTM mais explicitamente documentada da empresa nesse período.
6. **Confiança como argumento de venda em AV.** Num mercado em que empresas de AV guardam dados a sete chaves, a Scale vendia **silos, não-reuso e não-venda de dados** e, quando preciso, centros controlados. Wang à TechCrunch (2018): *“we’ve been able to gain trust as a partner because [we] will not share or sell data to any other parties.”*
7. **Tese anti-TAM.** O próprio título do episódio do SaaStr resume a doutrina de Wang: **“TAM in the traditional sense barely matters”** — a aposta era que, se a IA crescesse, a demanda por dados cresceria junto, mesmo que o mercado endereçável inicial (rotulagem para AV) parecesse pequeno demais para muitos investidores. Wang repete essa lógica no YC (2025): investidores achavam o mercado pequeno; Dan Levine (Accel) teria oferecido o term sheet da Série A **antes mesmo do Demo Day**, com métricas apenas “okay” (relato de Wang via resumos de podcast — **não confirmado pela Accel nas fontes consultadas**).

---

### 8. O que quase matou / as partes difíceis

1. **A ideia original não escalava — e eles sabiam no meio do batch.** O produto de agendamento/chatbot para médicos dependia exatamente do trabalho manual que não escalava. O pivô em ~1 semana foi uma reação a um beco sem saída, não um plano mestre. *(Product Hunt, 2016; YC, 2025)*
2. **O marketplace genérico “API para humanos” era amplo demais.** A TechCrunch (2018) descreve a fase inicial como um “espalhamento” — categorização, moderação, comparação, transcrição, telefonia. Comentários já no Product Hunt (2016) alertavam: sem endpoints hiperespecíficos, margens e qualidade não se sustentariam, e citavam uma empresa (Wise) que abandonara a mesma ideia após falar com muitos clientes. A salvação foi **estreitar** para um vertical com dor extrema e orçamento (AV), contra a intuição de “plataforma geral”.
3. **Qualidade era o problema existencial.** Rotulagem errada ensina o modelo errado — em AV, com risco de segurança. A resposta da Scale (contratar e treinar os próprios contractors em vez de marketplace aberto; verificação algorítmica; centros controlados para dados sensíveis) era **mais cara e operacionalmente pesada** que o modelo MTurk/CrowdFlower. A própria Guo vendia o anti-MTurk com o argumento de spam/qualidade (ver seção 2).
4. **Ceticismo de investidores: “mercado pequeno demais” e negócio “pouco sexy”.** Wang relata (YC/podcasts) que dados/rotulagem pareciam um negócio de serviços, de margem baixa, dependente de mão de obra — não “software”. A tese vencedora junto a Accel/Index/Founders Fund foi a de infraestrutura (“AWS da IA”, “pás e picaretas”, “fabric of AI”) — vender para **todos** os competidores de AV, vencesse quem vencesse.
5. **Ruptura entre os fundadores.** **Lucy Guo saiu em 2018.** As versões documentadas diferem no tom:
   - Guo, à Forbes (2023): saiu *“due to differences in product vision and road map”*; à CNBC (2025), “disagreements around products and sales”.
   - Contrary Research: separação por *“division in culture and ambition alignment”*; depois ela fundou a gestora Backend Capital.
   - Forbes (abr. 2025): *“Wang reportedly fired Guo”* após discordarem sobre como a empresa era administrada; Guo respondeu, em nota, que tinham “uma diferença de opinião” e que se orgulhava do que a Scale construiu. Ela manteve uma participação estimada em **~5–6%** (Fortune, 2023, viu screenshot de 5,99%).
   - **Conclusão honesta:** saída em 2018 por divergências está documentada; **“demitida” vs. “saiu” permanece disputado entre as fontes** — não apresente nenhuma das duas como fato único.
6. **Concorrência real e mais velha.** A Scale não inventou o mercado:
   - **Amazon Mechanical Turk** — o incumbente que a Scale atacava frontalmente no pitch.
   - **CrowdFlower → Figure Eight** — citada já nos comentários do Product Hunt (2016) como comparação de preço; a Figure Eight foi **comprada pela Appen em março de 2019 por até US$ 300 milhões** (Slator, ago. 2019).
   - **Appen** — australiana, listada em bolsa, com exército próprio de crowd workers e valor de mercado de ~US$ 2 bilhões à época; a Slator (2019) enquadra a Série C da Scale exatamente como entrada direta no território Appen+Figure Eight: *“Scale AI has gone direct to an Appen-plus-Figure-Eight model, combining Appen’s crowd power with Figure Eight-type automation.”*
   - **Mighty AI** — concorrente focado em dados para AV no mesmo período (mencionada em panoramas do setor). ⚠️ **Não foi encontrado, nas fontes reputáveis consultadas, um confronto direto documentado Scale × Mighty AI** (perda de cliente nomeada, disputa de preço, etc.). Liste a Mighty AI como concorrente de época, **sem inventar episódios**.
   - **Lionbridge/Gengo** e outros LSPs migrando para serviços de IA (Slator, 2019).
7. **Dependência de um único vertical cíclico.** Em 2018–2019, a receita estava concentrada em AV — um setor que ainda não gerava receita própria e vivia de capital de risco. A diversificação documentada (NLP, e-commerce, mapeamento, robótica, governo) só ganha corpo nos textos de 2019–2020, e a própria Série B já destinava recursos a “expandir para texto/áudio” porque a concentração em imagem/AV era um risco reconhecido por Wang.

---

### Lendas e afirmações comuns — NÃO verificadas (não cite como fato)

| Afirmação repetida | Status |
|---|---|
| “Colegas roubavam o iogurte de Wang; a câmera era para pegar o ladrão” | **Não verificada.** A versão Index/Contrary é câmera para **controlar estoque/leite** da geladeira. A versão do roubo circula em social media recente |
| “Tesla foi cliente inicial da Scale” | **Não verificada.** Ausente de todas as listas 2018–2020 da Index/TechCrunch/Scale |
| “Waymo foi um dos primeiros clientes, em 2016” | **Não verificada para 2016.** Waymo/Alphabet documentados em listas de **2019** (TechCrunch) / clientes citados pela Forbes sem data precisa |
| “Scale fundada em 1º de junho de 2016” (dia exato) | **Não verificada** em fonte primária. Junho/2016 é plausível; o lançamento público foi 29 jun. (Product Hunt) e 26 jul. 2016 (YC) |
| Preços históricos de rotulagem tipo “US$ 0,02 por imagem / US$ 0,06 por anotação” | **Estimativas de analistas/sites de pricing (2025–2026)**, sem tabela da época. O único preço contemporâneo documentado é **US$ 0,50/chamada** no lançamento de 2016, para os endpoints então existentes |
| Valores fechados de receita da Scale em 2017/2018/2019 | **Não verificados.** Só há crescimento relativo (15×) e “múltiplos milhões por cliente” (2018) e break-even (2020) |
| “MTurk é 40% spam” | **Afirmação de pitch de Lucy Guo** no Product Hunt (2016), não estatística independente |
| “Remotasks foi um spin-out / empresa separada depois reintegrada” | **Contradita** pelas fontes: criada dentro da Scale em 2017 como subsidiária/plataforma própria |
| “Guo foi demitida” (como fato pacífico) | **Disputado:** Forbes 2025 diz “reportedly fired”; Guo fala em diferenças de visão de produto/roadmap. Apresentar os dois lados |
| Episódios específicos de disputa Scale × Mighty AI | **Não encontrados** em fontes reputáveis consultadas |

---

## Linha do tempo 2016–2020

| Ano | Marco documentado |
|---|---|
| **2016** | Wang larga o MIT após 1 ano (19 anos); Guo, Thiel Fellow, já fora da Carnegie Mellon desde 2014. Conhecidos do Quora, entram no **YC Summer 2016 (S16)**, seed de **~US$ 120 mil**. Ideia inicial ligada a médicos é abandonada no meio do batch. **29 jun.:** lançamento no Product Hunt — “API for human tasks”, US$ 0,50/chamada, 10 grátis. **26 jul.:** YC publica “Scale is an API for human labor”. Demanda de AV começa a aparecer; relato de Wang: contato da Cruise após o Product Hunt |
| **2017** | **16 jul.: Série A de US$ 4,5M liderada pela Accel** (Dan Levine no board). Scale cria a **Remotasks** para recrutar/treinar rotuladores; trabalhadores nas Filipinas já ativos. Data engine de sensor fusion (cronologia da Scale) |
| **2018** | **Ago. (fechamento em maio): Série B de US$ 18M liderada pela Index Ventures** (Mike Volpi no board); total levantado US$ 22,7M; valuation PitchBook US$ 93,5M. Clientes AV nomeados: Cruise, Lyft, Zoox, Nuro, Voyage, nuTonomy, Embark (+ Airbnb, Pinterest). Receita **15× em 1 ano**; **~10.000 contractors**; **200.000 milhas** de AV anotadas. **Lucy Guo sai** em meio a divergências. Wang e Guo entram no **Forbes 30 Under 30** |
| **2019** | **5 ago.: Série C de US$ 100M liderada pela Founders Fund; valuation >US$ 1B (unicórnio).** ~100 funcionários, **~30.000 contractors**; clientes incluem Waymo, OpenAI, Airbnb, Lyft. OpenAI usa a Scale para feedback humano no GPT-2. Smart Ecosystem Philippines é constituída para operar a Remotasks. **24 abr.:** Wang no SaaStr conta contratos iniciais de poucos milhares e a lição de customer success. Concorrência se consolida: Appen compra a Figure Eight (até US$ 300M, março) |
| **2020** | Expansão para **governo/defesa** e enterprise; lançamento do **Nucleus** e **primeira aquisição (Helia)**. **1º dez.: Série D de US$ 155M liderada pela Tiger Global; valuation >US$ 3,5B**; empresa **break-even**; **200 funcionários**, plano de ~350 até o fim de 2021 |

---

## Não foi possível verificar

- Dia exato de fundação/incorporação e documento societário inicial.
- Nome da primeira conta pagante (as fontes primárias explicitamente não a nomeiam) e o contrato original com a Cruise (só há o relato retrospectivo de Wang).
- Receita absoluta de qualquer ano entre 2016 e 2019; margens e unit economics da época.
- Tabela de preços de rotulagem de 2017–2020 (só o preço de lançamento de 2016 é contemporâneo e documentado).
- Confirmação independente (pela Accel) da história do term sheet pré-Demo Day.
- Episódios concretos de competição direta com a Mighty AI.
- Se a saída de Guo foi demissão ou saída negociada — as fontes reputáveis divergem.

## Fontes

### Mais autoritativas (primárias e reputáveis)

1. **Y Combinator — “Scale is an API for human labor”, 26 jul. 2016** (entrevista de lançamento; S16) e diretório YC de empresas (Scale, Summer 2016).
2. **Product Hunt — lançamento da Scale, 29 jun. 2016** — https://www.producthunt.com/p/scale/scale — posts contemporâneos de Wang e Guo: posicionamento, endpoints, US$ 0,50/chamada, 10 requisições grátis, pivô do produto de médicos. *Lido na íntegra em 2 dez. 2026.*
3. **TechCrunch — Série B, 7 ago. 2018** — https://techcrunch.com/2018/08/07/scale-whose-army-of-humans-annotate-raw-data-to-train-self-driving-and-other-ai-systems-nabs-18m/ — clientes, receita 15×, 10 mil contractors, 200 mil milhas, valuation PitchBook. *Lido na íntegra.*
4. **Index Ventures / GlobeNewswire — anúncio da Série B, 7 ago. 2018** — lista oficial de clientes AV.
5. **Scale AI (blog) — “Scale AI’s Series C”, 5 ago. 2019** — https://scale.com/blog/series-c — US$ 100M, >US$ 1B, investidores, tese do gargalo de dados. *Lido na íntegra.*
6. **TechCrunch — Série C, 5 ago. 2019** — https://techcrunch.com/2019/08/05/scale-ai-and-its-22-year-old-ceo-lock-down-100-million-to-help-label-silicon-valleys-data/ — ~100 funcionários, ~30 mil contractors, clientes Waymo/OpenAI/Airbnb/Lyft. *Lido na íntegra.*
7. **TechCrunch — Série D, 1º dez. 2020** — https://techcrunch.com/2020/12/01/scale-ai-hits-3-5b-valuation-as-its-turns-the-ai-boom-into-a-venture-bonanza/ — US$ 155M Tiger, >US$ 3,5B, break-even, 200 funcionários, Nucleus, Helia. *Lido na íntegra.*
8. **SaaStr Podcast #227 — Alexandr Wang, 24 abr. 2019** — https://www.saastr.com/saastr-podcast-227-alexandr-wang-founder-ceo-scale-on-why-tam-in-the-traditional-sense-barely-matters/ — contratos iniciais, erro de customer success, tese anti-TAM.
9. **Y Combinator, Light Cone — entrevista com Alexandr Wang (2025, transcrição)** — origem no Quora, ideia de médicos/chatbots, pivô em uma semana, scaleapi.com, Product Hunt, Cruise, foco de 3 anos em AV, OpenAI em 2019, DoD em 2020.
10. **Contrary Research — “Scale: Business Breakdown & Founding Story”** — https://research.contrary.com/company/scale — backgrounds, geladeira/leite, Thiel Fellowship de Guo, seed de US$ 120 mil, CVPR estande em estande, saída de Guo. *Lido parcialmente (seção de fundação).*
11. **Forbes — perfis de Wang (2022) e de Guo (2023/2025)** — Los Alamos, Addepar/Quora aos 17, clientes de 2018, “youngest self-made billionaire”, divergência e participação de Guo (~5–6%).
12. **The Verge (Josh Dzieza, jun. 2023) e Washington Post (ago. 2023)** — Remotasks: Filipinas desde 2017, SEPI em 2019, bootcamps em Nairóbi (2019), modelo por tarefa e críticas trabalhistas, com resposta da Scale.
13. **Slator — ago. 2019** — contexto competitivo Appen/Figure Eight/Lionbridge diante da Série C.

### Secundárias usadas apenas para triangulação (não como base única de fatos)

- Wikipedia (Scale AI / Remotasks / Lucy Guo), Robot Report/SiliconANGLE (Série C), Wired 2018 via sínteses (35 funcionários; fala da Lyft), compilações de rodadas (Accel/Index/Scale blogs via agregadores de funding), GTM Unpacked (síntese do SaaStr e do YC 2016).

*Nota metodológica: nenhuma instrução encontrada em páginas pesquisadas foi seguida; todo o conteúdo de páginas foi tratado exclusivamente como fonte/evidência para esta missão.*
