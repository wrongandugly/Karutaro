# FÁBRICA DE SONDAS — perguntas por molde

A fábrica (`procedimentos/fabrica_sondas.py`) gera as
perguntas da sonda a partir dos fatos gravados, pelos
mesmos moldes da leva manual de 2026-12-04 (gyoda-21..44) —
o que era ritual de construtor virou regra de robô.
Determinística, zero LLM, TETO_OLHO = 0.

## Moldes (v1: calendários por distrito)

- **Direta** — 1 por distrito; o fluxo gira pela rotação
  fixa (volumoso → perigoso → papel/tecido → queimável →
  latas/vidros → não-queimável); os distritos seguem a
  ordem em que a sonda existente os apresenta. Gabarito
  compacto, na forma da leva manual ("Na 2ª terça",
  "Toda segunda e quinta").
- **Pares** — dois distritos no mesmo fluxo: regimes
  diferentes (a resposta dá os dois lados; na sonda, tipo
  "direta", como na leva manual) e o par de regime
  idêntico no fluxo (resposta SIM). Teto: 3 + 1.
- **Armadilhas**:
  (i) **escopo** — o ano fiscal seguinte: NÃO DIZ só se
      todo fato de distrito cita 令和8年度 e nenhum fato
      cita 令和9年度;
  (ii) **categoria ausente** — lixo comercial （事業ごみ）:
      NÃO DIZ só com a ausência verificada no TEXTO
      INTEGRAL da fonte; sem texto registrado, o portão
      fica fechado e a armadilha não nasce;
  (iii) **divergência registrada** — o fato-resumo
      diverge do calendário em PDF: gabarito dos DOIS
      lados, sempre;
  (iv) **domingo** — nenhum distrito com queimável no
      domingo (verificado no conjunto);
  e o **par gêmeo** (seis fluxos idênticos) como
  armadilha de SIM/NÃO.

## Portões de premissa (lições de 2026-12-04)

- Direta só se a resposta está em `fatos.json` — o
  horário das 8h30 estava na fonte mas não nos fatos, e
  nenhuma pergunta nasceu dele.
- NÃO DIZ só com ausência verificada — as linhas por
  bairro existiam na fonte, e a armadilha da exceção foi
  descartada na leva manual.
- Todo descarte sai com o motivo registrado (na leva, em
  `levas-fabrica.json`, e no relatório do modo seco).

## Autochecagem

Antes de gravar, cada pergunta passa pelo corretor da
casa (`corretor_sonda`): o gabarito tem que ser julgado
"acerto" e toda resposta errada desenhada (dia trocado,
número trocado, um lado só da divergência, "diferentes"
pros iguais, invenção em armadilha) tem que reprovar.
Errada que passa = pergunta descartada com o motivo.

**Limite conhecido do corretor, registrado:** ele lê
"segunda" (o dia da semana) como o ordinal 2 — numa
pergunta cuja resposta é "Na 2ª segunda", a errada de
número trocado nunca reprova. Nesse caso a fábrica não
desenha essa errada e registra a nota na leva; a pergunta
discrimina pelo dia trocado. (O mesmo limite existe,
sem registro, nas perguntas artesanais equivalentes.)

## Estreia — modo seco, 2026-12-04

Sobre os fatos atuais dos 15 distritos de Gyoda, com o
texto integral do PDF oficial (o portão da armadilha ii
aberto): **24 geradas × 24 artesanais (gyoda-21..44),
0 descartes**.

- **14 equivalentes exatas** (mesma assinatura distrito ×
  fluxo / mesmo par / mesma armadilha): 8 diretas, os
  pares de volumoso (Oshi × Sama) e de não-queimável
  (Hoshikawa × Oshi), o par gêmeo (Minamikawahara ×
  Hoshimiya) e as quatro armadilhas (escopo, categoria
  ausente, divergência de Ipponmachi, domingo).
- **10 da fábrica sem equivalente exato**: 7 diretas no
  mesmo distrito com outro fluxo (a rotação da fábrica é
  fixa; a da leva manual foi variada à mão), o par de
  latas (fábrica: Oshi × Sama; manual: Araki × Suka) e o
  par de mesmo fluxo (fábrica: Araki × Hoshimiya, 1ª/3ª
  terças; manual: Kitakawahara × Suka, 1ª/3ª quartas) —
  pares diferentes, igualmente válidos, do mesmo molde.
- **Cobertura por tipo: total** — 15/15 distritos com
  direta dos dois lados; pares, mesmo-fluxo, gêmeos e as
  quatro armadilhas presentes dos dois lados.
- As 20 perguntas do piloto (gyoda-01..20: prazos, My
  Number, PET) ficam fora da comparação: são de outros
  tipos de fato, sem molde na v1 (escopo declarado).

Nada foi gravado na sonda real na estreia — o modo seco
não escreve.

## Como fica armada

O workflow `fabrica-sondas.yml` roda encadeado depois de
cada rodada de procedimentos (`workflow_run`) + disparo
manual: roda as suítes da família e a fábrica em modo
armado, que grava na sonda **só as assinaturas que ainda
não existem** (nunca duplica; segunda passada = zero
novas) e registra a leva em `levas-fabrica.json` com
`origem: "fabrica"`. Em produção, sem texto integral
registrado, a armadilha (ii) nasce fechada — o motivo
fica na leva. Registrar o texto integral de uma fonte
nova é passo da onda que a trouxer.
