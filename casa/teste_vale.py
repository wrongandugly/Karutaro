#!/usr/bin/env python3
"""Vigia QUANTO VALE?: sala nova não reverte (sem exemplo CX-5, com sugestão)."""
import json, os, sys
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas=[]
for p in ["casa/vale-laudo2.html","casa/en/vale-laudo2.html","casa/ja/vale-laudo2.html"]:
    h=open(os.path.join(RAIZ,p),encoding="utf-8").read()
    if "91.167" in h or "91,167" in h: falhas.append(p+": exemplo CX-5 voltou")
    if 'id="busca"' not in h or "vale-catalogo.json" not in h: falhas.append(p+": sem digitar-com-sugestão")
cat=json.load(open(os.path.join(RAIZ,"casa/vale-catalogo.json"),encoding="utf-8"))
if len(cat["itens"])<500: falhas.append("catálogo pequeno demais")
dados=json.load(open(os.path.join(RAIZ,"casa/vale-dados.json"),encoding="utf-8"))
if not any(m.get("comparaveis") for m in dados["modelos"].values()): falhas.append("base sem comparáveis")
print("FALHOU:",falhas) if falhas else print("vale ok:",len(cat["itens"]),"modelos no catálogo")
sys.exit(1 if falhas else 0)
