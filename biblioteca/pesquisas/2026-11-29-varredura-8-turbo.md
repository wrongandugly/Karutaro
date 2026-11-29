# Varredura nº 8 — Turbo pro robô (pets, preços, mapas, olho)

**Data:** 2026-11-29 · **Pedido:** Fabricio ("pesquise mais repositórios legais para turbinarmos nosso robô, algo para os pets ou outras coisas que já construímos")
**Regra da casa aplicada:** só licença permissiva (MIT/BSD/Apache-2.0) entra; AGPL/GPL/NC = recusado com o motivo. Licença conferida na fonte oficial (API do GitHub, PyPI, página oficial de termos) — o que não deu pra confirmar está marcado "licença a confirmar" / "não verificado".

---

## FRENTE 1 — MUNDO PET (a frente nova)

### 1. Receita de etiquetas pet do OpenStreetMap (via batedor que já temos)
- **O que faz:** o discover.py (Overpass) passa a caçar também `leisure=dog_park` (dog runs como lugar próprio) e a etiqueta `dog=yes/no/leashed` em parques, cafés e estações — é a matéria-prima do mapa "pode ir comigo?".
- **Licença:** dados OSM sob ODbL (a mesma base que o robô já usa; exige atribuição "© OpenStreetMap contributors"). Verificado: contagens reais na API do Taginfo em 2026-11-29 — `leisure=dog_park` = **31.413 lugares no mundo**; chave `dog=*` = **180.123 usos**.
- **Custo:** grátis, sem chave (mesma porta Overpass de hoje).
- **Onde pluga:** SALA PET bloco 1 (o mapa) + critério pet das ondas em escala — hoje só 3 de 340 estações citam dog run porque a leitura era página por página; o batedor acha os dog runs direto no mapa.
- **Porém honesto:** o OSM diz *que existe* dog run e *se cachorro pode entrar* — mas NÃO diz as condições finas (cachorro grande pode? precisa cadastro? tem área separada?). Isso continua sendo trabalho do olho nas páginas oficiais. **E a resposta honesta pra "achar pet-friendly além do OSM": não existe outra fonte estruturada grátis** — Google Places/Foursquare são pagos; o caminho é OSM + leitura oficial, que é exatamente a máquina que já temos.

### 2. The Dog API / The Cat API
- **O que faz:** dados estruturados de raças — temperamento, peso, altura, expectativa de vida, grupo — de cachorro e de gato, via REST.
- **Licença:** NÃO é licença aberta — é serviço com termos próprios. Verificado nas páginas do serviço e em diretórios que o testaram ao vivo: plano grátis com chave inclui uso comercial do serviço; **redistribuir o banco de dados em si** (revender os dados) é do plano pago. Ou seja: usar dentro da sala = ok; vender os dados = não.
- **Custo:** grátis com cadastro (chave chega por e-mail, **sem cartão**); plano grátis = **10.000 pedidos/mês**.
- **Onde pluga:** SALA PET — camada de "fichas de raça" (tamanho/vive quanto/temperamento) pra cruzar com os lugares: ex. ficha de hospedagem "aceita cachorro grande" ganha contexto do que é "grande".
- **Porém honesto:** não tem NADA de lugares nem de Japão — é tempero de conteúdo, não é o coração da sala. Prioridade média.

### 3. Dog CEO API (dog.ceo)
- **O que faz:** fotos de cachorro por raça (base = Stanford Dogs Dataset + envios da comunidade) e lista de raças, em JSON.
- **Licença:** **licença a confirmar** — o repositório oficial (ElliottLandsborough/dog-ceo-api) NÃO tem arquivo de licença, e as fotos têm direitos dos autores originais.
- **Custo:** grátis, **sem chave**, sem limite declarado.
- **Onde pluga:** no máximo ilustração/link na SALA PET.
- **Porém honesto:** sem licença clara + fotos de terceiros = não embutir no produto. Fica como curiosidade, não como peça. Prioridade baixa.

