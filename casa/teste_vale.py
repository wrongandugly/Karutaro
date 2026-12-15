#!/usr/bin/env python3
"""Vigia QUANTO VALE?: sala nova não reverte (sem exemplo CX-5, com sugestão)."""
import datetime, json, os, sys
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas=[]
for p in ["casa/vale-laudo2.html","casa/en/vale-laudo2.html","casa/ja/vale-laudo2.html"]:
    h=open(os.path.join(RAIZ,p),encoding="utf-8").read()
    if "91.167" in h or "91,167" in h: falhas.append(p+": exemplo CX-5 voltou")
    if 'id="busca"' not in h or "vale-catalogo.json" not in h: falhas.append(p+": sem digitar-com-sugestão")
    if 'id="populares"' not in h: falhas.append(p+": sala pode abrir vazia (sem populares)")
cat=json.load(open(os.path.join(RAIZ,"casa/vale-catalogo.json"),encoding="utf-8"))
if len(cat["itens"])<500: falhas.append("catálogo pequeno demais")
dados=json.load(open(os.path.join(RAIZ,"casa/vale-dados.json"),encoding="utf-8"))
if not any(m.get("comparaveis") for m in dados["modelos"].values()): falhas.append("base sem comparáveis")

# --- Portoes de qualidade da base (15/12/2026) ---
# Antes o vigia passava com 18/94 anos de shaken (2027/2028), 10 pecas/
# eletrodomestico e o N-BOX inalcancavel pela sugestao.
sys.path.insert(0, os.path.join(RAIZ,"casa"))
import vale_robo
ano_hoje=datetime.date.today().year
for nome,entrada in dados["modelos"].items():
    for c in entrada.get("comparaveis") or []:
        if c["ano"]>ano_hoje: falhas.append(f"{nome}: ano futuro {c['ano']} ({c['titulo'][:40]})")
        if vale_robo.LIXO.search(c["titulo"]): falhas.append(f"{nome}: peca na base ({c['titulo'][:40]})")
# Fixtures do parser: shaken nao e ano do carro; km decimal nao perde o inteiro.
casos=[
 ("ホンダ N-BOXカスタム 4WD 車検令和9年9月 走行8.7万km",(None,87000)),
 ("★トヨタ アクア S★ H25年式 NHP10 車検令和10年6月まで",(2013,None)),
 ("車検付き!平成25年 トヨタ アクア 車検10年7月迄",(2013,None)),
 ("27年式 N-BOX 車検*令和10年12月",(2015,None)),
 ("30年ワゴンR 実走行7.3万キロ 車検令和9年10月",(2018,73000)),
 ("平成26年 CX-5 車検整備付 9.8Mキロ",(2014,98000)),
 ("令和7年式 デイズ 車検2年付き",(2025,None)),
 ("タント H22年149,000㌔ 車検令和9年12月",(2010,149000)),
]
for titulo,esperado in casos:
    if vale_robo.ano_km(titulo)!=esperado:
        falhas.append(f"parser: {titulo[:30]} -> {vale_robo.ano_km(titulo)} != {esperado}")
# Cobertura alcancavel pela sugestao (nome do catalogo, caixa/geracao a parte).
def chave(n): return n.split(" (")[0].lower()
base={chave(n) for n,e in dados["modelos"].items()
      if len(e.get("comparaveis") or [])>=5 or e.get("mota")}
alcancaveis={chave(f"{m} {mo}") for m,mo,ja in cat["itens"]} & base
# Catraca: 10 em 15/12/2026 apos limpeza (11 antes, 1 era Sienta so com
# comparavel de shaken). Nao regredir sem decisao registrada.
if len(alcancaveis)<10: falhas.append(f"cobertura alcancavel regrediu: {len(alcancaveis)}")
if "honda n-box" not in alcancaveis: falhas.append("N-BOX inalcancavel pela sugestao")
print("FALHOU:",falhas) if falhas else print("vale ok:",len(cat["itens"]),"modelos no catálogo")
sys.exit(1 if falhas else 0)
