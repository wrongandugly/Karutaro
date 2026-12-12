#!/usr/bin/env python3
"""Suíte THIS OR THAT? EN/JP: fonte PT em dia, estrutura idêntica, sem resíduo."""
import os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)
def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()

r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/this-or-that-linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: EN/JP em dia com a fonte PT")

def estrutura(html):
    metas = re.findall(r'\{id:"(\w+)",nome:"[^"]+",glifo:"([^"]+)",cor:"([^"]+)"', html)
    duelos = re.findall(r'^\s*\["[^"]+","([^"]+)","[^"]+","(\w+)",\s*"[^"]+","([^"]+)","[^"]+","(\w+)"\]',
                        html, re.M)
    return metas, duelos

pt = ler("casa/this-or-that/index.html")
confere('href="../en/this-or-that/"' in pt and 'href="../ja/this-or-that/"' in pt,
        "sala PT tem seletor EN/日本語")

marcadores = {
 "en": ["House Mix", "The Root Keeper", "12 duels", "play and compare", "Your 12 choices:"],
 "ja": ["家のミックス", "根っこの守り人", "二択12問", "遊んで比べてみて", "あなたの12の選択"],
}
residuos = ["duelo de escolhas", "Sala de escolhas", "toque no que é mais você",
            "Voltar uma", "Trocar de tema", "Não tem resposta certa", "Baixar o card",
            "Jogar de novo", "Seu perfil", "Suas 12 escolhas", "Mistura da casa",
            "Comida de verdade", "joga e compara", "Meu perfil:", "Minhas escolhas:"]
for lang, marcas in marcadores.items():
    html = ler(f"casa/{lang}/this-or-that/index.html")
    confere(f'lang="{lang}"' in html, f"{lang} lang certo")
    for m in marcas:
        confere(m in html, f"{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"{lang} sem resíduo {res!r}")
    confere("agx-build" in html, f"{lang} carimbo de versão")
    confere(estrutura(html) == estrutura(pt),
            f"{lang} estrutura idêntica ao PT (temas/glifos/cores/traços)")
    confere('href="../../this-or-that/"' in html, f"{lang} seletor volta pro PT")
    outro = "ja" if lang == "en" else "en"
    confere(f'href="../../{outro}/this-or-that/"' in html, f"{lang} seletor pra {outro}")

print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