### 4. Associação de Pet Food do Japão — 全国犬猫飼育実態調査 (pesquisa anual)
- **O que faz:** a estatística-mãe do mundo pet japonês: quantos cães/gatos existem, gasto, custo de vida do animal. Sai todo ano (a de 2025 foi publicada em 19/12/2025: **cães ≈ 682万， gatos ≈ 884,7万， total ≈ 1.566,7万**; custo de vida estimado: cão ¥278万， gato ¥179万 — os mesmos números que embasaram o desenho da sala).
- **Licença:** não é licença aberta — é publicação de associação setorial; os números de manchete são divulgados em press release/PDF resumo grátis e se citam **com atribuição**, como já fazemos com os números da Yano. Nada de republicar o relatório inteiro.
- **Custo:** grátis (resumo e manchetes), sem chave.
- **Onde pluga:** SALA PET bloco 2 (O BOLSO) e o espetáculo "QUANTO CUSTA UM CACHORRO?" — camada de referência anual, lida pelo robô uma vez por ano (coleta anual, não semanal).
- **Porém honesto:** é estimativa de pesquisa (amostra online ponderada), não censo — na ficha entra rotulada como pesquisa da associação, nunca como "dado oficial do governo".

### 5. Ministério da Saúde (MHLW) + Ministério do Meio Ambiente (env.go.jp) — a camada oficial pet
- **O que faz:** o MHLW publica a tabela anual **犬の登録頭数と予防注射頭数** (cães registrados e vacinados contra raiva, por ano) — é a âncora oficial do calendário; o env.go.jp publica as páginas e PDFs de animais de estimação (registro de microchip, regras, estatísticas de recolhimento/devolução).
- **Licença:** conteúdo de ministério japonês sob a **政府標準利用規約** (regra padrão do governo, compatível com CC BY — uso comercial permitido **com atribuição**). Verificado nas páginas de termos dos ministérios.
- **Custo:** grátis, sem chave (páginas HTML e PDFs — leitura normal do robô).
- **Onde pluga:** SALA PET bloco 3 (O ANO DO BICHO): a janela legal da vacina antirrábica (coleta municipal na primavera, abril–junho) + números oficiais de registro/vacinação por ano.
- **Porém honesto:** sai em PDF/HTML feio de ministério, uma vez por ano — é trabalho de leitura do olho, não API. E gato NÃO tem registro obrigatório no Japão: estatística oficial de gato não existe; quem cobre gato é a pesquisa da associação (item 4).

### 6. catfact.ninja (menor, opcional)
- **O que faz:** fatos de gato e lista de 98 raças (pelagem, origem) em REST simples.
- **Licença:** **licença a confirmar** (o serviço não declara licença dos dados).
- **Custo:** grátis, sem chave; limite 100 pedidos/min por IP.
- **Onde pluga:** quase nada — o item 2 cobre raças melhor. Listado só pra constar que foi olhado.

---

## FRENTE 2 — CESTA DA VIDA / PREÇOS

### 7. e-Stat API (estatísticas oficiais do Japão)
- **O que faz:** a API oficial de TODAS as estatísticas do governo japonês — inclui o **CPI （消費者物価指数）**, a âncora mensal que falta na cesta: o robô já fotografa arroz e combustível toda semana; o e-Stat dá o selo oficial mensal pra comparar.
- **Licença/termos:** verificado na página oficial de termos da API (e-stat.go.jp): uso segue a 利用規約 da e-Stat, alinhada à 政府標準利用規約 (uso comercial permitido), com **exibição de crédito obrigatória** ao publicar serviço que usa a API.
- **Custo:** grátis — precisa de **cadastro e um application ID (appId)**, emitido em minutos na página do usuário, **sem cartão**. (É o mesmo tipo de gesto da chave do MLIT: cadastro de 2 min do Fabricio, chave vai pro cofre do robô.)
- **Onde pluga:** coleta-vida ganha a camada OFICIAL mensal (CPI nacional + por item) ao lado da foto semanal; cartão BOLSO do oráculo ganha número oficial de verdade.
- **Porém honesto:** a API é famosa por ser trabalhosa (ids de tabela opacos, precisa achar a tabela certa uma vez — trabalho meu de mapeamento, depois o robô só repete). Wrapper Python pronto NÃO existe no PyPI (verificado: `estatapi` não encontrado) — chama-se o REST direto, sem dependência nova.

