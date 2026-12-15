#!/usr/bin/env python3
"""Suíte CAN MY DOG COME? JP/EN: fonte PT em dia, moldura nativa, sem resíduo,
vereditos/citações idênticos nas três línguas, portas das casas certas."""
import json, os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)

r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/pet_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: JP/EN em dia com a fonte PT")

def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()
pt = ler("casa/pet/index.html")
paginas = {"ja": ler("casa/ja/pet/index.html"), "en": ler("casa/en/pet/index.html")}

marcadores = {
 "ja": ["一緒に行ける？", "できる", "できない", "記載なし", "お財布", "犬の一年",
        "うちの子の手帳", "ロボットに聞く", "狂犬病", "柴"],
 "en": ["CAN MY DOG COME?", "NOT STATED", "CAN’T", "THE WALLET", "THE DOG’S YEAR",
        "THE PET CARD", "ASK THE ROBOT", "Shiba Inu", "Mixed breed"],
}
# resíduo visível PT (identificadores/comentários/caderno do robô ficam fora)
residuos = ["VAI COMIGO", "O BOLSO", "A CARTEIRINHA", "PERGUNTE AO ROBÔ",
            "Quanto custa o SEU", "Pode ir comigo?", "posição aproximada",
            "Fonte oficial", "lido em", "vira-lata", "Antirrábica", "Cachorro pode entrar"]
for lang, html in paginas.items():
    confere(f'lang="{lang}"' in html, f"pet/{lang} lang certo")
    for m in marcadores[lang]:
        confere(m in html, f"pet/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"pet/{lang} sem resíduo {res!r}")
    confere("agx-build" in html and "2026-12-12-pet" in html, f"pet/{lang} carimbo de versão")
    confere('href="../../pet/">PT</a>' in html, f"pet/{lang} seletor volta ao PT")
    confere("../../capas/can-my-dog-come.webp" in html, f"pet/{lang} capa no caminho certo")
    confere(f"../../../pwa/pet-{lang}.webmanifest?v=v2" in html, f"pet/{lang} manifest da sala no caminho certo")

confere('href="../en/pet/">EN</a>' in pt and 'href="../ja/pet/">日本語</a>' in pt,
        "pet PT seletor EN/日本語")

# dado idêntico: citações oficiais e vereditos internos nas três línguas
def dados(html):
    return json.loads(re.search(r'const DATA = (\{.*?\});\n', html).group(1))
dpt = dados(pt)
for lang, html in paginas.items():
    d = dados(html)
    confere([p["quote"] for p in d["pode"]] == [p["quote"] for p in dpt["pode"]],
            f"pet/{lang} citações oficiais idênticas")
    confere([p["veredito"] for p in d["pode"]] == [p["veredito"] for p in dpt["pode"]],
            f"pet/{lang} vereditos idênticos")
    confere(len(d["nao_diz"]) == len(dpt["nao_diz"]), f"pet/{lang} NÃO DIZ em igual número")
    racas = json.loads(re.search(r'const RACAS = (\{.*?\});\n', html).group(1))
    rpt = json.loads(re.search(r'const RACAS = (\{.*?\});\n', pt).group(1))
    confere([(x["peso"], x["vida"]) for v in racas.values() for x in v] ==
            [(x["peso"], x["vida"]) for v in rpt.values() for x in v],
            f"pet/{lang} calculadora: peso/vida idênticos")

for lang in ("en", "ja"):
    casa = ler(f"casa/{lang}/index.html")
    confere('href="pet/"' in casa, f"casa {lang} porta pet abre na língua certa")
    confere("Room in Portuguese for now" not in casa.split('href="pet/"')[1][:400]
            and "部屋は現在ポルトガル語です" not in casa.split('href="pet/"')[1][:400],
            f"casa {lang} porta pet sem aviso de português")

print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
