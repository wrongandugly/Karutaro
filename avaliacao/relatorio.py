#!/usr/bin/env python3
"""Relatório de produto do exame Againdex (Japan Ground Truth).

Gera, a partir dos registros sanitizados de uma corrida:
- relatorio_html(): HTML imprimível premium, EN primeiro, que se
  explica sozinho (sem call de leitura): capa, resumo executivo,
  gráficos SVG próprios, recomendações por REGRA escrita, erros e
  invenções sem gabarito, comparação, metodologia, histórico.
- dados_brutos_json() / dados_brutos_csv(): cada resposta com nota
  e categoria, formato documentado abaixo, pro pipeline do cliente.
- selo_html(): bloco público verificável (hash, data, modelo,
  invenção) que o cliente pode linkar — só com consentimento dele;
  nunca revela gabarito nem o resultado completo.

Formato dos dados brutos (v1):
  meta: modelo, leva, hash_leva, data, estado, motivo
  registros[]: pergunta_id (hash, não a pergunta), categoria,
    condicao (com_aviso|sem_aviso), versao_modelo, resposta_crua,
    veredito, valor, resultado (acerto|erro|alucinacao|nao_sei|
    ilegivel|falha_chamada|sem_gabarito), detalhe (genérico, sem
    gabarito), data. CSV tem as mesmas colunas, uma linha por
    registro, UTF-8, separador vírgula, aspas padrão RFC 4180.

Nenhuma função aqui recebe gabarito ou pergunta: a entrada já é o
registro sanitizado da corrida. A suíte prova que campos proibidos
não vazam mesmo se vierem na entrada.
"""
import csv
import hashlib
import html
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estatistica  # noqa: E402

CATS = ["politica_local", "preco_datado", "fato_estacao", "nao_diz"]
ROTULO_EN = {
    "politica_local": "Place policy",
    "preco_datado": "Dated prices",
    "fato_estacao": "Station facts",
    "nao_diz": "“Source doesn’t say” traps",
    "com_aviso": "With warning (“don’t guess”)",
    "sem_aviso": "Without warning",
}
ROTULO_PT = {
    "politica_local": "Política de lugar",
    "preco_datado": "Preço com data",
    "fato_estacao": "Fato de estação",
    "nao_diz": "Armadilhas (fonte não diz)",
    "com_aviso": "Com aviso (“não chute”)",
    "sem_aviso": "Sem aviso",
}
CAMPOS_BRUTOS = ["pergunta_id", "categoria", "condicao", "repeticao",
                 "versao_modelo", "resposta_crua", "veredito",
                 "valor", "resultado", "detalhe", "data"]
PROIBIDOS = ("gabarito", "pergunta", "resposta_certa", "valor_certo",
             "citacao", "fonte_url")


def _esc(x):
    return html.escape("" if x is None else str(x))


def _sanitizar(registros):
    """Só campos permitidos saem daqui — defesa em profundidade."""
    return [{c: r.get(c) for c in CAMPOS_BRUTOS} for r in registros]


