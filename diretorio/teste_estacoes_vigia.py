# -*- coding: utf-8 -*-
"""Vigia das estações: resíduo de língua no dado + piso de cobertura.

Nasceu em 2026-12-16 do defeito provado pelo Fabricio: as
páginas EN/JP carregavam 47 selos "NÃO DIZ" em português
dentro das notas embutidas, com a suíte de línguas verde —
ela conferia a moldura, não o dado. E da regressão histórica
797 -> 386 fichas: cobertura publicada nunca encolhe em
silêncio.

Regras provadas aqui, sobre as páginas PUBLICADAS:
- EN/JP sem selo em português em lugar nenhum (moldura e dado);
- nota detalhada e especialidade traduzidas em EN/JP (nada de
  português rotulado — cobrança do Fabricio em 2026-12-16):
  toda nota/especialidade PT tem tradução guardada em
  diretorio/notas-traducoes.json e a página EN/JP embute a
  tradução, nunca o texto PT;
- horário (campo h) traduzido em EN/JP, estação a estação
  (resíduo da mesma classe, achado em 2026-12-16: "loja
  direta 8:30–17:00 (fim de abr–out)" em EN/JP);
- cenário do dado nativo em EN/JP;
- PT = EN = JP em estações, fichas montadas e identidade;
- contagens das três páginas == diretorio/resumo.json;
- resumo.montadas >= piso de diretorio/piso-cobertura.json
  (a montagem sobe o piso quando a cobertura cresce).

Rodar: python3 -m diretorio.teste_estacoes_vigia
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from diretorio import linguas  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def _dado(pagina):
    html = (RAIZ / pagina).read_text(encoding="utf-8")
    m = re.search(r"const DATA = (.*?);\nconst COORDS", html, re.S)
    if not m:
        return html, None
    return html, json.loads(m.group(1).replace("<\\/", "</"))


def _contas(dado):
    prefs = dado["prefs"]
    stations = [s for p in prefs for s in p["stations"]]
    return {
        "prefs": len(prefs),
        "stations": len(stations),
        "montadas": sum(1 for s in stations if s.get("v")),
        "lidas": sum(p.get("lidas", 0) for p in prefs),
        "por_pref": {p["jp"]: p["lidas"] for p in prefs if p.get("lidas")},
        "identidade": [(p["jp"], s["n"], s["m"], bool(s.get("v")))
                       for p in prefs for s in p["stations"]],
        "notas": [s["v"]["b"]["nota"] for s in stations
                  if s.get("v") and isinstance(s["v"].get("b"), dict)
                  and s["v"]["b"].get("nota")],
        "especialidades": [s["v"]["e"] for s in stations
                           if s.get("v") and s["v"].get("e")],
        "curiosidades": [c for s in stations
                         for c in s.get("cur") or []],
        "horarios": [(s.get("v") or {}).get("h") for s in stations],
        "cenarios": sorted({s["v"]["c"] for s in stations
                            if s.get("v") and s["v"].get("c")}),
    }


resumo = json.loads((RAIZ / "diretorio/resumo.json")
                    .read_text(encoding="utf-8"))
piso = json.loads((RAIZ / "diretorio/piso-cobertura.json")
                  .read_text(encoding="utf-8"))

paginas = {"pt": "diretorio/michi-no-eki.html",
           "en": "diretorio/en/michi-no-eki.html",
           "ja": "diretorio/ja/michi-no-eki.html"}
htmls, contas = {}, {}
for lang, pagina in paginas.items():
    html, dado = _dado(pagina)
    htmls[lang] = html
    ok(dado is not None, f"{lang.upper()}: bloco DATA legível")
    contas[lang] = _contas(dado) if dado else {}

# ---- resíduo de língua no dado (o defeito de 2026-12-16) ----
selos_pt = [pt for pt, _en, _ja in linguas.SELOS_DADO]
for lang in ("en", "ja"):
    residuos = [selo for selo in selos_pt
                if re.search(r"(?<![A-ZÀ-Þ])" + re.escape(selo)
                             + r"(?![A-ZÀ-Þ])", htmls[lang])]
    ok(not residuos,
       f"{lang.upper()}: nenhum selo em português na página "
       f"(resíduo: {residuos or 'nenhum'})")
    ok(len(contas[lang]["notas"]) > 0,
       f"{lang.upper()}: notas do dado presentes "
       f"({len(contas[lang]['notas'])}) — parser não vazio")
# ---- nota e especialidade traduzidas (2026-12-16) ----
import hashlib as _hashlib
_trad = linguas._traducoes_notas()
_textos_pt = (set(contas["pt"]["notas"])
              | set(contas["pt"]["especialidades"])
              | set(contas["pt"]["curiosidades"])
              | {h for h in contas["pt"]["horarios"] if h})
_sem = [t for t in _textos_pt
        if _hashlib.sha256(t.encode("utf-8")).hexdigest()[:16]
        not in _trad]
ok(not _sem,
   f"NOTAS: toda nota/especialidade PT tem tradução guardada "
   f"({len(_textos_pt)} textos, {len(_sem)} sem tradução — "
   f"robô diretorio/traduzir_notas.py traduz)")
for lang in ("en", "ja"):
    _iguais = [t for t in contas[lang]["notas"]
               + contas[lang]["especialidades"]
               + contas[lang]["curiosidades"] if t in _textos_pt]
    ok(not _iguais,
       f"{lang.upper()}: nenhuma nota/especialidade em português "
       f"embutida ({len(_iguais)} resíduo(s))")
    ok(len(contas[lang]["notas"]) == len(contas["pt"]["notas"])
       and len(contas[lang]["especialidades"])
       == len(contas["pt"]["especialidades"])
       and len(contas[lang]["curiosidades"])
       == len(contas["pt"]["curiosidades"]),
       f"{lang.upper()}: notas {len(contas[lang]['notas'])} e "
       f"especialidades {len(contas[lang]['especialidades'])} "
       f"== PT")
    ok("note in Portuguese" not in htmls[lang]
       and "メモはポルトガル語" not in htmls[lang],
       f"{lang.upper()}: sem rótulo de nota em português")
    # horário estação a estação == tradução guardada do PT
    _h_ruins = 0
    for _h_pt, _h_lang in zip(contas["pt"]["horarios"],
                              contas[lang]["horarios"]):
        if not _h_pt:
            if _h_lang:
                _h_ruins += 1
            continue
        _tr = _trad.get(
            _hashlib.sha256(_h_pt.encode("utf-8")).hexdigest()[:16],
            {})
        if _h_lang != _tr.get(lang):
            _h_ruins += 1
    _h_total = sum(1 for h in contas["pt"]["horarios"] if h)
    ok(_h_ruins == 0,
       f"{lang.upper()}: horário traduzido estação a estação "
       f"({_h_total} horários, {_h_ruins} resíduo(s) — robô "
       f"diretorio/traduzir_notas.py traduz)")
ok(not set(contas["en"]["cenarios"]) & set(linguas.CENARIO_DADO),
   f"EN: cenário do dado nativo ({contas['en']['cenarios']})")
ok(not set(contas["ja"]["cenarios"]) & set(linguas.CENARIO_DADO),
   f"JP: cenário do dado nativo ({contas['ja']['cenarios']})")

# ---- piso de cobertura e igualdade PT/EN/JP/resumo ----
ok(resumo["montadas"] >= piso["montadas_minimas"],
   f"PISO: montadas {resumo['montadas']} >= piso "
   f"{piso['montadas_minimas']} (nunca diminui)")
ok(resumo["registro"] == piso["registro"],
   f"PISO: registro {resumo['registro']} == piso {piso['registro']}")
for lang in ("pt", "en", "ja"):
    c = contas[lang]
    ok(c["stations"] == resumo["registro"]
       and c["montadas"] == resumo["montadas"]
       and c["lidas"] == resumo["montadas"]
       and c["por_pref"] == resumo["por_pref"],
       f"{lang.upper()}: contagens == resumo.json "
       f"(estações {c['stations']}, montadas {c['montadas']}, "
       f"lidas {c['lidas']})")
ok(contas["pt"]["identidade"] == contas["en"]["identidade"]
   == contas["ja"]["identidade"],
   "PT = EN = JP: mesma identidade e mesma ficha montada "
   "estação a estação")

# ---- regra de classe: ficha publicada nao some (2026-12-17) ----
# A preservacao da montagem vale pra toda ficha publicada, nao
# so pendente, e tem teto pra sumico em massa abortar.
_fonte_montagem = (RAIZ / "montagem.py").read_text(encoding="utf-8")
ok("TETO_PRESERVACAO" in _fonte_montagem
   and "SUMIU_DA_ENTRADA" in _fonte_montagem,
   "CLASSE: montagem preserva ficha publicada sumida com teto "
   "(defeito 2026-12-17, 811 < piso 812)")

print("FALHAS:", FALHAS if FALHAS else "nenhuma")
sys.exit(1 if FALHAS else 0)
