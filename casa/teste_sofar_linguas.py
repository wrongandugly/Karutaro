#!/usr/bin/env python3
"""Suíte SO FAR JP/EN: vigia, moldura nativa, contadores/datas reais idênticos."""
import os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)
r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/sofar_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: JP/EN em dia com a fonte PT")
def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()
pt = ler("casa/sofar.html")
paginas = {"ja": ler("casa/ja/so-far/index.html"), "en": ler("casa/en/so-far/index.html")}
marcadores = {'ja': ['私の人生を印刷', '第一幕', '推定', '正確', '人生のレシート', '10億秒'], 'en': ['PRINT MY LIFE', 'ACT 1', 'ESTIMATE', 'EXACT', 'RECEIPT OF LIFE', '1 billion seconds']}
residuos = ['IMPRIMIR MINHA VIDA', 'ATO 1', 'ESTIMATIVA', 'NOTA DA VIDA', 'Você já viveu', 'sua mãe']
for lang, html in paginas.items():
    confere(f'lang="{lang}"' in html, f"sofar/{lang} lang certo")
    for m in marcadores[lang]:
        confere(m in html, f"sofar/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"sofar/{lang} sem resíduo {res!r}")
    confere("agx-build" in html and "2026-12-12-sofar" in html, f"sofar/{lang} carimbo")
    confere('href="../../sofar.html"' in html or 'href="../../carta/"' in html,
            f"sofar/{lang} seletor volta ao PT")
confere('href="en/so-far/"' in pt and 'href="ja/so-far/"' in pt or
        'href="../en/so-far/"' in pt and 'href="../ja/so-far/"' in pt,
        "sofar PT seletor EN/日本語")
# dado idêntico: constantes de conta e data-exemplo nas três línguas
for lang, html in paginas.items():
    for c in ["var SYNODIC = 29.53059", "var EXP_JP = 84", "var EXP_WORLD = 73",
              "var DEMO = '1990-03-15'", "days * 100000", "days * 23040"]:
        confere(c in html, f"sofar/{lang} conta idêntica {c!r}")
print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
