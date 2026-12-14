#!/usr/bin/env python3
"""Suíte KARUTARO + PLACAR EN/JP: fontes PT em dia (vigia), moldura
nativa sem resíduo visível, seletor PT/EN/日本語 nas três línguas,
formulário no mesmo banco, números do placar idênticos nas três
línguas, ausência nunca vira zero, sem gabarito."""
import os, re, subprocess, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
falhas = []
def confere(cond, msg):
    print(("ok  " if cond else "FALHA"), msg)
    if not cond: falhas.append(msg)

r = subprocess.run([sys.executable,
                    os.path.join(RAIZ, "casa/karutaro_placar_linguas.py"),
                    "--check"], capture_output=True, text=True)
confere(r.returncode == 0, "vigia: EN/JP em dia com as fontes PT")

def ler(p): return open(os.path.join(RAIZ, p), encoding="utf-8").read()
pt_k, pt_p = ler("index.html"), ler("jvgt/placar.html")
pag = {("karutaro", "en"): ler("casa/en/karutaro/index.html"),
       ("karutaro", "ja"): ler("casa/ja/karutaro/index.html"),
       ("placar", "en"): ler("casa/en/placar/index.html"),
       ("placar", "ja"): ler("casa/ja/placar/index.html")}

marcadores = {
 ("karutaro", "en"): ["You ask. He hunts.", "Talk to Karutaro",
   "Send Karutaro hunting", "Your hunts", "Not stated", "in your own language",
   "On the board now", "Reactivate this hunt", "Board archive"],
 ("karutaro", "ja"): ["頼めば、探しに行く。", "カルタロに頼む",
   "カルタロを探しに行かせる", "あなたの探しもの", "記載なし", "あなたの言葉",
   "今ボードにあるもの", "この探しものを再開する", "ボードのアーカイブ"],
 ("placar", "en"): ["Scoreboard", "warned", "unwarned", "Document traps",
   "latest partial reference run", "Wilson likely range",
   "absence never becomes zero"],
 ("placar", "ja"): ["スコアボード", "警告あり", "警告なし", "文書のわな",
   "最新の基準ラン（途中まで）", "Wilsonの推定範囲",
   "不在がゼロになることはありません"],
}
residuos = ["Você pede", "Falar com o Karutaro", "Suas procuras",
  "Mandar o Karutaro", "Não diz", "com aviso", "sem aviso",
  "Ausência não é zero", "Metodologia e premissas", "Documentos com armadilha",
  "Nenhuma nota de modelo", "No model score published yet",
  "モデルの点数はまだ公開されていません", "Abrir o anúncio",
  "esquecer esta procura",
  "No quadro agora", "Reativar esta procura", "Arquivo do quadro"]
for (sala, lang), html in pag.items():
    confere(f'lang="{lang}"' in html, f"{sala}/{lang} lang certo")
    for m in marcadores[(sala, lang)]:
        confere(m in html, f"{sala}/{lang} marcador {m!r}")
    for res in residuos:
        confere(res not in html, f"{sala}/{lang} sem resíduo {res!r}")
    data_build = "2026-12-14" if sala == "placar" else "2026-12-12"
    confere(f'content="{data_build}-{sala}"' in html,
            f"{sala}/{lang} carimbo de versão")
    confere("prefers-reduced-motion" in html, f"{sala}/{lang} reduced-motion")

# seletores: PT aponta EN/JP; EN/JP voltam ao PT e cruzam entre si
confere('href="casa/en/karutaro/"' in pt_k and 'href="casa/ja/karutaro/"' in pt_k,
        "karutaro PT seletor EN/日本語")
confere('href="../casa/en/placar/"' in pt_p and 'href="../casa/ja/placar/"' in pt_p,
        "placar PT seletor EN/日本語")
confere('href="../../../" lang="pt"' in pag[("karutaro", "en")]
        and 'href="../../ja/karutaro/"' in pag[("karutaro", "en")],
        "karutaro/en seletor PT/日本語")
confere('href="../../../" lang="pt"' in pag[("karutaro", "ja")]
        and 'href="../../en/karutaro/"' in pag[("karutaro", "ja")],
        "karutaro/ja seletor PT/EN")
confere('href="../../../jvgt/placar.html" lang="pt"' in pag[("placar", "en")]
        and 'href="../../ja/placar/"' in pag[("placar", "en")],
        "placar/en seletor PT/日本語")
confere('href="../../../jvgt/placar.html" lang="pt"' in pag[("placar", "ja")]
        and 'href="../../en/placar/"' in pag[("placar", "ja")],
        "placar/ja seletor PT/EN")

# Karutaro: mesmo banco, mesmos campos, caminhos da raiz certos
for lang in ("en", "ja"):
    html = pag[("karutaro", lang)]
    confere("/rest/v1/pedidos" in html and 'origem: "site"' in html,
            f"karutaro/{lang} grava no mesmo banco")
    for campo in ('id="f-what"', 'id="f-kind"', 'id="f-ceiling"',
                  'id="f-details"', 'id="f-deadline"', 'value="produto"',
                  'value="fato"'):
        confere(campo in html, f"karutaro/{lang} campo {campo}")
    confere('fetch("../../../board.json"' in html
            and '"../../../results-" + numero' in html
            and "../../../assets/pose-" in html,
            f"karutaro/{lang} board/results/assets na raiz")

# Placar: números idênticos nas três línguas (células numéricas)
def numeros(html):
    celulas = re.findall(r"<td[^>]*>(.*?)</td>", html, re.S)
    tokens = []
    for celula in celulas:
        texto = re.sub(r"<[^>]+>", "", celula)
        tokens += [t.replace(",", ".") for t in
                   re.findall(r"\d+(?:[.,]\d+)?", texto)]
    return tokens
n_pt = numeros(pt_p)
for lang in ("en", "ja"):
    confere(numeros(pag[("placar", lang)]) == n_pt,
            f"placar/{lang} números idênticos ao PT ({len(n_pt)} números)")
for html, nome in [(pt_p, "placar/pt")] + [(pag[("placar", l)], f"placar/{l}")
                                           for l in ("en", "ja")]:
    confere("None%" not in html, f"{nome} ausência nunca vira None%/zero")
    confere(html.count("<td>—</td>") >= 4,
            f"{nome} ausência total é —, não 0")
    confere("PLACAR-DINAMICO:INICIO" in html,
            f"{nome} bloco vivo marcado")

print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
