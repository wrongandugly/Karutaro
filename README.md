# Againdex — verified ground truth about real Japan

> **Repository description (short):** Againdex — a robot fleet that reads
> official Japanese sources and publishes verdicts with provenance:
> CAN / CAN'T / THE SOURCE DOESN'T SAY, each with a verbatim quote,
> source and date. Public showcase, free sample and scoreboards here;
> answer keys live in a private vault.

Againdex answers small, practical questions about real places and
procedures in Japan — can I sleep in my car at this roadside station?
Does this bath accept tattoos? What does this item cost, and when was
that price checked? — and it answers only from sources it has actually
read. Every verdict carries its evidence:

- **CAN / CAN'T** — the official source says so, quoted verbatim,
  with the source named and the date it was checked.
- **THE SOURCE DOESN'T SAY** — the official source was read and is
  silent on the question. This is a first-class answer, not a gap to
  be filled by guessing. A large share of the dataset is exactly this,
  on purpose: it is the category that measures hallucination.
- **According to the source** — when the venue's own page is silent, a
  named public source (tourism association, city hall, specialist
  portal) may fill the gap, always labeled with its name and date,
  never upgraded to an official verdict.

The house rule, everywhere: **no verdict without provenance, and no
guessing when the source is silent.** Doubt is recorded and escalated,
never resolved by invention.

## What this repository contains

This is a working repository, not a polished package. Robots commit to
it on schedules; file names are mostly Portuguese. The map:

| Area | What it is |
|---|---|
| [`casa/`](casa/) | The public house: rooms (WeatherFit, CAN/CAN'T, lists, sky, and more) that show the verified data to people. |
| [`diretorio/`](diretorio/) | Published directories built from the verified bank (roadside stations, baths). |
| [`dados/`](dados/) | The data arm: dataset packaging, quality metrics, validity tracking, and the **Japan Ground Truth** benchmark machinery. Start with [`dados/AMOSTRA.md`](dados/AMOSTRA.md). |
| [`dados/amostra-50.jsonl`](dados/amostra-50.jsonl) | **Free sample:** 50 benchmark questions *with* answers, published deliberately ("burned") so anyone can inspect the format and provenance standard. They never count as an official test. |
| [`dados/benchmark-v2-resumo.json`](dados/benchmark-v2-resumo.json) | Public summary of the current benchmark set: 300 questions (120 place policies · 80 dated prices · 60 station facts · 40 deliberate "source doesn't say"), with a SHA-256 fingerprint. The questions themselves are not here. |
| [`jvgt/`](jvgt/) | **Japan Visual Ground Truth:** real photos taken in Japan, scene truth recorded by the person who was there, answer key locked away. Models are tested in two conditions — warned not to guess, and not warned — and the difference is itself a metric. See [`jvgt/README.md`](jvgt/README.md). |
| [`avaliacao/`](avaliacao/) | The text-benchmark evaluator: deterministic grader, hallucination rate on the "doesn't say" traps, absence is never scored as zero. |
| [`banhos/`](banhos/), [`procedimentos/`](procedimentos/), [`analise/`](analise/) | Reading fleets and their evidence: baths, public procedures and city rules, place analyses. |
| [`biblioteca/`](biblioteca/) | The research library: every study done for the project, filed as verdict + verbatim quote + source + date. |
| Root `*.py` / `*.json` | Karutaro, the original hunting robot (marketplaces, fact hunts) and its notebooks. Owner's operating manual: [`MANUAL.md`](MANUAL.md). |
| [`PECAS-E-LICENCAS.md`](PECAS-E-LICENCAS.md) | Inventory of third-party components and their licenses (due-diligence map; not legal advice). |
| [`empresa/`](empresa/) | The company-facing pages (EN/JP, terms, privacy, legal, key deposit). |
| [`bem-vindo/`](bem-vindo/) | Welcome pre-page: boot, Hello in the house languages, language choice. |
| `sonda-fachada/`, `guardiao/`, `releitor/`, `sentinela/` | Structure robots: facade/number probe, key-expiry guardian, freshness re-reader, daily sentinel. |
| [`casa/cards/`](casa/cards/), [`casa/contador/`](casa/contador/), [`casa/timer/`](casa/timer/), [`casa/instalar/`](casa/instalar/) | New rooms: collectible-card market, character counter, timer/Pomodoro, install tutorial (PWA). |

Note (2026-12-11): the JVGT judge is **paused** — batch 01 was burned after its answers leaked into the public scoreboard; it resumes when batch 02 is in the vault (`jvgt/PAUSA-LEVA-01.md`).

Numbers you can check in this repo today (2026-12-11):
[`dados/metricas.json`](dados/metricas.json) records 6,261 dataset
facts, of which 3,502 are deliberate "the source doesn't say" records;
[`jvgt/inventario.json`](jvgt/inventario.json) records the visual set's
first batch at 9 photos and 23 questions. These files are regenerated
by the fleet, so treat the files — not this paragraph — as current.

## What is deliberately NOT here

- **Answer keys.** The full benchmark, the full dataset, training
  pairs and the visual ground truth (photos + scene truth) live in a
  private vault. A published answer key contaminates the test, so the
  public repo carries counts, hashes, code and scoreboards — never
  the answers. Scoreboards are published without answers.
- **Secrets.** API keys live in the repository's secret store and in
  the owner's accounts, never in code.
- **Personal data.** Submissions are screened (faces blurred on-device
  before upload in the visual pipeline); the public inventory carries
  counts only — no scene truth, no hashes of private photos, no
  locations.

Honesty note: the first benchmark set (v1) was once fully public in
this repo's history, so it is treated as burned/contaminated and is
not sold or scored as an unseen test. The current set (v2) was born
in the vault and does not reuse v1 questions; see
[`dados/benchmark-v2-resumo.json`](dados/benchmark-v2-resumo.json).

## How to look around

1. **See the product:** [`casa/`](casa/) and [`diretorio/`](diretorio/).
2. **Inspect the data standard:** [`dados/AMOSTRA.md`](dados/AMOSTRA.md)
   → [`dados/amostra-50.jsonl`](dados/amostra-50.jsonl).
3. **See how models are graded:** [`avaliacao/README.md`](avaliacao/README.md)
   and [`jvgt/README.md`](jvgt/README.md); scoreboards in
   [`jvgt/resultados/`](jvgt/resultados/).
4. **Check the machinery:** each fleet folder has its own README
   (Portuguese) describing inputs, outputs and the gates that stop a
   number without provenance from being published.

## License and use of the public data

Plain language, no invented legal terms:

- This repository has **no open-source license file**. Public
  visibility is not a license grant: beyond what GitHub's own terms
  allow (viewing, forking on GitHub), reuse of the code, text or data
  needs the owner's permission. Open an issue in this repo to ask.
- The **free sample** ([`dados/amostra-50.jsonl`](dados/amostra-50.jsonl))
  is published so you can evaluate the format and provenance standard.
  It is burned as a test — please don't present results on it as a
  benchmark score, and don't train on it expecting a fair future test.
- Facts themselves come from official sources, cited in every record;
  the compilation — selection, verdict format, quotes with source and
  date — is the project's work. Third-party components keep their own
  licenses; see [`PECAS-E-LICENCAS.md`](PECAS-E-LICENCAS.md).
- Commercial licensing of the verified dataset or benchmark access is
  arranged directly with the owner; nothing in this repo is a price
  list or an offer.

---

## Em português (resumo)

A Againdex lê fontes oficiais japonesas e publica vereditos com
procedência: **PODE / NÃO PODE / A FONTE NÃO DIZ**, cada um com
citação literal, fonte e data. Este repo guarda a casa pública
([`casa/`](casa/)), os diretórios, a frota de robôs leitores, a
amostra grátis de 50 perguntas queimadas de propósito
([`dados/AMOSTRA.md`](dados/AMOSTRA.md)) e os placares sem respostas.
O gabarito — benchmark completo, dataset completo e verdade das fotos
do JVGT — mora em cofre privado: gabarito publicado contamina a
prova. Sem arquivo de licença aberta: ver e dar fork no GitHub, sim;
reusar código, texto ou dado além disso, só com permissão do dono
(abra uma issue). Manual de operação do Karutaro: [`MANUAL.md`](MANUAL.md).