### 8. pdfplumber
- **O que faz:** abre PDF e entrega texto **com coordenadas** e tabelas estruturadas — o degrau acima do pypdf atual: em vez de caçar o preço do arroz por regex no texto corrido, o robô lê a tabela do PDF do MAFF célula a célula.
- **Licença:** **MIT** — verificado na API do GitHub (jsvine/pdfplumber, SPDX: MIT; ativo, última atualização 2026-11-21).
- **Custo:** grátis, sem chave.
- **Onde pluga:** coleta-vida (PDF do arroz/MAFF) e qualquer PDF governamental com tabela — inclusive as tabelas de preço de clínica pet em PDF (frente 1c).
- **Porém honesto:** PDF escaneado (imagem) ele não lê — aí é OCR (frente 4). E tabela japonesa com célula mesclada às vezes pede ajuste fino de régua.

### 9. openpyxl
- **O que faz:** lê e escreve Excel (.xlsx) de verdade — aposenta o parser caseiro de zip+XML que a coleta-vida usa hoje pra planilha de combustível da ANRE.
- **Licença:** **MIT** — verificado no PyPI (openpyxl 3.1.5, classificador OSI: MIT License).
- **Custo:** grátis, sem chave.
- **Onde pluga:** coleta-vida (ANRE) e qualquer Excel de ministério — menos código nosso, menos chance de quebrar quando a planilha muda de formato.
- **Porém honesto:** nenhum relevante; é troca de encanamento, ganho de robustez, não de função nova.

### 10. camelot (reserva)
- **O que faz:** extração de tabelas de PDF com réguas (modo lattice/stream), alternativa ao pdfplumber pra tabelas desenhadas com linhas.
- **Licença:** **MIT** — verificado na API do GitHub (camelot-dev/camelot, SPDX: MIT; ativo).
- **Custo:** grátis, sem chave — mas depende de **Ghostscript** instalado.
- **Onde pluga:** reserva da coleta-vida: só entra se aparecer um PDF cuja tabela o pdfplumber não segure.
- **Porém honesto:** dependência pesada (Ghostscript) por um ganho que talvez nunca seja preciso. Fica na prateleira, não instala agora.

---

## FRENTE 3 — MAPAS E CENAS

### 11. 国土数値情報 (National Land Numerical Information — MLIT)
- **O que faz:** o banco geográfico oficial do Japão em arquivos: **fronteiras de município (N03)**, uso do solo, instalações públicas, etc. É a fonte pra trocar os pinos "aproximados por município" do mapa michi por **polígonos reais de município** desenhados no nosso canvas.
- **Licença/termos:** verificado na página oficial de termos (nlftp.mlit.go.jp): o site de download segue a **政府標準利用規約** (uso comercial permitido, com atribuição). **MAS** — na regra antiga do conjunto de dados, cada conjunto carrega uma bandeira própria: **「商用可」** (comercial ok) ou **「非商用」** (só não-comercial). Ou seja: **conferir a bandeira de cada conjunto antes de baixar** — a N03 (fronteiras administrativas) é a primeira a conferir.
- **Custo:** grátis, sem chave (download direto de shapefile/GeoJSON).
- **Onde pluga:** mapas da casa desenhados à mão (michi hoje; SALA PET e esqui amanhã) — polígono real embutido na página, zero dependência de tile externo (a lição das duas telas pretas no celular).
- **Porém honesto:** arquivos são grandes e pedem uma passada de simplificação (trabalho offline meu, uma vez por conjunto) pra caber numa página leve.

### 12. 地理院タイル + DEM de elevação + 地理院地図Vector (GSI —国土地理院）
- **O que faz:** tiles oficiais do Japão, **tiles de elevação (DEM)** — altura de cada ponto do país — e a versão vetorial experimental do mapa oficial.
- **Licença/termos:** verificado na página oficial 国土地理院コンテンツ利用規約： o conteúdo do site segue a **PDL 1.0 （公共データ利用規約）** — uso comercial permitido **com atribuição**; os exemplos oficiais de atribuição citam literalmente "地理院タイル（標高タイル）を加工して作成". **Porém:** alguns conjuntos de tiles são "基本測量成果" sob a Lei de Levantamento （測量法） — o uso web com atribuição é o uso padrão aceito, mas republicar o dado cru em massa é outra conversa; e o vetor é material experimental （技術資料）, também com atribuição.
- **Custo:** grátis, sem chave.
- **Onde pluga:** a elevação é ouro pras cenas: sala do FUJI (perfil de altura de verdade), esqui (altitude das estações), O CÉU AGORA (relevo sob os pontos). O robô baixa a elevação UMA vez por região e a página desenha — sem tile ao vivo, sem tela preta.
- **Porém honesto:** elevação vem em grade densa; precisa de recorte/simplificação offline igual ao item 11.

