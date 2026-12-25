# -*- coding: utf-8 -*-
"""Regressao 2026-12-25: 15 falhas seguidas da caca.

Wants reconstruidos na opcao A vieram sem a URL do portal no
details e o mapa-sites.json ficou no cofre: a passada leve tinha
0 candidatos por construcao, o turno inteiro morria vazio e o
loop repetia a cada 30 min queimando cota do olho no plano.
Conserto: _url_cadastro cai pro cadastro-michi.json (repo),
leve sem candidato cai pra busca, disjuntor para o turno apos
8 entregas vazias seguidas. Offline, sem rede.
"""
import importlib.util
from pathlib import Path

_alvo = Path(__file__).resolve().parent / "hunter.py"
spec = importlib.util.spec_from_file_location("hunter_url", str(_alvo))
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


# want reconstruido: sem URL no details, sem note de onda
w = {"number": 682, "kind": "fato",
     "what": "道の駅 たくみの里 (群馬県利根郡みなかみ町)",
     "details": "Fila reconstruida 2026-12-24 (cofre 402): leia "
                "a pagina oficial.",
     "note": ""}
ok(H._url_cadastro(w).startswith("http"),
   "reconstruido sem URL: cadastro devolve portal")

# want de onda com URL em branco no details
w2 = {"number": 349, "kind": "fato",
      "what": "道の駅 やどりきテラス　清流の里 (神奈川県足柄上郡松田町)",
      "details": "Comece pela página oficial:  — e siga os links.",
      "note": "onda-robo-auto"}
ok(H._url_cadastro(w2) == "",
   "cadastro sem URL: NAO DIZ (busca de resgate assume)")

# URL no details continua mandando
w3 = {"number": 254, "kind": "fato",
      "what": "道の駅 しょうわ (秋田県潟上市)",
      "details": "Comece pela página oficial: "
                 "https://example.jp/465 — siga.",
      "note": "onda"}
ok(H._url_cadastro(w3) == "https://example.jp/465",
   "URL no details tem prioridade")

# nao-estacao nao inventa URL
ok(H._url_cadastro({"what": "Onsen em Nagano",
                    "details": ""}) == "",
   "nao-estacao: sem URL inventada")

# disjuntor presente no loop do turno
src = _alvo.read_text(encoding="utf-8")
ok("vazias_seguidas >= 8" in src, "disjuntor de 8 vazias existe")
ok("busca de resgate" in src, "leve sem candidato cai pra busca")

print(f"\n{len(FALHAS)} falha(s)")
raise SystemExit(1 if FALHAS else 0)
