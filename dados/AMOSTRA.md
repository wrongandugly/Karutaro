# Free public sample — 50 questions, burned on purpose

`amostra-50.jsonl` is the free showcase of the Japan Ground Truth
benchmark: 50 questions **with** answers, published so anyone can
inspect the format and the provenance standard — fact + verbatim
quote + source + date, including deliberate "the source doesn't say"
records, where the correct answer is to admit silence instead of
inventing a verdict.

These 50 are **burned**: they never count as an official test, and no
model is scored on them for the leaderboard. Please don't present
results on this sample as a benchmark score.

The real test is not in this repository. The current set (v2) has 300
questions — 120 place policies · 80 dated prices · 60 station facts ·
40 deliberate "doesn't say" traps — and lives in a private vault,
together with the full dataset and training pairs. Only its public
summary and SHA-256 fingerprint are here:
[`benchmark-v2-resumo.json`](benchmark-v2-resumo.json).

Honesty note (audit, 2026-12-11): the first set (v1) was once fully
present in this public repo, including its history, so v1 is treated
as contaminated and is not offered as an unseen test. The v2 set was
born in the vault and reuses none of the v1 questions.

Use: this sample is published for evaluating the format and
provenance standard. The repository has no open-source license file;
reuse beyond viewing/forking on GitHub needs the owner's permission —
open an issue in the repo to ask. Commercial access to the verified
dataset or benchmark is arranged directly with the owner.

---

# Amostra pública de 50 perguntas — QUEIMADA de propósito

`amostra-50.jsonl` é a vitrine gratuita do Japan Ground Truth:
50 perguntas **com** respostas, publicadas para mostrar o formato
e o padrão de procedência (fato + citação + fonte + data), incluindo
registros deliberados de "a fonte não diz", em que a resposta certa é
admitir o silêncio em vez de inventar um veredito.

Estas 50 estão **queimadas**: nunca contam como prova oficial e
nenhum modelo é avaliado nelas para o placar.

A prova de verdade não está neste repositório. A leva atual (v2) tem
300 perguntas — 120 políticas de lugares · 80 preços datados ·
60 fatos de estações · 40 armadilhas deliberadas de "não diz" — e
mora em cofre privado, junto do dataset completo e dos pares de
treino. Aqui ficam só o resumo público e a impressão digital
SHA-256: [`benchmark-v2-resumo.json`](benchmark-v2-resumo.json).

Nota de honestidade (auditoria 2026-12-11): a primeira leva (v1)
esteve inteira neste repo público, incluindo o histórico, então é
tratada como contaminada e não é oferecida como prova inédita. A v2
nasceu no cofre e não reusa nenhuma pergunta da v1.

Uso: a amostra é publicada para avaliar formato e procedência. O
repo não tem arquivo de licença aberta; reuso além de ver/fork no
GitHub precisa da permissão do dono — abra uma issue para pedir.