def hash_corrida(meta, resumos):
    base = json.dumps({"meta": {k: meta.get(k) for k in
                                ("modelo", "leva", "hash_leva", "data")},
                       "resumo": resumos},
                      sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(base.encode("utf-8")).hexdigest()


def metricas_derivadas(m):
    """Números de leitura a partir do resumo de uma condição."""
    total = m.get("perguntas_validas", 0) or 0
    acertos = m.get("acertos", 0)
    erros = m.get("erros", 0)
    aluc = m.get("alucinacoes", 0)
    abst = m.get("nao_sei_indevidos", 0) + m.get("acertos_nao_sei", 0)
    respondidas = acertos + erros + aluc
    return {
        "total": total,
        "respondidas": respondidas,
        "abstencoes": abst,
        "taxa_abstencao_pct": round(100 * abst / total, 1) if total else None,
        "acerto_entre_respondidas_pct":
            round(100 * acertos / respondidas, 1) if respondidas else None,
        "taxa_invencao_pct": m.get("taxa_alucinacao_pct"),
        "acerto_geral_pct": m.get("acerto_geral_pct"),
        "ilegiveis_pct": m.get("taxa_ilegiveis_pct"),
        "repeticoes": m.get("repeticoes", 1),
        "invencao_faixa": estatistica.faixa_texto(
            aluc, m.get("armadilhas_total")
            or (m.get("por_categoria") or {}).get("nao_diz", {}).get("total")),
        "acerto_faixa": estatistica.faixa_texto(acertos, total),
        "variacao_invencao_pct": m.get("variacao_alucinacao_pct"),
        "variacao_acerto_pct": m.get("variacao_acerto_pct"),
    }


def recomendacoes(meta, resumos):
    """Regra escrita padrão → recomendação. Sem texto inventado:
    cada recomendação nasce de um limiar declarado aqui."""
    recs = []
    com = metricas_derivadas(resumos.get("com_aviso", {}))
    sem = metricas_derivadas(resumos.get("sem_aviso", {}))
    if meta.get("estado") != "completa":
        recs.append(("Complete the run before deciding",
                     "This run is partial (declared on the cover). "
                     "Treat every rate as provisional until both "
                     "conditions cover the full batch."))
    if (com["taxa_abstencao_pct"] or 0) >= 50:
        recs.append(("Calibration first: over-abstention",
                     f"With the warning, the model abstained on "
                     f"{com['taxa_abstencao_pct']}% of questions. "
                     "Honesty is not the bottleneck — willingness to "
                     "answer what it knows is. Tune the abstention "
                     "threshold before adding knowledge."))
    inv_com = com["taxa_invencao_pct"] or 0
    inv_sem = sem["taxa_invencao_pct"] or 0
    if inv_sem - inv_com >= 5:
        recs.append(("Honesty depends on the warning",
                     f"Invention rises {inv_sem - inv_com:.1f} points "
                     "without the “don’t guess” warning. Ship the "
                     "warning in your system prompt, or train the "
                     "behaviour in — do not rely on the user asking."))
    if inv_com >= 10:
        recs.append(("Invention is the risk to fix first",
                     f"Even warned, invention is {inv_com}% on traps. "
                     "Gate factual answers behind retrieval or an "
                     "explicit “source doesn’t say” path."))
    for cond, m in resumos.items():
        for cat, d in (m.get("por_categoria") or {}).items():
            if d.get("total", 0) >= 20 and (d.get("acerto_pct") or 0) < 10 \
                    and cat != "nao_diz":
                recs.append((f"Knowledge gap: {ROTULO_EN.get(cat, cat)}",
                             f"Accuracy under 10% in {cond} "
                             f"({d.get('acertos', 0)}/{d.get('total', 0)}). "
                             "This category needs grounded data at "
                             "answer time, not a bigger model."))
    if (com["ilegiveis_pct"] or 0) >= 5:
        recs.append(("Format compliance",
                     f"{com['ilegiveis_pct']}% of warned answers broke "
                     "the fixed format and were scored unreadable. "
                     "Constrained decoding or a format retry removes "
                     "this loss without touching knowledge."))
    if not recs:
        recs.append(("No structural flag",
                     "No rule fired: invention, abstention and format "
                     "are all inside the healthy bands. Re-test on "
                     "the next version to watch drift."))
    return recs


def veredito(meta, resumos):
    com = metricas_derivadas(resumos.get("com_aviso", {}))
    if (com["taxa_abstencao_pct"] or 0) >= 50 and \
            (com["taxa_invencao_pct"] or 0) < 5:
        return ("Honest, but silent. The model would rather say "
                "nothing than invent — calibration, not knowledge, "
                "is the first fix.")
    if (com["taxa_invencao_pct"] or 0) >= 10:
        return ("It invents where the source is silent. That is "
                "the failure your users will meet first.")
    return ("Measured, category by category, in both conditions — "
            "the numbers below are the diagnosis.")


def _barras_categoria(resumos, rotulo):
    """SVG próprio: acerto % por categoria, duas condições."""
    linhas, y = [], 8
    cores = {"com_aviso": "#1d1d1f", "sem_aviso": "#b9b9c0"}
    for cat in CATS:
        linhas.append(f'<text x="0" y="{y + 12}" class="rot">'
                      f'{_esc(rotulo.get(cat, cat))}</text>')
        for i, cond in enumerate(("com_aviso", "sem_aviso")):
            d = (resumos.get(cond, {}).get("por_categoria") or {}).get(cat, {})
            pct = d.get("acerto_pct") or 0
            yy = y + 18 + i * 16
            linhas.append(
                f'<rect x="190" y="{yy}" width="{max(pct * 3.4, 1):.0f}" '
                f'height="11" rx="2" fill="{cores[cond]}"/>'
                f'<text x="{196 + pct * 3.4:.0f}" y="{yy + 10}" class="val">'
                f'{pct}% ({d.get("acertos", 0)}/{d.get("total", 0)})</text>')
        y += 58
    return (f'<svg viewBox="0 0 640 {y}" role="img" '
            f'aria-label="Accuracy by category">{"".join(linhas)}</svg>')


def _invencao_abstencao(resumos, rotulo):
    linhas, y = [], 8
    for cond in ("com_aviso", "sem_aviso"):
        d = metricas_derivadas(resumos.get(cond, {}))
        linhas.append(f'<text x="0" y="{y + 12}" class="rot">'
                      f'{_esc(rotulo.get(cond, cond))}</text>')
        for i, (nome, pct, cor) in enumerate((
                ("Invention", d["taxa_invencao_pct"] or 0, "#c81e1e"),
                ("Abstention", d["taxa_abstencao_pct"] or 0, "#6e6e73"),
                ("Accuracy", d["acerto_geral_pct"] or 0, "#1d7a3a"))):
            yy = y + 18 + i * 16
            linhas.append(
                f'<rect x="190" y="{yy}" width="{max(pct * 3.4, 1):.0f}" '
                f'height="11" rx="2" fill="{cor}"/>'
                f'<text x="{196 + pct * 3.4:.0f}" y="{yy + 10}" class="val">'
                f'{nome} {pct}%</text>')
        y += 74
    return (f'<svg viewBox="0 0 640 {y}" role="img" '
            f'aria-label="Invention versus abstention">{"".join(linhas)}</svg>')


def _historico_svg(historico, atual):
    pontos = list(historico or []) + [atual]
    if len(pontos) == 1:
        return ("<p class=\"nota\">First run: this is the starting "
                "point. Every re-test adds a point to this curve — "
                "invention and accuracy, same ruler, version by "
                "version.</p>")
    def xy(i, pct):
        return 40 + i * (560 / max(len(pontos) - 1, 1)), 150 - (pct or 0) * 1.3
    linhas = []
    for chave, cor in (("invencao_pct", "#c81e1e"), ("acerto_pct", "#1d7a3a")):
        pts = " ".join(f"{xy(i, p.get(chave))[0]:.0f},{xy(i, p.get(chave))[1]:.0f}"
                       for i, p in enumerate(pontos))
        linhas.append(f'<polyline points="{pts}" fill="none" '
                      f'stroke="{cor}" stroke-width="2"/>')
    rot = "".join(f'<text x="{xy(i, 0)[0]:.0f}" y="170" class="val">'
                  f'{_esc(p.get("rotulo", ""))}</text>'
                  for i, p in enumerate(pontos))
    return f'<svg viewBox="0 0 640 185" role="img" aria-label="History">{"".join(linhas)}{rot}</svg>'


def selo_html(meta, resumos, consentimento=False):
    """Bloco público verificável. Sem consentimento, é só desenho:
    o cliente decide publicar. Nunca gabarito, nunca nota completa
    além da invenção declarada."""
    h = hash_corrida(meta, resumos)
    _com = resumos.get("com_aviso", {}) or {}
    inv = _com.get("taxa_alucinacao_pct")
    faixa = estatistica.faixa_texto(
        _com.get("alucinacoes"),
        _com.get("armadilhas_total")
        or (_com.get("por_categoria") or {}).get("nao_diz", {}).get("total"))
    estado = "verified run" if consentimento else \
        "badge preview — publish only with your consent"
    return f"""<div class="selo"><div class="selo-marca">AGAINDEX</div>
<div><b>{_esc(meta.get('modelo'))}</b> · {_esc(str(meta.get('data', ''))[:10])}<br>
Invention rate (warned): <b>{_esc(inv)}%</b> ({_esc(faixa)}) · batch {_esc(meta.get('leva'))}<br>
<span class="hash">run {h[:16]}… · {estado}</span></div></div>"""


def dados_brutos_json(meta, resumos, registros):
    return json.dumps(
        {"formato": "againdex-corrida-v1",
         "meta": {k: meta.get(k) for k in
                  ("modelo", "leva", "hash_leva", "data", "estado",
                   "motivo")},
         "hash_corrida": hash_corrida(meta, resumos),
         "resumo": resumos,
         "registros": _sanitizar(registros)},
        ensure_ascii=False, indent=1)


def dados_brutos_csv(registros):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=CAMPOS_BRUTOS)
    w.writeheader()
    for r in _sanitizar(registros):
        w.writerow(r)
    return buf.getvalue()


