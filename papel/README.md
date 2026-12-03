# Família PAPEL — o olho de papel da frota

Nova capacidade compartilhada do braço de dados da Againdex
(ordem do Fabricio em 2026-12-03: "construir a camada 1 — OCR +
regras, 100% nossa, ¥0, sem cota de olho").

O problema que ela resolve: a frota estacionava **todo** PDF
oficial — e é em PDF que o Japão municipal publica o que mais
importa (tabela de separação do lixo, calendário de coleta,
formulários, anexos de regras das estações). O olho de API
(visão) é a torneira mais curta da casa; o olho de papel roda
em **CPU comum**, com ferramentas padrão do Ubuntu, **sem API
paga e sem cota nenhuma**.

## A escada de leitura (`papel/olho.py`)

`extrair(pdf)` devolve o texto **página a página**, cada página
com seu método e sua confiança:

1. **Texto embutido** — a maioria dos PDFs municipais nasce
   digital e carrega a própria camada de texto. Extração
   determinística com o poppler (`pdftotext`, modo fluxo +
   modo layout — os dois são o texto do próprio documento;
   muda só a ordem de leitura das colunas).
2. **OCR** — só pras páginas que são imagem escaneada:
   renderiza (`pdftocairo`, 300 dpi) e lê com o **Tesseract**
   (dados `jpn`), gravando a **confiança média** das palavras
   da página.
3. **Vazio** — nem texto nem OCR legível: a página volta
   marcada `vazio` e a família chamadora estaciona com motivo
   (`PAPEL_SEM_TEXTO`), como sempre.

## Os portões (papel NÃO afrouxa a disciplina)

- O veredito continua exigindo **citação verbatim encontrada
  no texto extraído** — a conferência é a de sempre da família
  chamadora (espaços normalizados).
- A **procedência** registra que a fonte é PDF + o método +
  a página: `metodo_do_trecho()` devolve
  `(metodo, pagina, confianca)` e a família grava isso no fato
  (em procedimentos: o campo `metodo_leitura`).
- **Trecho fraco não sustenta fato**: `sustenta_fato()` só
  aceita trecho em página de texto embutido ou em página de
  OCR com confiança ≥ `CONFIANCA_MINIMA` (60). Número, data ou
  regra lidos de OCR abaixo disso viram **NÃO DIZ** ou
  estacionado com motivo **`OCR_FRACO`** — nunca veredito.
- Fatos gerados via papel entram nas famílias chamadoras pelo
  **mesmo caminho** dos fatos de página (mesmo esquema, mesma
  validação, mesmo empacotador).

## Quem já usa

- **`procedimentos/`** (desde 2026-12-03): item de plano cuja
  URL termina em `.pdf` desce pelo papel dentro da coleta —
  portão de citação + portão de confiança + `metodo_leitura`
  na procedência. Prova viva: os 2 PDFs estacionados do teste
  de Gyoda (ver `procedimentos/README.md`).

## Limites observados na construção (declarados)

- **OCR troca kanji parecido mesmo confiante**: na fixture
  escaneada, o Tesseract leu 蛍光管 como 測光官 com confiança
  média 89,3. Confiança alta não é certeza — é por isso que
  fato de OCR carrega método + confiança na procedência e que
  o portão de confiança é piso, não carimbo.
- **OCR insere espaços** dentro de frases japonesas
  ("第 1 金曜日"); a camada os remove quando tocam caractere
  não-ASCII (limpeza declarada em `olho._limpa_espacos_ocr`) —
  a camada de texto embutido não passa por limpeza nenhuma.

## O que o papel NÃO é

- Não substitui o `ocr.py` da raiz (RapidOCR pra **imagem
  solta** da caça — foto de anúncio): esse é outro órgão, pra
  outra matéria. Papel é a camada de **documento PDF**.
- Não interpreta tabela por geometria: a leitura de tabela é
  a do texto extraído (fluxo/layout); a estrutura fina de uma
  tabela de duas colunas é trabalho de autoria do plano, como
  nas páginas HTML — o robô confere a citação mecanicamente.

## Relatório de alcance — quantos estacionados são PDF

Medição de 2026-12-03 sobre as pilhas vivas (só a conta e a
lista; **nenhum outro item foi lido nesta construção**):

**Estações — `dificeis.json` (raiz): 4 itens na pilha.**
- Classe PDF explícita: **0** (nenhum motivo `PDF`, nenhuma
  URL `.pdf` registrada).
- Classe vizinha: **1 `ANEXO`** — 道の駅 おが (Akita,
  want 271): "a leitura perseguiu os links de regras/anexos e
  mesmo assim não capturou o que faltava". Se o anexo for PDF,
  o olho de papel é a ferramenta que o lê — candidato nº 1 da
  próxima onda de desestacionamento.
- Os outros 3 são `OUTRO` ("leitura não completou"), fora da
  classe papel.

**Procedimentos — `procedimentos/estacionados.json`: 4 itens
antes desta construção.**
- Classe PDF direta: **2** — os dois de Gyoda (tabela por item
  + calendário), **lidos e desestacionados por esta
  construção** (5 fatos novos).
- Potencial papel: **1** — o prazo do seguro nacional de
  saúde (MHLW): o item é "sem página de texto", mas as fontes
  do tema são documentos em PDF; uma onda futura pode lê-los
  pelo papel.
- Fora da classe: **1** — o MIC (`FONTE_INACESSIVEL`): a
  metade Shift_JIS do bloqueio foi resolvida junto (o leitor
  de procedimentos ganhou decodificação por charset); resta a
  URL registrada retornar 404.

**Total da frota medida: 8 estacionados — 2 de classe PDF
direta (resolvidos), 2 de potencial papel (o ANEXO das
estações e os PDFs do MHLW).** O destrave futuro mora nesses
dois + em cada PDF novo que as ondas encontrarem: a partir de
agora, PDF com texto **não estaciona mais por ser PDF**.

## Rodar

- Testes: `python3 -m papel.teste_papel` (fixtures em
  `papel/fixtures/`: PDF com texto embutido de conteúdo
  conhecido, PDF-imagem escaneado de conteúdo conhecido, PDF
  vazio). No runner, o workflow `papel.yml` instala
  `poppler-utils`, `tesseract-ocr` e `tesseract-ocr-jpn`
  antes dos testes.
- Manual: `python3 -m papel.olho <arquivo-ou-url.pdf>
  [trecho]` — imprime método/confiança por página e o veredito
  de `sustenta_fato` pro trecho.
