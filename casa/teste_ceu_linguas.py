#!/usr/bin/env python3
"""Suíte THE SKY NOW JP/EN: vigia, moldura nativa, leitura ~20min/busca 5min intactas."""
import os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)
r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/ceu_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: JP/EN em dia com a fonte PT")
def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()
pt = ler("casa/ceu-cenas.html")
paginas = {"ja": ler("casa/ja/the-sky-now/index.html"), "en": ler("casa/en/the-sky-now/index.html")}
marcadores = {'ja': ['いまの空', '熱源', 'ロボットの最後の読み取り', '約20分ごと', '5分ごと'], 'en': ['THE SKY NOW', 'HEAT SPOTS', 'Robot’s last reading', 'every ~20 minutes', 'every 5 minutes']}
residuos = ['O CÉU AGORA', 'lendo o céu', 'Última leitura do robô', 'FOCOS DE CALOR', 'A terra tremeu']
for lang, html in paginas.items():
    confere(f'lang="{lang}"' in html, f"ceu/{lang} lang certo")
    for m in marcadores[lang]:
        confere(m in html, f"ceu/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"ceu/{lang} sem resíduo {res!r}")
    confere("agx-build" in html and "2026-12-12-ceu" in html, f"ceu/{lang} carimbo")
    confere('href="../../ceu-cenas.html"' in html or 'href="../../carta/"' in html,
            f"ceu/{lang} seletor volta ao PT")
confere('href="en/the-sky-now/"' in pt and 'href="ja/the-sky-now/"' in pt or
        'href="../en/the-sky-now/"' in pt and 'href="../ja/the-sky-now/"' in pt,
        "ceu PT seletor EN/日本語")
for lang, html in paginas.items():
    confere("setInterval(()=>{ if(!document.hidden) carrega(); }, 5*60*1000)" in html,
            f"ceu/{lang} busca a cada 5 min intacta")
    confere("ceu-agora.json" in html and "ceu-pontos.json" in html,
            f"ceu/{lang} fontes do robô intactas")
    confere("(A.gerado_em||'—')" in html, f"ceu/{lang} idade real da leitura escrita")
print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
