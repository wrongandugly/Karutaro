#!/usr/bin/env python3
"""Menu Againdex v3 (13/12/2026) — desenho aprovado pelo Fabricio:
navegação apenas pelas salas. Topo limpo: AGAINDEX (porta pra casa,
com "← casa" pequeno) + língua + Empresas destacado e separado.
Sem fileira de links abrindo sala direto; o mapa quieto mora no rodapé
(agxfoot, já existente). Aplicador idempotente: quem regenera página
não reverte, porque seo.py chama aplicar_html daqui e o vigia
teste_menu.py falha se o topo velho voltar.

Uso: python3 menu.py aplicar | conferir
"""
import glob
import os
import re
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
ESTILO = """<style id="agx-menu-v3">
/* menu v3: topo limpo, navegacao pelas salas, Empresas destacado */
.agxnav-v3{background:transparent!important;border:0!important;box-shadow:none!important;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:14px 0 10px}
.agxnav-v3 .agxlogo{font-weight:900;letter-spacing:.04em;text-decoration:none;color:inherit;font-size:19px;display:inline-flex;align-items:baseline;gap:8px;min-height:44px}
.agxnav-v3 .agxlogo small{font-size:12px;font-weight:700;opacity:.55;letter-spacing:0}
.agxnav-dir{display:inline-flex;align-items:center;gap:10px;flex-wrap:wrap}
.agxemp-destaque{display:inline-flex;align-items:center;min-height:44px;padding:8px 16px;border-radius:999px;background:#111;color:#fff!important;font-weight:800;text-decoration:none;font-size:14px;border:2px solid #9a9a9a}
.agxemp-destaque:hover{background:#fff;color:#111!important}
.agxnav-v3 .agxlang{display:inline-flex;gap:2px}
.agxnav-v3 .agxlang a{display:inline-flex;align-items:center;min-height:44px;padding:6px 10px;border-radius:999px;text-decoration:none;color:inherit;font-weight:700;font-size:13px;opacity:.65}
.agxnav-v3 .agxlang a[aria-current="true"]{opacity:1;background:rgba(127,127,127,.16)}
@media (prefers-reduced-motion:reduce){.agxemp-destaque{transition:none}}
</style>"""
ROTULO = {
    "pt": ("← casa", "Empresas ↗", "Navegação Againdex"),
    "en": ("← house", "Business ↗", "Againdex navigation"),
    "ja": ("← ホーム", "企業向け ↗", "Againdexナビゲーション"),
}


def _lingua(html, path):
    m = re.search(r'<html[^>]*lang="([^"]+)"', html)
    lang = (m.group(1) if m else "pt").lower()
    if lang.startswith("en"):
        return "en"
    if lang.startswith("ja"):
        return "ja"
    return "pt"


def _href(padrao, texto):
    m = re.search(padrao, texto)
    return m.group(1) if m else None


def aplicar_html(html, path=""):
    """Troca o topo velho (fileira de links) pelo v3. Idempotente."""
    if "agxnav" not in html and 'class="top"' not in html:
        return html
    lang = _lingua(html, path)
    casa, empresas, aria = ROTULO[lang]
    novo = html

    m = re.search(r'<nav class="agxnav[^"]*"[^>]*>.*?</nav>', novo, re.S)
    if m:
        nav = m.group(0)
        logo = _href(r'class="agxlogo" href="([^"]+)"', nav) or "./"
        emp = _href(r'class="agxemp[^"]*" href="([^"]+)"', nav)
        langsel = re.search(r'<span class="agxlang"[^>]*>.*?</span>', nav, re.S)
        if not langsel:
            langsel = re.search(r'<span class="langsel"[^>]*>.*?</span>', nav, re.S)
        langsel = langsel.group(0) if langsel else ""
        emp_html = (f'<a class="agxemp-destaque" href="{emp}">{empresas}</a>'
                    if emp else "")
        v3 = (f'<nav class="agxnav agxnav-v3" aria-label="{aria}">'
              f'<a class="agxlogo" href="{logo}">AGAINDEX <small>{casa}</small></a>'
              f'<span class="agxnav-dir">{emp_html}{langsel}</span></nav>')
        novo = novo[:m.start()] + v3 + novo[m.end():]

    # salas com header.top próprio (cards/pet/gaste): tira a fileira de
    # links de dentro, mantém logo+língua e põe Empresas destacado.
    if 'class="top"' in novo and "agxnav-v3" not in novo:
        emp = _href(r'href="([^"]*empresa[^"]*)"', novo)
        def _limpa(mm):
            inner = mm.group(1)
            langsel = re.search(
                r'<span class="langsel"[^>]*>.*?</span>', inner, re.S)
            langsel = langsel.group(0) if langsel else ""
            emp_html = (f'<a class="agxemp-destaque" href="{emp}">{empresas}</a>'
                        if emp else "")
            return (f'<header class="top"><div class="topin agxnav-v3">'
                    f'<a class="agxlogo" href="../">AGAINDEX <small>{casa}</small></a>'
                    f'<span class="agxnav-dir">{emp_html}'
                    f'<span class="agxlang">{langsel}</span></span></div></header>')
        novo2 = re.sub(r'<header class="top"><div class="topin">(.*?)</div></header>',
                       _limpa, novo, count=1, flags=re.S)
        # href da casa: EN/JP moram um nível abaixo
        if "/en/" in path or "/ja/" in path:
            novo2 = novo2.replace('<a class="agxlogo" href="../">',
                                  '<a class="agxlogo" href="../">', 1)
        novo = novo2

    if "agxnav-v3" in novo:
        if 'id="agx-menu-v3"' in novo:
            novo = re.sub(r'<style id="agx-menu-v3">.*?</style>', ESTILO, novo, flags=re.S)
        else:
            novo = novo.replace("</head>", ESTILO + "\n</head>", 1)
    return novo


def paginas():
    out = []
    for padrao in ("casa/**/*.html", "diretorio/**/*.html", "cesta/**/*.html"):
        out += glob.glob(os.path.join(RAIZ, padrao), recursive=True)
    return sorted(p for p in out
                  if "agxnav" in open(p, encoding="utf-8", errors="ignore").read()
                  or 'class="top"' in open(p, encoding="utf-8", errors="ignore").read())


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    mudou = []
    for full in paginas():
        path = os.path.relpath(full, RAIZ)
        atual = open(full, encoding="utf-8").read()
        novo = aplicar_html(atual, path)
        if novo != atual:
            mudou.append(path)
            if cmd == "aplicar":
                open(full, "w", encoding="utf-8").write(novo)
    print(("aplicado: " if cmd == "aplicar" else "diverge: ")
          + f"{len(mudou)} arquivo(s)")
    for m in mudou:
        print(" ", m)
    if cmd == "conferir" and mudou:
        sys.exit(1)


if __name__ == "__main__":
    main()
