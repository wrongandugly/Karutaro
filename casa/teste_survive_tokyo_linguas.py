#!/usr/bin/env python3
"""Suíte SURVIVE TOKYO EN/JP: fonte PT em dia, moldura nativa, preço idêntico."""
import os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)

r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/survive_tokyo_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: EN/JP em dia com a fonte PT")

def ler(*partes):
    return open(os.path.join(RAIZ, *partes), encoding="utf-8").read()

pt = ler("casa", "survive-tokyo", "index.html")
confere('href="../en/survive-tokyo/"' in pt and 'href="../ja/survive-tokyo/"' in pt,
        "sala PT tem seletor EN/日本語")

marcadores = {
 "en": ["One day only", "The tight week", "Night at the shower cafe", "VERDICT",
        "WHERE THE PRICES COME FROM", "declared estimate", "Shower-Cafe Dweller"],
 "ja": ["1日だけ", "カツカツの1週間", "シャワーカフェで一晩", "判定",
        "価格の出典", "明記した推定値", "シャワーカフェ住人"],
}
# nomes de modo PT só podem existir como chave do mapa BEST (recorde salvo)
residuos = ["Jogar de novo", "Copiar veredito",
            "DIÁRIO DE BORDO", "estimativa declarada do jogo", "não cabe no bolso",
            "Sobreviveu", "SALA DE SOBREVIVÊNCIA"]

def numeros(html):
    precos = re.findall(r"preco:(-?\d+)", html)
    energias = re.findall(r"energia:(-?\d+)", html)
    yen = sorted(re.sub(r"[.,]", "", v) for v in re.findall(r"¥[\d.,]+", html))
    return precos, energias, yen

for lang, marcas in marcadores.items():
    html = ler("casa", lang, "survive-tokyo", "index.html")
    confere(f'lang="{lang}"' in html, f"survive-tokyo/{lang} lang certo")
    for m in marcas:
        confere(m in html, f"survive-tokyo/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"survive-tokyo/{lang} sem resíduo {res!r}")
    confere("agx-build" in html, f"survive-tokyo/{lang} carimbo de versão")
    confere("var BEST=" in html, f"survive-tokyo/{lang} recorde traduzido na exibição")
    confere(numeros(html) == numeros(pt),
            f"survive-tokyo/{lang} preços/energia/¥ idênticos ao PT")
    outra = "ja" if lang == "en" else "en"
    confere('href="../../survive-tokyo/"' in html
            and f'href="../../{outra}/survive-tokyo/"' in html,
            f"survive-tokyo/{lang} seletor PT/{outra.upper()}")

print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
