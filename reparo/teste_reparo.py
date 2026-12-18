#!/usr/bin/env python3
"""Simulacao de regressao: encolheu, teto vazou, defeito sem bom."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reparo.reparo import reparar, ALVOS, medir

def montar(raiz, resumo_montadas, pagina_bytes, teto):
    for alvo in ALVOS:
        p = os.path.join(raiz, alvo["path"]); os.makedirs(os.path.dirname(p), exist_ok=True)
        if alvo["path"].endswith("resumo.json"):
            open(p, "w", encoding="utf-8").write(json.dumps({"montadas": resumo_montadas}))
        elif alvo["path"] == "board.json":
            open(p, "w", encoding="utf-8").write(json.dumps({"quadro": [], "ceiling": teto}))
        else:
            open(p, "wb").write(b"AGAINDEX weatherfit " + b"x" * pagina_bytes)

with tempfile.TemporaryDirectory() as raiz:
    montar(raiz, 797, 5000, None)
    estado = {"commit_atual": "bom123"}
    bons = {}
    def guardar(path, commit):
        return bons.get(path)
    rel = reparar(raiz, estado, guardar)
    assert rel["verde"] and len(rel["saudaveis"]) == len(ALVOS), rel
    for alvo in ALVOS:
        bons[alvo["path"]] = open(os.path.join(raiz, alvo["path"]), "rb").read()
    # regressao conhecida: diretorio encolheu 797->386, pagina menor, teto vazou
    montar(raiz, 386, 100, 200000)
    rel = reparar(raiz, estado, guardar)
    tipos = {e["tipo"] for e in rel["reparados"]}
    assert "contagem_encolheu" in tipos and "pagina_encolheu" in tipos and "teto_vazado" in tipos, rel
    assert json.load(open(os.path.join(raiz, "diretorio/resumo.json"), encoding="utf-8"))["montadas"] == 797
    assert b"200000" not in open(os.path.join(raiz, "board.json"), "rb").read()
    # defeito sem versao boa segura -> chama humano, nao chuta
    montar(raiz, 10, 100, None)
    rel = reparar(raiz, estado, lambda p, c: None)
    assert rel["chamar_humano"] and not rel["verde"], rel
print("teste_reparo: OK (saudavel, reparo conhecido, humano no desconhecido)")
