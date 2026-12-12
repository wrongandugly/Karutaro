#!/usr/bin/env python3
"""Suíte BATTLE DRAW EN/JP: fonte PT em dia, moldura nativa, sem resíduo,
seletor nas 3 línguas, função/dado idênticos."""
import os, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)

r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/duelo_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: EN/JP em dia com a fonte PT")

marcadores = {
 "en": ["BATTLE DRAW", "DRAW. DEPLOY. CRASH.", "paint your army", "🔴 RED WINS!",
        "label:'Gorilla'", "label:'Machine Gun'", "▶ FIGHT", "⚔️ Demo"],
 "ja": ["BATTLE DRAW", "描いて、戦って、眺める。", "紙のマップに軍隊を描こう", "🔴 赤の勝ち！",
        "label:'ゴリラ'", "label:'機関銃'", "▶ たたかう", "⚔️ お手本"],
}
residuos = ["Vermelho", "LUTAR", "PARAR", "Exemplo", "sala · DUELO", "pinte o exército",
            "label:'Gorila'", "label:'Metralhadora'", "cat:'FERA'", "Fim de batalha"]
for lang, marcas in marcadores.items():
    p = os.path.join(RAIZ, "casa", lang, "duelo", "index.html")
    html = open(p, encoding="utf-8").read()
    confere(f'lang="{lang}"' in html, f"duelo/{lang} lang certo")
    for m in marcas:
        confere(m in html, f"duelo/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"duelo/{lang} sem resíduo {res!r}")
    confere("agx-build" in html, f"duelo/{lang} carimbo de versão")
    confere('href="../../duelo.html"' in html, f"duelo/{lang} seletor volta ao PT")
    # função/dado idênticos à fonte PT
    for dado in ["CAP = 110", "hp:460", "hp:540", "spawnUnit('red', 'gorilla', 66, 260)",
                 "i < 14", "window.__duel"]:
        confere(dado in html, f"duelo/{lang} dado/função {dado!r}")

pt = open(os.path.join(RAIZ, "casa", "duelo.html"), encoding="utf-8").read()
confere('href="en/duelo/"' in pt and 'href="ja/duelo/"' in pt,
        "duelo PT seletor abre EN/JP na língua certa")

print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
