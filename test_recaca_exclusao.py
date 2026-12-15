# -*- coding: utf-8 -*-
"""Testes offline da exclusão da (re)caça (decisão 2026-12-05):
QUERO fora da caça por decisão registrada em
dados/exclusoes.json (chave "quereres") é PULADO pelo turno
(hunter._fila_da_caca) e pela pista expressa
(hunter._recaca_excluido, usado em corrida.py) — e nenhum
outro QUERO muda de comportamento. Rede nunca."""
import importlib.util, json, os, sys
from pathlib import Path

os.environ.pop("GH_TOKEN", None)
os.environ.pop("GITHUB_TOKEN", None)
_alvo = Path(__file__).resolve().parent / "hunter.py"
spec = importlib.util.spec_from_file_location("hunter_rx", str(_alvo))
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


# ---------- o registro real: 116 fora, com motivo ----------
excl = H._exclusoes_recaca()
ok(116 in excl, "registro: QUERO 116 esta em dados/exclusoes.json")
reg = excl.get(116, {})
ok("esqueça a bota" in (reg.get("motivo") or ""),
   "registro: motivo do 116 cita o fechamento como teste")
ok(reg.get("data") == "2026-12-05",
   "registro: data da aprovacao da exclusao (2026-12-05)")
ok(H._recaca_excluido(116) is not None,
   "predicado: _recaca_excluido(116) devolve o registro")
ok(H._recaca_excluido(115) is None,
   "predicado: _recaca_excluido(115) = None (caca normal)")

# ---------- a fila do turno pula o 116 e so ele ----------
W116 = {"number": 116, "kind": "produto", "active": True,
        "what": "Bota para snow número 29"}
W115 = {"number": 115, "kind": "produto", "active": True,
        "what": "outro querer qualquer"}
WINATIVO = {"number": 999, "kind": "produto", "active": False,
            "what": "querer desligado"}
fila = H._fila_da_caca([W116, W115, WINATIVO])
nums = [w["number"] for w in fila]
ok(116 not in nums, "fila: QUERO 116 PULADO da (re)caca")
ok(115 in nums, "fila: QUERO 115 elegivel NAO e pulado")
ok(999 not in nums, "fila: inativo segue fora, como sempre")

# ---------- a exclusao mora no registro, nao no querer ----------
# 2026-12-15: wants.json/results-116.json saíram do repo público na
# faxina de privacidade de 14/12 (banco bruto mora no cofre). O teste
# não exige dado privado na raiz; a exclusão segue provada pelo
# registro em dados/exclusoes.json + fila sintética acima. Se os
# arquivos vivos voltarem à raiz, o 116 tem que estar lá e ativo.
_repo = Path(__file__).resolve().parent
if (_repo / "wants.json").exists():
    _w = json.loads((_repo / "wants.json").read_text(encoding="utf-8"))
    _w116 = next((w for w in _w if w.get("number") == 116), None)
    ok(_w116 is not None and _w116.get("active") is True,
       "wants.json: QUERO 116 continua la, ativo (nada apagado)")

print()
if FALHAS:
    print(f"{len(FALHAS)} FALHA(S):")
    for f in FALHAS:
        print(" -", f)
    sys.exit(1)
print("TODOS OS TESTES DA EXCLUSAO DA (RE)CACA PASSARAM")
