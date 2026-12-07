# Fatia de BANHOS — onsen de uso diurno (日帰り温泉)

Robôs que leem as páginas **oficiais** das casas de banho e
montam a ficha no modelo da página do Yorozuya: regra de
tatuagem, banho privativo （貸切風呂）, horário de day-use e
preço — cada fato com **fonte + data + citação verbatim**, no
modelo **PODE / NÃO PODE / NÃO DIZ**. Campo sem evidência é
NÃO DIZ (nunca zero, nunca chute); divergência entre fontes
oficiais = NÃO DIZ no campo + dúvida gravada em `duvidas.json`
pro Jarbas decidir. Nunca experiência inventada: quem escreve
não entrou no banho, e a ficha diz só o que a fonte diz.

## Estrutura (o molde da sala de análise)

- `leitor.py` — o leitor da fatia. REUSA o motor da sala de
  análise (`analise/motor/`): a camada de busca educada
  (`busca.py`, ≥4 s/host, cache por corrida) e a doutrina do
  colhedor multifontes (`colhedor.py`) — escada de fontes
  (oficial primeiro), divergência = NÃO DIZ + dúvida,
  validador de procedência (número sem trecho que o sustente
  não entra). **Zero olho (LLM)**: extração determinística,
  como o colhedor — a fatia NÃO consome a cota de olho das
  estações.
- `fila.json` — a fila-semente: onsen de uso diurno de
  **Nagano + Niigata** (v1). Sem registro oficial único de
  onsen, cada candidato entra com **procedência nomeável**
  (a lista pública que o nomeia: turismo oficial da
  província/município, associação de onsen, página oficial da
  casa) — sem procedência, não entra.
- `estado.json` — feitos / estacionados (com motivo) /
  última corrida. Nenhum outro robô escreve nestes arquivos.
- `fichas/<id>.json` — a saída: uma ficha por casa, gerada
  das leituras. **Sem página pública nesta v1** — a página é
  o passo seguinte e aguarda a palavra do Fabricio.
- `duvidas.json` — divergências e números sem procedência,
  gravados com a evidência, pra decisão do Jarbas.
- `teste_banhos.py` — suíte offline da fatia (portão do
  workflow: vermelho trava a leitura).
- Workflow: `.github/workflows/banhos.yml` — grupo de
  concorrência próprio (`banhos`), gatilho por push na fila
  e agenda (ver abaixo).

## A DIVISÃO — peso e prazo (decisão do Fabricio, 2026-12-07)

A frota se divide com peso e prazo, não por relógio:

- **Até a viagem (30/12/2026): banhos = linha principal.**
  A fatia roda no ciclo normal (2×/hora) com lote cheio da
  fase (`LOTE_PRINCIPAL = 4` por corrida). Meta da fase:
  onsen de uso diurno de Nagano + Niigata cobertos antes
  de 30/12.
- **Depois de 30/12: reequilibra pra fechar as estações**
  (faltavam 478 em 07/12). O lote dos banhos cai pra
  `LOTE_REEQ = 1` por corrida — manutenção, sem disputar.
- **REGRA DA VIRADA (final):** quando
  `diretorio/resumo.json` mostrar `montadas >= registro`
  (estações 1.234/1.234), a fatia volta a lote cheio
  (`LOTE_CHEIO = 10`) — **quem fechar primeiro, a frota
  inteira consolida no outro**. Se os banhos fecharem
  primeiro (fila vazia), a fatia simplesmente encerra:
  não há o que consolidar nela.

A fase é calculada a cada corrida por `leitor.fase()` (data
+ resumo das estações) e fica gravada em
`estado.json → ultima_corrida`. `BANHOS_LOTE` no ambiente
sobrescreve o lote (válvula manual do Jarbas).

**Por que nenhum arquivo das estações mudou:** a leitura dos
banhos é determinística (zero olho) e busca páginas em hosts
das casas/associações — não toca a cota de olho (Groq/Gemini)
que é o recurso disputado das estações, nem filas, dados ou
workflows delas. A repartição inteira mora nesta fatia
(cadência + lote por fase). O relatório da construção
registra isso explicitamente.

## Orçamento de educação

- **Teto de 12 chamadas de página por ficha**
  (`MAX_CHAMADAS` — o padrão da casa): página oficial +
  internas de preço/regra do mesmo site. Estourou ou falhou
  = casa **estacionada com motivo**, nunca chutada.
- Busca educada herdada do motor: ≥ 4 s entre pedidos ao
  mesmo host, cache por corrida, UA honesto.
- Lote por corrida conforme a fase (acima); agenda em
  minutos desencontrados dos ciclos das estações.

## A ficha (modelo Yorozuya)

Campos: `day_use` (recebe sem pernoite?), `horario_day_use`,
`preco_adulto` (com `preco_alternativo` quando a página
oficial publica preço noturno/de desconto), `tatuagem`
(PODE / PODE_COM_CONDICAO com banda — `proibido`, `adesivo`,
`so_no_privativo`, `livre` — / NAO_PODE / NAO_DIZ) e
`banho_privativo` (TEM / NAO_TEM / NAO_DIZ). Cada fato:
`{valor, veredito, fonte, url, trecho, casamento, data,
fonte_unica}`. Item não verificável sai da conta — não vira
zero nem média.