### 13. dataofjapan/land (atalho com ressalva)
- **O que faz:** GeoJSON/TopoJSON do Japão prontinhos (país, províncias, Tóquio, Fukushima) num repo só.
- **Licença:** **licença a confirmar** — verificado: o repositório (dataofjapan/land) **não tem arquivo de licença**; os dados derivam de fontes oficiais (GSI).
- **Custo:** grátis, sem chave.
- **Onde pluga:** seria o atalho pro item 11.
- **Porém honesto:** sem licença no repo, o caminho limpo é gerar o nosso a partir da 国土数値情報 (item 11) e guardar a procedência. Listado pra não usarmos sem querer.

---

## FRENTE 4 — OLHO / LEITURA DO ROBÔ (novidades reais pós-2025)

### 14. Docling (IBM)
- **O que faz:** o extrator de documentos que virou padrão em 2025: PDF (e Office/imagem) entra, sai estrutura — texto, tabelas, ordem de leitura — pronta pra lente consumir.
- **Licença:** **MIT** — verificado na API do GitHub (docling-project/docling, SPDX: MIT; 71 mil stars, ativo diariamente).
- **Custo:** grátis, sem chave.
- **Onde pluga:** camada de PDF do olho — PDFs de ministério e tabelas de preço em PDF que hoje dependem de texto corrido + regex.
- **Porém honesto:** é PESADO (baixa modelos; a licença dos **modelos** que ele carrega é separada da do código — **licença dos modelos a confirmar** antes de plugar) e lento em CPU: cabe nas coletas semanais/mensais, NÃO no caminho da caça de 40 min sem teste de tempo. Candidato forte, mas entra por experimento medido, não direto.

### 15. RapidOCR
- **O que faz:** OCR leve via ONNX Runtime, com modelos em japonês — lê texto de imagem/scan sem nuvem e sem cota.
- **Licença:** **Apache-2.0** — verificado na API do GitHub (RapidAI/RapidOCR, SPDX: Apache-2.0; ativo, atualizado em 2026-11-29).
- **Custo:** grátis, sem chave, offline.
- **Onde pluga:** camada de imagem do olho — complementar à visão Gemini (que tem cota): foto/scan de tabela de preços de clínica pet, PDF escaneado de ministério, placa em foto de estação.
- **Porém honesto:** OCR japonês em foto real (ângulo, sombra) erra mais que a visão Gemini; o papel dele é triagem grátis infinita, e a Gemini confere o que importa — o mesmo desenho "IA percebe, algoritmo decide".

### 16. img2table
- **O que faz:** acha e extrai TABELAS dentro de imagens e PDFs (usa um OCR por baixo) e devolve a grade estruturada.
- **Licença:** **MIT** — verificado na API do GitHub (xavctn/img2table, SPDX: MIT; ativo).
- **Custo:** grátis, sem chave.
- **Onde pluga:** frente 1c na veia: tabela de preços de clínica/salão pet publicada como IMAGEM (o formato mais comum nas páginas japonesas) vira linhas e colunas pro caderno.
- **Porém honesto:** depende do OCR acoplado (Tesseract/Paddle/RapidOCR) — pluga junto com o item 15, não sozinho; tabela com foto torta continua difícil.

### 17. manga-ocr (reserva)
- **O que faz:** OCR transformer especializado em japonês (nasceu pra mangá: texto vertical, fontes variadas).
- **Licença:** **Apache-2.0** — verificado na API do GitHub (kha-white/manga-ocr, SPDX: Apache-2.0).
- **Custo:** grátis, sem chave, offline.
- **Onde pluga:** reserva pro caso de texto japonês vertical/decorativo em imagem (capas, placas) onde o RapidOCR tropece.
- **Porém honesto:** lento em CPU e treinado em recortes curtos — não é leitor de página inteira. Reserva, não titular.

