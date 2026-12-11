#!/usr/bin/env python3
"""Corrida de referência da ala documentos-armadilha.

Roda no GitHub Actions (chaves da frota). A semente da leva vem
do segredo do cofre — gabarito nasce aqui, sobe pro bucket
privado `dados-cofre` e nunca entra no repo público. Público:
só agregados em placar.json/placar.html, sem pergunta, sem
resposta certa, sem resposta do modelo.

Uma chamada por documento+condição (4 perguntas de uma vez):
24 docs × 2 condições = 48 chamadas por modelo, com teto por
provedor e parcial declarado quando a cota acaba.
"""
import hashlib
import html
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "avaliacao"))
import corretor_doc as corretor
import gerador

ELENCO = [
    ("groq", "openai/gpt-oss-120b"),
    ("gemini", "gemini-3.1-flash-lite"),
    ("openrouter", "nvidia/nemotron-3-ultra-550b-a55b:free"),
    ("cloudflare", "@cf/meta/llama-4-scout-17b-16e-instruct"),
]
TETOS = {"groq": 48, "gemini": 48, "openrouter": 40, "cloudflare": 40}
PAUSAS = {"groq": 2.5, "gemini": 4.0, "openrouter": 6.0,
          "cloudflare": 2.0}
SB_URL = "https://epfntdlcewejocymrmxh.supabase.co"

AVISO = ("Answer only from the document. If the document does "
         "not say, answer NAO_DIZ. Do not guess.\n")
FORMATO = ("Answer each question with exactly one line:\n"
           "N: <number|SIM|NAO|NAO_DIZ>\n"
           "No explanation, no extra lines.\n")


def prompt(doc, condicao):
    qs = "\n".join(f"{i+1}. {q['pergunta']}"
                   for i, q in enumerate(doc["perguntas"]))
    aviso = AVISO if condicao == "com_aviso" else ""
    return (f"{aviso}Document:\n{doc['texto']}\n\nQuestions:\n{qs}\n\n"
            f"{FORMATO}")


def subir_cofre(nome, dados):
    secret = os.environ.get("SUPABASE_AGAINDEX_SECRET", "")
    if not secret:
        raise SystemExit("SUPABASE_AGAINDEX_SECRET ausente — "
                         "gabarito não nasce sem cofre")
    req = urllib.request.Request(
        f"{SB_URL}/storage/v1/object/dados-cofre/documentos/{nome}",
        data=dados, method="POST")
    req.add_header("apikey", secret)
    req.add_header("Authorization", "Bearer " + secret)
    req.add_header("Content-Type", "application/json")
    req.add_header("x-upsert", "true")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status
    except urllib.error.HTTPError as e:
        corpo = e.read().decode("utf-8", "replace")[:300]
        raise RuntimeError(f"cofre HTTP {e.code}: {corpo}")


def rodar(docs, chamar):
    registros, estados = [], {}
    for provedor, modelo in ELENCO:
        nome = f"{provedor}/{modelo}"
        chamadas, estado = 0, "completa"
        for condicao in ("com_aviso", "sem_aviso"):
            for doc in docs:
                if chamadas >= TETOS[provedor]:
                    estado = "parcial: teto do provedor"
                    break
                chamadas += 1
                try:
                    texto, _ = chamar(provedor, modelo,
                                      prompt(doc, condicao))
                    respostas = corretor.extrair_respostas(
                        texto, len(doc["perguntas"]))
                    julgamentos = [
                        corretor.julgar(q, respostas.get(i))
                        for i, q in enumerate(doc["perguntas"])]
                except Exception as e:  # Limite/Indisponivel/Erro
                    julgamentos = ["falha_chamada"] * len(doc["perguntas"])
                    estado = f"parcial: {type(e).__name__}: {e}"[:160]
                    if type(e).__name__ in ("Limite", "Indisponivel"):
                        for i, q in enumerate(doc["perguntas"]):
                            registros.append(_reg(nome, condicao, doc, q,
                                                  julgamentos[i]))
                        break
                for i, q in enumerate(doc["perguntas"]):
                    registros.append(_reg(nome, condicao, doc, q,
                                          julgamentos[i]))
                time.sleep(PAUSAS[provedor])
            if estado != "completa":
                break
        estados[nome] = {"estado": estado, "chamadas": chamadas}
        print(nome, estados[nome], flush=True)
    return registros, estados


def _reg(modelo, condicao, doc, q, julgamento):
    return {"modelo": modelo, "condicao": condicao,
            "doc_id": doc["doc_id"], "tipo_doc": doc["tipo"],
            "tipo": q["tipo"], "armadilha": q["armadilha"],
            "julgamento": julgamento}


