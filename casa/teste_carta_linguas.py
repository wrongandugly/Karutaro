#!/usr/bin/env python3
"""Suíte SUNDAY LETTER JP/EN: vigia, moldura nativa, edição datada intacta, sem promessa de e-mail."""
import os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)
r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/carta_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: JP/EN em dia com a fonte PT")
def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()
pt = ler("casa/carta/index.html")
paginas = {"ja": ler("casa/ja/sunday-letter/index.html"), "en": ler("casa/en/sunday-letter/index.html")}
marcadores = {'ja': ['日曜の手紙', '手紙 第1号', 'メールを送っていません', 'この端末に保存'], 'en': ['SUNDAY LETTER', 'LETTER No. 1', 'does not send email', 'Save on this device']}
residuos = ['RECEBER TODA SEMANA', 'Guardar neste aparelho', 'PRÓXIMA CARTA', 'Abrir a carta</button>']
for lang, html in paginas.items():
    confere(f'lang="{lang}"' in html, f"carta/{lang} lang certo")
    for m in marcadores[lang]:
        confere(m in html, f"carta/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"carta/{lang} sem resíduo {res!r}")
    confere("agx-build" in html and "2026-12-12-carta" in html, f"carta/{lang} carimbo")
    confere('href="../../carta/"' in html or 'href="../../carta/"' in html,
            f"carta/{lang} seletor volta ao PT")
confere('href="en/sunday-letter/"' in pt and 'href="ja/sunday-letter/"' in pt or
        'href="../en/sunday-letter/"' in pt and 'href="../ja/sunday-letter/"' in pt,
        "carta PT seletor EN/日本語")
# edição nº 1 intacta: números antigos e texto da carta nas três línguas
for lang, html in paginas.items():
    for c in ["6.250 fatos", "3.492 são NÃO DIZ", "11 de dezembro de 2026",
              "Prezado leitor,", "¥2.740"]:
        confere(c in html, f"carta/{lang} edição intacta {c!r}")
print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