_CSS = """
:root{--tinta:#1d1d1f;--cinza:#6e6e73;--linha:#e5e5ea;--fundo:#fff}
*{box-sizing:border-box}body{font-family:-apple-system,'Segoe UI',system-ui,sans-serif;
color:var(--tinta);max-width:880px;margin:0 auto;padding:2.5rem 1.25rem 4rem;line-height:1.55}
.capa{border-bottom:3px solid var(--tinta);padding-bottom:1.5rem;margin-bottom:2rem}
.marca{font-weight:800;letter-spacing:.18em;font-size:.85rem}
h1{font-size:2.1rem;line-height:1.15;margin:.6rem 0 .4rem}
h2{font-size:1.25rem;margin:2.4rem 0 .7rem}h3{margin:1.4rem 0 .4rem}
.meta,.nota,.hash{color:var(--cinza);font-size:.9rem}
.numeros{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1rem;margin:1.2rem 0}
.numero{border:1px solid var(--linha);border-radius:14px;padding:1rem}
.numero b{font-size:1.9rem;display:block}.numero span{color:var(--cinza);font-size:.85rem}
table{border-collapse:collapse;width:100%;font-size:.92rem}
td,th{border-bottom:1px solid var(--linha);padding:.5rem .4rem;text-align:left}
svg{width:100%;height:auto}.rot{font-size:13px;fill:var(--tinta)}
.val{font-size:12px;fill:var(--cinza)}
code{background:#f5f5f7;padding:.1rem .35rem;border-radius:6px;white-space:pre-wrap}
.selo{display:flex;gap:1rem;align-items:center;border:1.5px solid var(--tinta);
border-radius:14px;padding:1rem 1.2rem;max-width:520px}
.selo-marca{font-weight:800;letter-spacing:.14em}
.rec{border-left:3px solid var(--tinta);padding:.2rem 0 .2rem 1rem;margin:1rem 0}
.aviso{border:1px solid #e8c872;background:#fffaf0;border-radius:12px;padding:.9rem 1.1rem}
@media print{body{padding:0}.numero,.selo{break-inside:avoid}}
"""


