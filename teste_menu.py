#!/usr/bin/env python3
"""Vigia do menu v3: topo limpo, sem fileira de links, Empresas destacado."""
import glob, os, re, sys
RAIZ = os.path.dirname(os.path.abspath(__file__))
falhas = []
for padrao in ("casa/**/*.html", "diretorio/**/*.html", "cesta/**/*.html"):
    for full in sorted(glob.glob(os.path.join(RAIZ, padrao), recursive=True)):
        s = open(full, encoding="utf-8", errors="ignore").read()
        if "agxnav" not in s and 'class="top"' not in s:
            continue
        path = os.path.relpath(full, RAIZ)
        if path.endswith("vale-mapa.html"): continue  # mock noindex
        if "agxnav-v3" not in s:
            falhas.append(f"{path}: sem menu v3")
        if re.search(r'<span class="agxlinks">|<div class="agxlinks">', s):
            falhas.append(f"{path}: fileira de links velha voltou")
        if "agxemp-destaque" not in s:
            falhas.append(f"{path}: Empresas sem destaque")
# home: util primeiro nas tres linguas
for path, primeira in [("casa/index.html","weatherfit.html"),
                       ("casa/en/index.html","weatherfit.html"),
                       ("casa/ja/index.html","weatherfit.html")]:
    s = open(os.path.join(RAIZ,path), encoding="utf-8").read()
    portas = re.findall(r'<a class="(?:porta|mini|subporta|karu|carta)[^"]*" href="([^"]+)"', s)
    if len(portas) != 19:
        falhas.append(f"{path}: home sem paridade de 19 portas ({len(portas)})")
    if not portas or not portas[0].endswith(primeira):
        falhas.append(f"{path}: WeatherFit nao e a primeira porta ({portas[:1]})")
if falhas:
    print("MENU V3 FALHOU:"); [print(" ", f) for f in falhas]; sys.exit(1)
print("menu v3 ok: topo limpo, Empresas destacado, WeatherFit primeiro")
