# -*- coding: utf-8 -*-
"""Testes offline da montagem do diretorio — correcao B33
(auditoria 2026-12-02): no join onda×cadastro, o `name` do
registro da onda e SUBSTITUIDO pelo nome do cadastro MLIT
(fonte autoritativa). Caso provado: wave-hokkaido, want 121 —
a onda trazia "南" (truncado) e o cadastro diz "南ふらの".
Rede nunca; olho nunca."""
import importlib.util, sys
from pathlib import Path

_RAIZ = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "montagem", str(_RAIZ / "montagem.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

FALHAS = []
def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)

# A estacao do caso real, em versao sintetica: a base traz o nome
# cortado ("南"), o cadastro traz o nome completo ("南ふらの").
ENTRY = {"pref": "北海道", "nome": "南", "cad_nome": "南ふらの",
         "municipio": "空知郡南富良野町"}
REC_ONDA = {"name": "南", "muni": "空知郡南富良野町",
            "want_number": 121, "banho": {"tem": False}}

# ---------- o join casa pelo nome truncado + municipio ----------
estacoes = [ENTRY]
idx, _col = M.indice_registro(estacoes)
i = idx.get(("北海道", "空知郡南富良野町",
             M.norm_name(REC_ONDA.get("name"))))
ok(i == 0, "B33: o join casa a onda truncada com o cadastro "
           "(nome normalizado + municipio)")

# ---------- e o nome que sai e o do CADASTRO ----------
joined = M._com_nome_do_cadastro(REC_ONDA, estacoes[i])
ok(joined["name"] == "南ふらの",
   "B33: registro unido carrega o nome do cadastro (南ふらの)")
ok(REC_ONDA["name"] == "南",
   "B33: o registro da onda de origem nao e tocado (copia)")

# ---------- a mescla classico+novo nao ressuscita o truncado ----
merged_vazio = {c: {"verdict": "nao_diz", "quote": "", "url": "",
                    "conflito": None}
                for c in ("onsen", "car_sleep", "dog", "status",
                          "preco", "horario")}
novo = M._registro_novo(ENTRY, merged_vazio,
                        [{"name": "南ふらの", "url": "http://x",
                          "read_at": "2026-11-30"}], 121, "completa")
ok(novo["name"] == "南ふらの",
   "B33: registro novo ja nasce com o nome do cadastro")
sobre = M._sobrepor(dict(REC_ONDA), novo)
ok(sobre["name"] == "南ふらの",
   "B33: _sobrepor (classica+releitura) carrega o nome do cadastro")

print()
if FALHAS:
    print(f"FALHOU: {len(FALHAS)} teste(s): {FALHAS}")
    sys.exit(1)
print("TODOS OS TESTES DA MONTAGEM (B33) PASSARAM")