### 18. urlwatch (reserva)
- **O que faz:** vigia de páginas por linha de comando: baixa, filtra o miolo (regex/xpath), compara e relata a diferença.
- **Licença:** **BSD** — verificado no arquivo COPYING do repositório oficial (thp/urlwatch; a API do GitHub marca "NOASSERTION" porque o arquivo se chama COPYING, mas o texto é a licença BSD de redistribuição).
- **Custo:** grátis, sem chave.
- **Onde pluga:** vigia (kind="vigia") — os FILTROS dele separariam mudança de verdade de ruído (data/hora/contador) melhor que o nosso diff atual.
- **Porém honesto:** nosso vigia caseiro já funciona e já gritou certo uma vez; o ganho é refinamento, não capacidade nova. Reserva honesta.

---

## ⭐ RECOMENDAÇÃO — os 5 melhores (nesta ordem)

1. **e-Stat API** (frente 2) — é a peça que falta na cesta: foto semanal nossa × **selo oficial mensal** do CPI, grátis com um cadastro de minutos. Fecha o desenho aprovado do passo 8.
2. **Etiquetas pet do OSM no batedor** (frente 1) — **zero dependência nova**: o discover.py já existe e acabou de ser consertado; adicionar `leisure=dog_park` + `dog=*` transforma a SALA PET de desenho em coleta real, e alimenta o critério pet das ondas sem ler 1.234 páginas.
3. **pdfplumber + openpyxl** (frente 2) — endurecem a coleta-vida onde ela é frágil hoje (regex em texto corrido; XML de Excel na unha). MIT os dois, troca de encanamento de baixo risco.
4. **国土数値情報 — fronteiras N03** (frente 3) — mata a ressalva "pino aproximado" dos mapas da casa com polígono oficial embutido no canvas (com a conferência da bandeira 商用可 do conjunto antes de baixar).
5. **RapidOCR** (frente 4) — OCR japonês grátis e sem cota (Apache-2.0) pra triagem de imagens; junto do img2table (MIT), destrava a leitura das tabelas de preço pet publicadas como imagem — a fonte mais comum e hoje ilegível pra coleta estruturada.

Menção honrosa: **DEM de elevação da GSI** (frente 3) — quando a sala do FUJI ou a de esqui pedir relevo, a fonte oficial já está verificada (PDL 1.0 + atribuição).

---

## 🚫 RECUSADOS (e por quê)

| Peça | Motivo |
|---|---|
| **PyMuPDF (fitz)** | **AGPL-3.0** verificado na API do GitHub (pymupdf/PyMuPDF). É a biblioteca de PDF mais tentadora do Python — e a armadilha clássica: AGPL obrigaria abrir o código do produto ou comprar licença comercial. Fora. |
| **YomiToku** | O melhor OCR japonês aberto do momento — mas o PyPI declara **CC BY-NC-SA 4.0**: NC = uso **não-comercial** proibido. Pra um produto feito pra ser vendido um dia, é veneno. Fora (a verificar de novo só se um dia trocarem a licença). |
| **kinduff/dog-api** | Repositório marcado **DEPRECATED** pelo próprio autor e **sem licença**. Fora. |
| **changedetection.io** | Licença ok (Apache-2.0, verificado) — recusado por **arquitetura**: é um servidor sempre-ligado, e nossa vida é lote em GitHub Actions; nosso vigia caseiro já cobre o caso. Não é licença, é encaixe. |
| Firecrawl · ArchiveBox · Photo-Sphere-Viewer · A-Frame · Brave Search API | Recusas das varreduras anteriores — **mantidas, sem re-pesquisa** (AGPL / corte do Fabricio / plano grátis extinto + termos que proíbem guardar resultado). |

---

## Notas de método

- Licenças de código conferidas em 2026-11-29 via API oficial do GitHub (campo SPDX) e PyPI; termos de dados/serviços conferidos nas páginas oficiais (e-stat.go.jp, nlftp.mlit.go.jp, gsi.go.jp, env.go.jp/mhlw.go.jp) e em diretórios que testaram as APIs pet ao vivo.
- Números de uso do OSM (dog_park 31.413; dog=* 180.123) da API do Taginfo, base de 2026-11-28.
- Nada foi instalado, plugado ou enviado a repositório — isto é a varredura; plugar é decisão do Fabricio, peça por peça.
