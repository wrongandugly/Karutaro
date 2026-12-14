#!/usr/bin/env python3
"""Suíte GARRA SEM ILUSÃO: geração em dia, línguas nativas sem resíduo,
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
    r = subprocess.run([sys.executable, "casa/garra_linguas.py", "--check"],
                       cwd=RAIZ, capture_output=True, text=True)
    confere(r.returncode == 0, f"--check falhou: {r.stdout}{r.stderr}")

    paginas = {}
    for lang, caminho in [("pt", "casa/garra/index.html"),
                          ("en", "casa/en/garra/index.html"),
                          ("ja", "casa/ja/garra/index.html")]:
        full = os.path.join(RAIZ, caminho)
        confere(os.path.exists(full), f"falta {caminho}")
        paginas[lang] = open(full, encoding="utf-8").read() if os.path.exists(full) else ""

    confere("SEM ILUSÃO" in paginas["pt"], "PT sem título")
    confere("NO ILLUSION" in paginas["en"], "EN sem título")
    confere("クレーンゲームの" in paginas["ja"], "JA sem título")
    for residuo in ("SEM ILUSÃO", "em 5 jogadas", "Compartilhar resultado"):
        confere(residuo not in paginas["en"], f"EN com resíduo PT: {residuo}")
        confere(residuo not in paginas["ja"], f"JA com resíduo PT: {residuo}")
    # linguagem de leigo na cara: 3 perguntas, frase, dicas, conta escondida
    confere("Que máquina é?" in paginas["pt"], "PT sem pergunta 1")
    confere("costuma sair depois de uns" in paginas["pt"], "PT sem frase-resultado")
    confere("Engancha a etiqueta" in paginas["pt"], "PT sem dica etiqueta")
    confere("Ver a conta" in paginas["pt"], "PT sem conta escondida")
    confere("Which machine is it?" in paginas["en"], "EN sem pergunta 1")
    confere("usually drops after about" in paginas["en"], "EN sem frase-resultado")
    confere("どんな台ですか" in paginas["ja"], "JA sem pergunta 1")
    confere("入れた頃に取れます" in paginas["ja"], "JA sem frase-resultado")
    for lang, html in paginas.items():
        confere("payout" not in html.lower(), f"{lang} com jargão payout na cara")
        confere('data-tipo="2"' in html and 'data-tipo="3"' in html,
                f"{lang} sem opções de máquina")
        confere('data-premio="capsula"' in html, f"{lang} sem opções de prêmio")
        confere("<details" in html, f"{lang} conta não está escondida")
        confere("≤5" in html and "≤20" in html, f"{lang} legenda da simulação errada")
        confere("claw-machine.webp" in html, f"{lang} sem capa")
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
if(FAIXAS.mini[0]!==1500||FAIXAS.mini[1]!==3000){console.error("FALHA faixa mini");process.exit(1);}
if(FAIXAS.grande[0]!==3500||FAIXAS.grande[1]!==6000){console.error("FALHA faixa grande");process.exit(1);}
if(FAIXAS.capsula[0]!==8000||FAIXAS.capsula[1]!==20000){console.error("FALHA faixa capsula");process.exit(1);}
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
        print("GARRA FALHOU:")
        for f in FALHAS:
            print(" -", f)
        sys.exit(1)
    print("garra ok: 3 línguas, matemática conferida")


if __name__ == "__main__":
    main()