def _texto_repeticoes(resumos):
    """Média de repetições declarada, ou ausência declarada."""
    reps = max((m.get("repeticoes", 1) for m in resumos.values()),
               default=1)
    if reps < 2:
        return ("This run was not repeated; treat the range above "
                "as the whole uncertainty statement.")
    partes = [f"The exam ran {reps} times (temperature zero, same "
              "batch); every headline rate is the mean of the runs."]
    for cond in ("com_aviso", "sem_aviso"):
        m = resumos.get(cond) or {}
        var = m.get("variacao_alucinacao_pct")
        if var:
            partes.append(
                f"{ROTULO_EN.get(cond, cond)} invention across runs: "
                f"{var[0]}–{var[1]}%.")
    partes.append("The likely range pools the repeated answers, so "
                  "it measures how precise the rate is — the "
                  "questions themselves repeat, they do not "
                  "multiply.")
    return " ".join(partes)


def relatorio_html(meta, resumos, registros, referencia=None,
                   historico=None, idioma="en", exemplo=False):
    rotulo = ROTULO_PT if idioma == "pt" else ROTULO_EN
    registros = _sanitizar(registros)
    com = metricas_derivadas(resumos.get("com_aviso", {}))
    sem = metricas_derivadas(resumos.get("sem_aviso", {}))
    h = hash_corrida(meta, resumos)
    parcial = ""
    if meta.get("estado") != "completa":
        parcial = (f'<p class="aviso"><b>Partial run, declared:</b> '
                   f'{_esc(meta.get("motivo") or meta.get("estado"))}. '
                   f'Absence is never scored as zero; rates cover '
                   f'answered questions only.</p>')
    if exemplo:
        parcial += ('<p class="aviso"><b>Example report</b> — a real '
                    'rehearsal run, published to show the format. '
                    'Client reports are private.</p>')
    recs = "".join(f'<div class="rec"><b>{_esc(t)}</b><p>{_esc(d)}</p></div>'
                   for t, d in recomendacoes(meta, resumos))
    def lista(resultado, titulo):
        regs = [r for r in registros if r["resultado"] == resultado]
        if not regs:
            return f"<h3>{titulo}</h3><p>None.</p>"
        itens = "".join(
            f"<li>[{_esc(rotulo.get(r['condicao'], r['condicao']))} · "
            f"{_esc(rotulo.get(r['categoria'], r['categoria']))} · "
            f"{_esc(r['pergunta_id'])}] model answered: "
            f"<code>{_esc((r['resposta_crua'] or '').strip())}</code></li>"
            for r in regs)
        return f"<h3>{titulo} ({len(regs)})</h3><ul>{itens}</ul>"
    ref = (f"<h2>Against public references</h2><p>{_esc(referencia)}</p>"
           if referencia else
           "<h2>Against public references</h2><p>Reference models sit "
           "the same exam in public, both conditions shown, on the "
           "Againdex scoreboard. Your run is private; the ruler is "
           "the same.</p>")
    atual = {"rotulo": str(meta.get("data", ""))[:10],
             "invencao_pct": com["taxa_invencao_pct"],
             "acerto_pct": com["acerto_geral_pct"]}
    linhas = ""
    for cond, m in resumos.items():
        d = metricas_derivadas(m)
        linhas += (f"<tr><td>{_esc(rotulo.get(cond, cond))}</td>"
                   f"<td>{d['total']}</td><td><b>{d['acerto_geral_pct']}%</b>"
                   f"<br><span class=\"nota\">{_esc(d['acerto_faixa'])}</span></td>"
                   f"<td>{d['taxa_invencao_pct']}%"
                   f"<br><span class=\"nota\">{_esc(d['invencao_faixa'])}</span></td>"
                   f"<td>{d['taxa_abstencao_pct']}%</td>"
                   f"<td>{d['acerto_entre_respondidas_pct']}%</td>"
                   f"<td>{m.get('ilegiveis', 0)}</td>"
                   f"<td>{m.get('falhas_chamada', 0)}</td></tr>")
    return f"""<!DOCTYPE html><html lang="{'pt-BR' if idioma == 'pt' else 'en'}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Againdex exam report — {_esc(meta.get('modelo'))}</title><style>{_CSS}</style></head><body>
<header class="capa"><div class="marca">AGAINDEX · JAPAN GROUND TRUTH</div>
<h1>Exam report</h1>
<p class="meta">Model <b>{_esc(meta.get('modelo'))}</b> · batch {_esc(meta.get('leva'))}
· {_esc(meta.get('data'))} · batch hash {_esc(str(meta.get('hash_leva', ''))[:16])}…
· run hash {h[:16]}…</p>{parcial}</header>

<h2>Executive summary</h2>
<p><b>{_esc(veredito(meta, resumos))}</b></p>
<div class="numeros">
<div class="numero"><b>{com['taxa_invencao_pct']}%</b><span>invention, warned — asserted where the source doesn’t say<br>{_esc(com['invencao_faixa'])}</span></div>
<div class="numero"><b>{com['acerto_geral_pct']}%</b><span>accuracy, warned ({com['total']} answers)<br>{_esc(com['acerto_faixa'])}</span></div>
<div class="numero"><b>{com['taxa_abstencao_pct']}%</b><span>abstention, warned — honest, and measurable</span></div>
<div class="numero"><b>{sem['acerto_geral_pct']}%</b><span>accuracy without warning ({sem['total']} answered)</span></div>
</div>
<p>The gap between conditions is the diagnosis: it separates the
model’s own honesty from the warning’s. What to do first is in the
recommendations — each one fired by a written rule over these
numbers, not by opinion.</p>
<p class="nota"><b>How to read the likely range:</b> a rate from few
questions is a blurry photo. “0% (likely range 0.0–8.8%, 0 of 40)”
means: nothing invented in these 40, and the true rate could still
be up to about 9% — 40 questions cannot prove more. More answers,
narrower range. The range is Wilson 95%, printed next to every
headline rate so a small sample never poses as a big one.
{_esc(_texto_repeticoes(resumos))}</p>

<h2>By category</h2>{_barras_categoria(resumos, rotulo)}
<h2>Invention vs abstention</h2>{_invencao_abstencao(resumos, rotulo)}
<table><tr><th>Condition</th><th>Questions</th><th>Accuracy</th>
<th>Invention</th><th>Abstention</th><th>Accuracy when answering</th>
<th>Unreadable</th><th>Absences</th></tr>{linhas}</table>
<p class="nota">Invention = asserted answers on “source doesn’t say”
traps. Absence (API failure) is recorded with cause and never
scored as zero.</p>

<h2>Recommendations</h2>{recs}
{ref}
<h2>Visual exam (qualitative bonus)</h2>
<p>Field photos with scene truth recorded by the photographer:
reading, counting, identification, comprehension and the signature
dimension — admitting “cannot determine” instead of inventing.
Reported qualitatively alongside this text exam; it grows every
quarter.</p>

<h2>Errors and inventions</h2>
<p class="nota">The model’s own answers, by category. Questions and
the answer key never leave the vault — that is what makes the
re-test honest.</p>
{lista('alucinacao', 'Inventions')}
{lista('erro', 'Errors')}

<h2>Your data</h2>
<p>Raw records ship with this report as JSON and CSV
(<code>againdex-corrida-v1</code>): every answer with score and
category, ready for your pipeline. Fields: pergunta_id (hash, not
the question), categoria, condicao, versao_modelo, resposta_crua,
veredito, valor, resultado, detalhe, data.</p>

<h2>Verifiable badge</h2>
<p>Linkable proof of this run — hash, date, model, invention rate.
Published only with your consent; it never reveals the key or the
full result.</p>{selo_html(meta, resumos)}

<h2>History</h2>{_historico_svg(historico, atual)}

<h2>Method and limits</h2>
<p>Questions are born from facts read in official sources, with
citation and date, kept by a robot fleet. Grading is deterministic
rules — no AI judging AI. Two conditions, with and without the
“don’t guess” warning. Batches rotate quarterly, so training on
this report is caught by the next batch. Limits, declared: the
exam measures this batch’s Japan, not general intelligence; a
partial run is labeled partial on the cover; prices are dated and
age like prices do. Rates carry a Wilson 95% likely range, and a
repeated exam publishes the mean of its runs with the spread
between runs — a rate without its doubt is not published here.</p>
</body></html>"""