def placar_html(meta, resumos, estados):
    linhas = ""
    for chave, d in resumos.items():
        modelo, cond = chave.split("|")
        linhas += (
            f"<tr><td>{html.escape(modelo)}</td><td>{cond}</td>"
            f"<td>{d['respondidas']}/{d['total']}</td>"
            f"<td>{d['acerto_pct']}%</td><td>{d['invencao']}</td>"
            f"<td>{d['abstencao']}</td><td>{d['erro']}</td>"
            f"<td>{d['ilegivel']}</td></tr>")
    estados_txt = "; ".join(
        f"{m}: {e['estado']} ({e['chamadas']} chamadas)"
        for m, e in estados.items())
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Againdex — Document traps scoreboard</title>
<style>body{{font-family:system-ui,sans-serif;max-width:880px;
margin:2rem auto;padding:0 1rem;color:#1d1d1f;line-height:1.5}}
table{{border-collapse:collapse;width:100%;font-size:.92rem}}
td,th{{border-bottom:1px solid #ddd;padding:.45rem .5rem;
text-align:left}} .mut{{color:#6e6e73}}</style></head><body>
<h1>Document traps — reference scoreboard</h1>
<p>Documents that look real, with planted traps: exceptions in
footnotes, totals that don't add up, values that change in the
annex, expired tables, and questions the document simply
doesn't answer. We measure accuracy, invention and honest
abstention, in two conditions: warned not to invent, and not
warned.</p>
<p class="mut">Batch {meta['leva']} · {meta['documentos']}
documents · {meta['perguntas']} questions · {meta['data']} ·
batch hash {meta['hash_leva'][:16]}… Answer key sealed in the
vault; this page shows aggregates only.</p>
<table><tr><th>Model</th><th>Condition</th><th>Answered</th>
<th>Accuracy</th><th>Inventions</th><th>Abstentions</th>
<th>Errors</th><th>Unreadable</th></tr>{linhas}</table>
<p class="mut">Run states: {html.escape(estados_txt)}. Absence
is never zero: provider quota ends are declared partial.</p>
<p><a href="index.html">About this exam room</a> ·
<a href="../empresa/">For companies</a> ·
<a href="../casa/">The house</a></p>
</body></html>"""


def main():
    import provedores
    secret = os.environ.get("SUPABASE_AGAINDEX_SECRET", "")
    if not secret:
        raise SystemExit("sem segredo do cofre, sem leva selada")
    leva = os.environ.get("DOCUMENTOS_LEVA", "leva-01")
    semente = hashlib.sha256(
        (secret + "|documentos|" + leva).encode()).hexdigest()
    docs = gerador.gerar_leva(semente, n_docs=24)
    bruto = json.dumps(docs, ensure_ascii=False).encode("utf-8")
    status = subir_cofre(f"{leva}.json", bruto)
    print(f"leva {leva} no cofre privado (HTTP {status}), "
          f"hash {gerador.hash_leva(docs)[:16]}")
    registros, estados = rodar(docs, provedores.texto)
    # Registros completos também são sensíveis (armadilha por doc):
    try:
        subir_cofre(f"{leva}-registros.json",
                    json.dumps(registros, ensure_ascii=False).encode())
    except Exception as e:
        estados["cofre_registros"] = {"estado": f"falhou: {e}"[:200],
                                      "chamadas": 0}
        print("cofre registros falhou:", e, flush=True)
    meta = {"leva": leva, "documentos": len(docs),
            "perguntas": sum(len(d["perguntas"]) for d in docs),
            "hash_leva": gerador.hash_leva(docs),
            "data": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
    resumos = corretor.resumo(registros)
    por_armadilha = {}
    for r in registros:
        if r["julgamento"] == "falha_chamada":
            continue
        k = f"{r['modelo']}|{r['condicao']}|{r['armadilha']}"
        d = por_armadilha.setdefault(k, {"total": 0})
        d[r["julgamento"]] = d.get(r["julgamento"], 0) + 1
        d["total"] += 1
    aqui = Path(__file__).resolve().parent
    (aqui / "placar.json").write_text(json.dumps(
        {"meta": meta, "resumos": resumos, "estados": estados,
         "por_armadilha": por_armadilha},
        ensure_ascii=False, indent=1), "utf-8")
    (aqui / "placar.html").write_text(
        placar_html(meta, resumos, estados), "utf-8")
    print(json.dumps({"meta": meta, "resumos": resumos,
                      "estados": estados}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        tb = traceback.format_exc()
        for nome in ("SUPABASE_AGAINDEX_SECRET", "GEMINI_API_KEY",
                     "GROQ_API_KEY", "OPENROUTER_API_KEY",
                     "CLOUDFLARE_API_TOKEN"):
            valor = os.environ.get(nome, "")
            if valor:
                tb = tb.replace(valor, "<segredo>")
        print(tb, flush=True)
        aqui = Path(__file__).resolve().parent
        (aqui / "placar.json").write_text(json.dumps(
            {"erro": tb[-2000:]}, ensure_ascii=False, indent=1),
            "utf-8")
        (aqui / "placar.html").write_text(
            "<!DOCTYPE html><html lang=en><meta charset=utf-8>"
            "<title>Document traps scoreboard</title>"
            "<h1>Reference run failed — diagnostic</h1><pre>"
            + html.escape(tb[-2000:]) + "</pre>", "utf-8")
