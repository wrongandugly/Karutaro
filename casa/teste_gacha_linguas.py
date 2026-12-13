#!/usr/bin/env python3
"""Suíte GACHA SEM ILUSÃO: geração em dia, línguas nativas sem resíduo,
matemática do JS conferida contra valores conhecidos (Node)."""
import os
import re
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FALHAS = []


def confere(cond, msg):
    if not cond:
        FALHAS.append(msg)


def main():
    r = subprocess.run([sys.executable, "casa/gacha_linguas.py", "--check"],
                       cwd=RAIZ, capture_output=True, text=True)
    confere(r.returncode == 0, f"--check falhou: {r.stdout}{r.stderr}")

    paginas = {}
    for lang, caminho in [("pt", "casa/gacha/index.html"),
                          ("en", "casa/en/gacha/index.html"),
                          ("ja", "casa/ja/gacha/index.html")]:
        full = os.path.join(RAIZ, caminho)
        confere(os.path.exists(full), f"falta {caminho}")
        paginas[lang] = open(full, encoding="utf-8").read() if os.path.exists(full) else ""

    confere("SEM ILUSÃO" in paginas["pt"], "PT sem título")
    confere("NO ILLUSION" in paginas["en"], "EN sem título")
    confere("ガチャの" in paginas["ja"], "JA sem título")
    for residuo in ("SEM ILUSÃO", "em 10 tentativas", "Compartilhar resultado"):
        confere(residuo not in paginas["en"], f"EN com resíduo PT: {residuo}")
        confere(residuo not in paginas["ja"], f"JA com resíduo PT: {residuo}")
    for lang, html in paginas.items():
        confere("gacha-no-illusion.webp" in html, f"{lang} sem capa")
        confere("agxnav-v3" in html, f"{lang} sem menu v3")
        confere("agxlang" in html, f"{lang} sem troca de língua")
        confere("SEO AGAINDEX" in html and "GEO AGAINDEX" in html,
                f"{lang} sem bloco SEO/GEO")
        confere("%%" not in html, f"{lang} com marcador cru")
        # todo id que o JS procura existe na página
        script = re.findall(r"<script>(.*?)</script>", html, re.S)[-1]
        for id_ in set(re.findall(r'\$\("(\w+)"\)', script)):
            confere(f'id="{id_}"' in html, f"{lang}: JS procura #{id_} que não existe")

    # matemática: extrai as funções puras e confere valores conhecidos
    script = re.findall(r"<script>(.*?)</script>", paginas["pt"], re.S)[-1]
    puro = script.split("function fmtPct")[0]
    teste = puro + """
function perto(a,b,tol,msg){ if(Math.abs(a-b)>tol){ console.error("FALHA "+msg+" "+a+" != "+b); process.exit(1);} }
var c1={p:1,preco:300,pity:0,soft:0,softinc:0};
perto(chance(100,c1),0.6339677,1e-6,"chance100 1%");
perto(chance(10,c1),0.0956179,1e-6,"chance10 1%");
perto(esperado(c1),100,1e-9,"esperado 1%");
if(quantil(0.5,c1)!==69){console.error("FALHA mediana "+quantil(0.5,c1));process.exit(1);}
if(quantil(0.9,c1)!==230){console.error("FALHA p90 "+quantil(0.9,c1));process.exit(1);}
perto(sobrevivencia(200,c1),0.1339797,1e-6,"dobro vazio 1%");
var cp={p:0.6,preco:300,pity:90,soft:74,softinc:6};
perto(chance(90,cp),1,1e-12,"pity garante");
perto(sobrevivencia(90,cp),0,1e-12,"sobrevivencia pity");
var esp=esperado(cp);
if(!(esp>50&&esp<90)){console.error("FALHA esperado pity "+esp);process.exit(1);}
if(quantil(0.99,cp)>90){console.error("FALHA quantil pity");process.exit(1);}
var cc={p:8.33,preco:400,pity:0,soft:0,softinc:0};
perto(chance(12,cc),1-Math.pow(1-0.0833,12),1e-12,"capsula 1 em 12");
var c0={p:0,preco:300,pity:0,soft:0,softinc:0};
perto(chance(100,c0),0,1e-12,"p zero");
if(esperado(c0)!==Infinity){console.error("FALHA esperado infinito");process.exit(1);}
console.log("matematica ok");
"""
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False,
                                     encoding="utf-8") as f:
        f.write(teste)
        nome = f.name
    try:
        r = subprocess.run(["node", "--check", nome], capture_output=True, text=True)
        confere(r.returncode == 0, f"JS sintaxe: {r.stderr}")
        r = subprocess.run(["node", nome], capture_output=True, text=True)
        confere(r.returncode == 0 and "matematica ok" in r.stdout,
                f"matemática: {r.stdout}{r.stderr}")
    finally:
        os.unlink(nome)

    if FALHAS:
        print("GACHA FALHOU:")
        for f in FALHAS:
            print(" -", f)
        sys.exit(1)
    print("gacha ok: 3 línguas, matemática conferida")


if __name__ == "__main__":
    main()
