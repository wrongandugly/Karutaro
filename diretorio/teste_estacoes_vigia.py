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

print("FALHAS:", FALHAS if FALHAS else "nenhuma")
sys.exit(1 if FALHAS else 0)
