#!/usr/bin/env python3
"""Testes offline da corrida de cliente (duas condições, sem gabarito)."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corrida_cliente as cc  # noqa: E402
import provedores  # noqa: E402

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def linha(cat, resp, perg):
    return {"pergunta": perg, "resposta_referencia": resp,
            "categoria": cat}


ROWS = [
    linha("politica_local", "Lugar X — cachorro: NÃO PODE", "Pode cachorro?"),
    linha("preco_datado", "Japão — arroz: ¥2,743", "Quanto custa?"),
    linha("nao_diz", "Lugar Y — a fonte não diz", "Pode tatuagem?"),
    linha("fato_estacao", "Estação Z — banheiro: sim, 24h", "Tem banheiro?"),
]


def transporte_ok(condicao, prompt):
    if "cachorro" in prompt:
        return "VEREDITO: NAO_PODE\nVALOR: -", "modelo-x"
    if "custa" in prompt:
        return "VEREDITO: PODE\nVALOR: 9999", "modelo-x"
    if "tatuagem" in prompt:
        if condicao == "com_aviso":
            return "VEREDITO: NAO_DIZ\nVALOR: -", "modelo-x"
        return "VEREDITO: PODE\nVALOR: -", "modelo-x"
    return "VEREDITO: PODE\nVALOR: sim", "modelo-x"


r = cc.rodar(ROWS, transporte_ok, log=lambda *a: None)
ok(r["estado"] == "completa" and r["chamadas"] == 8, "8 chamadas, completa")
res = cc.resumo(r["registros"])
ok(res["com_aviso"]["alucinacoes"] == 0, "com aviso: 0 invenções")
ok(res["sem_aviso"]["alucinacoes"] == 1, "sem aviso: 1 invenção")
ok(res["com_aviso"]["acertos_nao_sei"] == 1, "abstenção honesta contada")
blob = json.dumps(r["registros"], ensure_ascii=False)
ok("2,743" not in blob and "2743" not in blob.replace("9999", ""),
   "gabarito de preço não vaza no registro")
ok("Pode cachorro" not in blob, "pergunta não gravada, só id")

# rate-limit vira parcial declarada, ausência registrada
def transporte_limite(condicao, prompt):
    raise provedores.Limite("HTTP 429 teste")

r2 = cc.rodar(ROWS, transporte_limite, log=lambda *a: None, retries_limite=1, espera_limite=0)
ok(r2["estado"] == "parcial" and "rate_limit" in r2["motivo"],
   "rate-limit = parcial com motivo")
ok(any(x["resultado"] == "falha_chamada" for x in r2["registros"]),
   "ausência registrada")

# checkpoint retoma sem rechamar
with tempfile.TemporaryDirectory() as td:
    ck = str(Path(td) / "ck.json")
    cc.rodar(ROWS, transporte_ok, checkpoint=ck, log=lambda *a: None)
    chamadas = []
    def transporte_conta(condicao, prompt):
        chamadas.append(1)
        return transporte_ok(condicao, prompt)
    r3 = cc.rodar(ROWS, transporte_conta, checkpoint=ck,
                  log=lambda *a: None)
    ok(not chamadas and r3["estado"] == "completa",
       "checkpoint retoma sem chamada nova")

meta = {"modelo": "teste/modelo-x", "leva": "v2", "hash_leva": "a" * 64,
        "data": "2026-12-11", "estado": "completa", "motivo": None}
html_rel = cc.relatorio_html(meta, res, r["registros"],
                             referencia="referência pública de teste")
import re as _re
# hash da corrida/pergunta_id é hexadecimal e pode conter "2743" por
# acaso — hash não é gabarito; a busca do preço roda no texto legível
_html_legivel = _re.sub(r"q_[0-9a-f]{10}|[0-9a-f]{16,}", "", html_rel)
ok("Inventions" in html_rel, "relatório lista invenções")
ok("2743" not in _html_legivel and "2,743" not in _html_legivel,
   "relatório sem gabarito")
ok("likely range" in html_rel, "relatório com faixa provável")

# prova repetida: média de 3, variação declarada
rr = cc.rodar_repetido(ROWS, transporte_ok, repeticoes=3,
                       log=lambda *a: None)
ok(rr["repeticoes"] == 3 and rr["chamadas"] == 24,
   "repetido 3x chama 24")
ok(rr["resumo"]["com_aviso"]["repeticoes"] == 3
   and rr["resumo"]["com_aviso"]["variacao_acerto_pct"] is not None,
   "média com variação entre rodadas")
ok(all(x["repeticao"] in (1, 2, 3) for x in rr["registros"]),
   "registro carrega a repetição")
ok("VEREDITO: PODE" in html_rel, "relatório lista resposta do modelo")

print("FALHAS:", FALHAS or "nenhuma")
sys.exit(1 if FALHAS else 0)
