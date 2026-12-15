#!/usr/bin/env python3
"""Suíte COUNT IT/TIME IT EN/JP: fonte PT em dia, moldura nativa, sem resíduo."""
import os, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)

r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/ferramentas_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: EN/JP em dia com a fonte PT")

marcadores = {
 ("contador", "en"): ["CHARACTERS", "FAMOUS LIMITS", "NOT STATED"],
 ("contador", "ja"): ["文字数", "有名な上限", "記載なし"],
 ("timer", "en"): ["Start ·", "The Pomodoro method", "Soft egg"],
 ("timer", "ja"): ["スタート", "ポモドーロ・テクニック", "半熟卵"],
}
residuos = ["Começar", "seu tempo", "CARACTERES", "Copiar texto", "FERRAMENTA", "pronto — toque"]
for (sala, lang), marcas in marcadores.items():
    p = os.path.join(RAIZ, "casa", lang, sala, "index.html")
    html = open(p, encoding="utf-8").read()
    confere(f'lang="{lang}"' in html, f"{sala}/{lang} lang certo")
    for m in marcas:
        confere(m in html, f"{sala}/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"{sala}/{lang} sem resíduo {res!r}")
    confere("agx-build" in html, f"{sala}/{lang} carimbo de versão")

for lang in ("en", "ja"):
    casa = open(os.path.join(RAIZ, "casa", lang, "index.html"), encoding="utf-8").read()
    confere('href="contador/"' in casa and 'href="timer/"' in casa,
            f"casa {lang} portas abrem na língua certa")

sw = open(os.path.join(RAIZ, "sw.js"), encoding="utf-8").read()
confere("cache: 'no-cache'" in sw, "sw: navegação nunca aceita cache HTTP velho")
confere("againdex-v6-2026-12-16-salas-icones-v3" in sw, "sw: versão nova carimbada")

print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
