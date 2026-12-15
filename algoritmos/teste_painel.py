#!/usr/bin/env python3
"""Suíte do painel semanal: determinismo, NÃO DIZ honesto, denominadores."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from algoritmos import painel  # noqa: E402


def main():
    p1, p2 = painel.monta("2026-12-13"), painel.monta("2026-12-13")
    assert p1 == p2, "painel não é determinístico"
    json.dumps(p1, ensure_ascii=False)  # serializável

    cp = p1["codigo_puro_x_olho"]
    assert cp["global_producao_pct"] is None, "global sem contador tem de ser NÃO DIZ"
    assert cp["fatias_medidas_total"] == sum(
        len(f["fatias"]) for f in p1["fases"].values())
    assert cp["pct_fatias_promovidas"] == painel.pct(
        cp["fatias_promovidas_total"], cp["fatias_medidas_total"])

    for fase in p1["fases"].values():
        for f in fase["fatias"]:
            if f["amostra"] and f["concorda"] is not None:
                assert 0 <= f["concorda"] <= f["amostra"], f
                assert f["concordancia_pct"] == painel.pct(f["concorda"], f["amostra"]), f
            if not f["amostra"]:
                assert f["concordancia_pct"] is None, f"denominador zero virou %: {f}"

    lei = p1["leitor_texto_primeiro"]
    if lei.get("ambos_responderam") == 0:
        assert lei["concordancia_codigo_x_olho_pct"] is None, \
            "concordância vácua (0 denominador) não pode virar número"
    vis = p1["visao_olho_usado"]
    # evidencias.json mora no cofre desde 14/12: ausente = NÃO DIZ
    # declarado, nunca número inventado
    assert vis.get("chamadas_de_olho") is None, "evidência não é chamada"
    if "evidencias_gravadas" in vis:
        assert sum(vis["evidencias_por_olho_usado"].values()) == vis["evidencias_gravadas"]
    else:
        assert vis.get("estado"), "fonte ausente tem de declarar NÃO DIZ"

    md = painel.markdown(p1)
    assert "NÃO DIZ" in md and "2026-12-13" in md
    assert painel.pct(1, 0) is None and painel.pct(0, 4) == 0.0
    print("teste_painel: OK")


if __name__ == "__main__":
    main()
