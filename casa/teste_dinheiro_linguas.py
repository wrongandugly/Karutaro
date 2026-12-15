#!/usr/bin/env python3
"""Suíte salas de dinheiro JP/EN: fontes PT em dia (vigia por sala), moldura
nativa sem resíduo visível, preço/faixa idênticos nas três línguas, seletor
PT/EN/日本語 dentro das salas, selo PR, salário só no aparelho, links locais
existentes. Casas EN/JP NÃO são conferidas aqui (integração é frente separada)."""
import os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)

r = subprocess.run([sys.executable, os.path.join(RAIZ, "casa/dinheiro_linguas.py"), "--check"],
                   capture_output=True, text=True)
confere(r.returncode == 0, "vigia: JP/EN em dia com as fontes PT (vale, cesta, gaste)")

def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()

SALAS = {
 "vale":  ("casa/vale-laudo2.html", "casa/{lang}/vale-laudo2.html"),
 "cesta": ("cesta/index.html", "cesta/{lang}/index.html"),
 "gaste": ("casa/gaste-salario/index.html", "casa/{lang}/gaste-salario/index.html"),
}
marcadores = {
 ("vale", "en"): ["WHAT'S IT WORTH?", "What's your car worth?", "Models with data today", "NOT STATED"],
 ("vale", "ja"): ["いくらの価値？", "あなたの車、いくらの価値？", "今日データのある車種", "記載なし"],
 ("cesta", "en"): ["HOW MUCH", "BASKET INDEX", "OUR COLLECTION", "OFFICIAL STAMP",
                   "PEOPLE WHO PAID SAY", "MY BASKET", "leitura_en"],
 ("cesta", "ja"): ["今", "いくら？", "かご指数", "私たちの収集", "公式スタンプ",
                   "払った人の声", "私のかご", "leitura_ja"],
 ("gaste", "en"): ["SPEND YOUR SALARY", "NOT STATED", "PR badge", "only on this device",
                   "Throw in the cart", "Make-believe receipt"],
 ("gaste", "ja"): ["給料を使え", "記載なし", "PRバッジ", "端末の中だけ",
                   "カートに入れる", "ごっこのレシート"],
}
residuos = ["NÃO DIZ", "QUANTO TÁ", "GASTE SEU SALÁRIO", "Carrinho vazio",
            "da sua vida", "semana coletada", "quem pagou diz", "foto de referência",
            "preço pedido", "Compra de mentirinha", "Seu carrinho", "Minha cesta",
            "Quanto vale o seu carro", "Modelos com base hoje", "com base — estima hoje"]

for sala, (fonte, tpl) in SALAS.items():
    pt = ler(fonte)
    confere('class="langsel"' in pt and ">EN</a>" in pt and ">日本語</a>" in pt,
            f"{sala} PT seletor EN/日本語")
    for lang in ("en", "ja"):
        html = ler(tpl.format(lang=lang))
        confere(f'lang="{lang}"' in html, f"{sala}/{lang} lang certo")
        for m in marcadores[(sala, lang)]:
            confere(m in html, f"{sala}/{lang} marcador {m!r}")
        for res in residuos:
            confere(res not in html, f"{sala}/{lang} sem resíduo {res!r}")
        carimbo = "2026-12-15-dinheiro-vale" if sala == "vale" else f"2026-12-12-dinheiro-{sala}"
        confere(carimbo in html, f"{sala}/{lang} carimbo de versão")
        confere('class="langsel"' in html and ">PT</a>" in html,
                f"{sala}/{lang} seletor volta ao PT")
        confere("prefers-reduced-motion" in html or sala in ("vale", "cesta"),
                f"{sala}/{lang} reduced-motion presente onde a fonte tem")

# preço idêntico: itens do GASTE nas três línguas
def precos_gaste(html):
    return re.findall(r'preco:(\d+|null)', html)
pt_g = precos_gaste(ler(SALAS["gaste"][0]))
for lang in ("en", "ja"):
    confere(precos_gaste(ler(SALAS["gaste"][1].format(lang=lang))) == pt_g,
            f"gaste/{lang} preços dos itens idênticos ao PT ({len(pt_g)} itens)")
    html = ler(SALAS["gaste"][1].format(lang=lang))
    confere('class="pr">PR</span>' in html, f"gaste/{lang} selo PR visível")
    confere("localStorage" in html and "agx-salario" in html,
            f"gaste/{lang} salário só no aparelho (localStorage)")

# faixa idêntica: valores ¥ do laudo (agrupamento nativo, mesmo número)
def valores_vale(html):
    out = []
    for v in re.findall(r'¥([\d.,]+)(?![\d.,])(?! mil|k)', html):
        out.append(int(v.replace(".", "").replace(",", "")))
    for v in re.findall(r'¥(\d+)(?: mil|k)', html):  # PT ¥268 mil · EN ¥268k
        out.append(int(v) * 1000)
    for v in re.findall(r'([\d.]+)万円', html):  # JP nativo: mesmo valor
        out.append(int(float(v) * 10000))
    return sorted(out)
pt_v = valores_vale(ler(SALAS["vale"][0]))
for lang in ("en", "ja"):
    confere(valores_vale(ler(SALAS["vale"][1].format(lang=lang))) == pt_v,
            f"vale/{lang} valores ¥ idênticos ao PT")

# cesta: dados da raiz no caminho certo + leitura nativa travada
for lang in ("en", "ja"):
    html = ler(SALAS["cesta"][1].format(lang=lang))
    for f in ("indice-vida.json", "indice-estat.json", "precos-varejo.json"):
        confere(f"fetch('../../{f}')" in html, f"cesta/{lang} busca {f} na raiz")
    confere("e.leitura);" not in html and "ultE.leitura);" not in html,
            f"cesta/{lang} leitura PT não vaza (só leitura_{lang})")

# links locais das salas EN/JP apontam pra arquivo existente no repo
for sala, (fonte, tpl) in SALAS.items():
    for lang in ("en", "ja"):
        rel = tpl.format(lang=lang)
        html = ler(rel)
        base = os.path.dirname(os.path.join(RAIZ, rel))
        quebrados = []
        for href in re.findall(r'href="([^"#]+)"', html):
            if href.startswith(("http", "mailto:", "data:", "${", "'")): continue
            alvo = os.path.normpath(os.path.join(base, href.split("#")[0].split("?")[0]))
            if href.endswith("/"):
                alvo = os.path.join(alvo, "index.html")
            if not os.path.exists(alvo):
                quebrados.append(href)
        confere(not quebrados, f"{sala}/{lang} links locais existem {quebrados[:4]}")

print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
