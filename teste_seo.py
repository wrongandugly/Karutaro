#!/usr/bin/env python3
"""Vigia de SEO: página pública nova sem SEO (ou fora do registro de
seo.py) falha aqui. Roda sozinho ou pelo vigia da frota."""
import os
import re
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)
import seo

FALHAS = []


def confere(cond, msg):
    if not cond:
        FALHAS.append(msg)


def paginas_publicas():
    achadas = {"index.html"}
    for base in ("casa", "diretorio", "empresa", "cesta", "bem-vindo",
                 "jvgt", "documentos"):
        for dp, _dns, fs in os.walk(os.path.join(RAIZ, base)):
            for f in fs:
                if f.endswith(".html"):
                    achadas.add(os.path.relpath(os.path.join(dp, f), RAIZ))
    return achadas


def main():
    publicas = paginas_publicas()
    registradas = set(seo.PAGINAS) | set(seo.REDIRECIONA) | set(seo.SEM_INDICE)
    for p in sorted(publicas - registradas):
        FALHAS.append(f"{p}: página pública fora do registro seo.py")
    for p in sorted(registradas - publicas):
        FALHAS.append(f"{p}: no registro seo.py mas não existe")

    for path in sorted(seo.PAGINAS):
        full = os.path.join(RAIZ, path)
        if not os.path.exists(full):
            continue
        html = open(full, encoding="utf-8").read()
        head = html.split("</head>")[0]
        confere('rel="canonical"' in head, f"{path}: sem canonical")
        confere(f'href="{seo.url_de(path)}"' in head,
                f"{path}: canonical não é o próprio endereço")
        m = re.search(r'<meta name="description" content="([^"]+)"', head)
        confere(bool(m) and 40 <= len(m.group(1)) <= 320,
                f"{path}: descrição ausente ou fora do tamanho")
        for tag in ("og:title", "og:description", "og:url", "og:image",
                    "twitter:card", "twitter:image"):
            confere(tag in head, f"{path}: sem {tag}")
        chave, lang, _img, _d = seo.PAGINAS[path]
        langs = seo.GRUPO_DE[chave]
        if len(langs) > 1:
            for lg, outro in langs.items():
                confere(f'hreflang="{seo.HREFLANG[lg]}"' in head
                        and seo.url_de(outro) in head,
                        f"{path}: hreflang {lg} faltando")
            confere('hreflang="x-default"' in head, f"{path}: sem x-default")
        confere("data-geo-resumo" in html, f"{path}: sem resumo citável GEO")
        confere(not re.search(r"sem anúncios|no ads|広告なし|広告は一切",
                              head, re.I),
                f"{path}: afirma ausência de anúncios (regra da casa)")

    for path, destino in seo.REDIRECIONA.items():
        html = open(os.path.join(RAIZ, path), encoding="utf-8").read()
        confere(seo.BASE + destino in html and "noindex" in html,
                f"{path}: redirecionamento quebrado")

    sm = open(os.path.join(RAIZ, "sitemap.xml"), encoding="utf-8").read()
    confere(sm == seo.sitemap(), "sitemap.xml diverge do registro seo.py")
    for path in seo.PAGINAS:
        confere(f"<loc>{seo.url_de(path)}</loc>" in sm,
                f"sitemap sem {path}")
    for path, destino in seo.REDIRECIONA.items():
        stub = open(os.path.join(RAIZ, path), encoding="utf-8").read()
        lang = "en" if "/en/" in path else "ja" if "/ja/" in path else "pt-BR"
        confere(f'lang="{lang}"' in stub, f"{path}: stub na língua errada")
        confere('name="viewport"' in stub, f"{path}: stub sem viewport")
    robots = open(os.path.join(RAIZ, "robots.txt"), encoding="utf-8").read()
    confere("sitemap.xml" in robots, "robots.txt não aponta o sitemap")
    confere(robots == seo.robots(), "robots.txt diverge do registro seo.py")
    for bot in seo.TREINO_FECHADO:
        confere(f"User-agent: {bot}\nDisallow: /" in robots,
                f"robots.txt: treino {bot} não está fechado")
    for bot in seo.CITACAO_ABERTA:
        confere(f"User-agent: {bot}\nAllow: /" in robots,
                f"robots.txt: citação {bot} não está aberta")
    llms_path = os.path.join(RAIZ, "llms.txt")
    confere(os.path.exists(llms_path), "llms.txt não existe")
    if os.path.exists(llms_path):
        llms_txt = open(llms_path, encoding="utf-8").read()
        confere(llms_txt == seo.llms(), "llms.txt diverge do registro seo.py")
        confere(seo.BASE in llms_txt, "llms.txt sem endereços da casa")

    if FALHAS:
        print("FALHA vigia SEO:")
        for f in FALHAS:
            print(" -", f)
        sys.exit(1)
    print(f"ok vigia SEO: {len(seo.PAGINAS)} páginas, "
          f"{len(seo.REDIRECIONA)} redirecionamentos, sitemap em dia")


if __name__ == "__main__":
    main()
