#!/usr/bin/env python3
"""Suíte WEEKLY LISTS JP/EN: vigia, moldura nativa, citações/fonte/data idênticas."""
import os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)
r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/listas_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: JP/EN em dia com a fonte PT")
def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()
pt = ler("casa/lista-mock.html")
paginas = {"ja": ler("casa/ja/weekly-lists/index.html"), "en": ler("casa/en/weekly-lists/index.html")}
marcadores = {'ja': ['証明済みバンクから生まれるリスト', '貸切風呂のある温泉', '記載なし', '無料シャワーのカフェ', '2026年12月10日'], 'en': ['Lists born from the proven bank', 'Onsen with a private bath', 'NOT STATED', 'Free-shower cafes', 'Dec 10, 2026']}
residuos = ['Listas que nascem', 'Tem banho privativo', 'ver a ficha', 'lido em', 'aceita visita de um dia', 'NÃO DIZ']
for lang, html in paginas.items():
    confere(f'lang="{lang}"' in html, f"listas/{lang} lang certo")
    for m in marcadores[lang]:
        confere(m in html, f"listas/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"listas/{lang} sem resíduo {res!r}")
    confere("agx-build" in html and "2026-12-12-listas" in html, f"listas/{lang} carimbo")
    confere('href="../../lista-mock.html"' in html or 'href="../../carta/"' in html,
            f"listas/{lang} seletor volta ao PT")
confere('href="en/weekly-lists/"' in pt and 'href="ja/weekly-lists/"' in pt or
        'href="../en/weekly-lists/"' in pt and 'href="../ja/weekly-lists/"' in pt,
        "listas PT seletor EN/日本語")
# dado idêntico: citações japonesas e itens nas três línguas
def trechos(h): return re.findall(r'<p class="trecho" lang="ja">(.*?)</p>', h, re.S)
for lang, html in paginas.items():
    confere(trechos(html) == trechos(pt), f"listas/{lang} citações idênticas ({len(trechos(pt))})")
    confere(html.count('class="item"') == pt.count('class="item"'),
            f"listas/{lang} itens em igual número")
    confere("../../capas/weekly-lists.webp" in html, f"listas/{lang} capa no caminho certo")
print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
