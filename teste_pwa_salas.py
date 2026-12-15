#!/usr/bin/env python3
"""Vigia PWA por sala: manifesto próprio, identidade única, abertura
na própria sala, ícone da sala e bloco canônico em toda página.

Falha se: sala do registro de SEO ficar sem manifesto, manifesto
apontar pra casa, id repetir, escopo não conter o start_url, ícone
faltar ou tiver tamanho errado, página voltar ao manifesto da casa,
ou a página de instalar perder a explicação das salas.
"""
import json
import os
import re
import struct
import sys
from urllib.parse import urljoin, urlparse

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)
import pwa_salas
import seo

FALHAS = []


def confere(cond, msg):
    if not cond:
        FALHAS.append(msg)


def tamanho_png(path):
    with open(path, "rb") as f:
        cab = f.read(24)
    if cab[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", cab[16:24])


def main():
    # registro PWA cobre as salas do registro de SEO (e só elas,
    # além de casa/instalar, que têm manifesto da casa)
    nao_salas = {"casa", "instalar", "empresa", "empresa-terms",
                 "empresa-privacy", "empresa-legal", "bem-vindo",
                 "documentos", "documentos-placar", "exemplo-relatorio"}
    grupos_seo = {c: langs for c, langs, _i, _d in seo.GRUPOS}
    salas_pwa = {s["chave"]: s for s in pwa_salas.SALAS}
    for chave, langs in grupos_seo.items():
        if chave in nao_salas:
            continue
        confere(chave in salas_pwa,
                f"sala {chave} do seo.py sem registro em pwa_salas.py")
        if chave in salas_pwa:
            confere(salas_pwa[chave]["paginas"] == langs,
                    f"sala {chave}: caminhos divergem do seo.py")
    for chave in salas_pwa:
        confere(chave in grupos_seo,
                f"sala {chave} em pwa_salas.py fora do seo.py")
    confere(pwa_salas.CASA["paginas"] == grupos_seo["casa"],
            "casa: caminhos divergem do seo.py")
    confere(pwa_salas.INSTALAR == grupos_seo["instalar"],
            "instalar: caminhos divergem do seo.py")

    # manifestos em disco, identidade e abertura
    ids = {}
    for path, esperado in sorted(pwa_salas.todos_manifestos().items()):
        full = os.path.join(RAIZ, path)
        confere(os.path.exists(full), f"{path}: manifesto faltando")
        if not os.path.exists(full):
            continue
        texto = open(full, encoding="utf-8").read()
        confere(texto == pwa_salas._texto_manifesto(esperado),
                f"{path}: diverge do registro pwa_salas.py")
        dados = json.loads(texto)
        url_manifesto = pwa_salas.BASE + path
        inicio = urljoin(url_manifesto, dados["start_url"])
        escopo = urljoin(url_manifesto, dados["scope"])
        ident = urljoin(url_manifesto, dados["id"])
        # manifest.webmanifest (raiz) e pwa/casa-pt são a mesma casa
        # em português: mesma identidade de propósito, pra quem já
        # instalou não ganhar um app duplicado.
        mesma_casa = {path, ids.get(ident)} == {
            "manifest.webmanifest", "pwa/casa-pt.webmanifest"}
        confere(ident not in ids or mesma_casa,
                f"{path}: id repetido com {ids.get(ident)}")
        ids[ident] = path
        confere(inicio.startswith(escopo),
                f"{path}: start_url fora do escopo")
        confere(dados["display"] == "standalone",
                f"{path}: display não é standalone")
        confere(bool(dados["name"]) and bool(dados["short_name"]),
                f"{path}: sem nome/nome curto")
        tamanhos = {i["sizes"] for i in dados["icons"]}
        confere("192x192" in tamanhos and "512x512" in tamanhos,
                f"{path}: ícones 192/512 faltando")
        for icone in dados["icons"]:
            alvo = urlparse(urljoin(url_manifesto, icone["src"])).path
            alvo = alvo.split("/Karutaro/", 1)[-1]
            full_icone = os.path.join(RAIZ, alvo)
            confere(os.path.exists(full_icone),
                    f"{path}: ícone {alvo} faltando")
            if os.path.exists(full_icone):
                esperado_px = tuple(int(x) for x in
                                    icone["sizes"].split("x"))
                confere(tamanho_png(full_icone) == esperado_px,
                        f"{path}: ícone {alvo} tamanho errado")

    # start_url de cada sala é a própria página, na própria língua
    for sala in [pwa_salas.CASA] + pwa_salas.SALAS:
        for lang, pagina in sala["paginas"].items():
            dados = pwa_salas.manifesto(sala, lang)
            inicio = urljoin(
                pwa_salas.BASE + pwa_salas.caminho_manifesto(
                    sala["chave"], lang),
                dados["start_url"])
            confere(inicio == pwa_salas.BASE
                    + pwa_salas.url_caminho(pagina),
                    f"{sala['chave']}/{lang}: abre fora da sala")

    # ícones de sala em disco, nos quatro tamanhos
    for sala in pwa_salas.SALAS:
        for sufixo, px in (("192", (192, 192)), ("512", (512, 512)),
                           ("maskable-512", (512, 512)),
                           ("apple", (180, 180))):
            rel = f"icons/salas/{sala['icone']}-{sufixo}-{pwa_salas.VERSAO_ICONE}.png"
            full = os.path.join(RAIZ, rel)
            confere(os.path.exists(full), f"{rel}: ícone faltando")
            if os.path.exists(full):
                confere(tamanho_png(full) == px,
                        f"{rel}: tamanho errado")

    # ícone profissional (16/12): fundo da capa sangrando, símbolo
    # grande no disco central dentro da zona segura — centro tem
    # símbolo claro legível e os cantos (que o Android corta) não
    # carregam o símbolo
    from PIL import Image
    for sala in pwa_salas.SALAS:
        rel = f"icons/salas/{sala['icone']}-512-{pwa_salas.VERSAO_ICONE}.png"
        im = Image.open(os.path.join(RAIZ, rel)).convert("RGB")
        centro = [im.getpixel((x, y)) for x in range(150, 370, 8)
                  for y in range(150, 370, 8)]
        claros = sum(1 for r, g, b in centro
                     if (r > 225 and g > 225 and b > 225)
                     or (r > 240 and g > 190 and b < 110))
        confere(claros >= 25, f"{rel}: símbolo central sem leitura")
        confere(len(set(centro)) >= 4, f"{rel}: centro sem símbolo/disco")

    # bloco canônico em toda página registrada, idempotente
    for path, (sala, lang, tipo) in sorted(pwa_salas.PAGINAS.items()):
        full = os.path.join(RAIZ, path)
        confere(os.path.exists(full), f"{path}: página faltando")
        if not os.path.exists(full):
            continue
        html = open(full, encoding="utf-8").read()
        head = html.split("</head>")[0]
        esperado = pwa_salas.caminho_manifesto(sala["chave"], lang)
        hrefs = re.findall(r'<link[^>]+rel="manifest"[^>]+href="([^"]+)"',
                           head)
        confere(len(hrefs) == 1,
                f"{path}: {len(hrefs)} manifestos no head")
        if hrefs:
            alvo = urlparse(urljoin(pwa_salas.BASE + path,
                                    hrefs[0])).path
            alvo = alvo.split("/Karutaro/", 1)[-1]
            confere(alvo == esperado,
                    f"{path}: manifesto {alvo}, esperado {esperado}")
        if tipo == "sala":
            confere("manifest.webmanifest\"" not in head.replace(
                esperado, ""),
                f"{path}: sala ainda aponta pro manifesto da casa")
        curto = sala["nomes"][lang][1]
        confere(f'apple-mobile-web-app-title" content="{curto}"' in head,
                f"{path}: título de tela inicial não é o da sala")
        registros = re.findall(r"serviceWorker\.register\('([^']+)'",
                               html)
        confere(len(registros) == 1,
                f"{path}: {len(registros)} registros de service worker")
        if registros:
            alvo = urlparse(urljoin(pwa_salas.BASE + path,
                                    registros[0])).path
            confere(alvo.endswith("/Karutaro/sw.js"),
                    f"{path}: service worker em caminho errado")
        confere(pwa_salas.aplicar_html(html, path) == html,
                f"{path}: bloco PWA diverge do aplicador")

    # página de instalar explica sala x casa nas três línguas
    marcadores = {
        "pt": ["Uma sala, um ícone", "agrupam salas"],
        "en": ["One room, one icon", "group rooms"],
        "ja": ["部屋ごとにアイコン", "まとめ"],
    }
    for lang, path in pwa_salas.INSTALAR.items():
        html = open(os.path.join(RAIZ, path), encoding="utf-8").read()
        for marca in marcadores[lang]:
            confere(marca in html,
                    f"{path}: explicação das salas sem '{marca}'")

    # service worker: versão das salas e fetch honesto
    sw = open(os.path.join(RAIZ, "sw.js"), encoding="utf-8").read()
    confere("icones-" + pwa_salas.VERSAO_ICONE in sw.split("VERSAO", 1)[1].split(";", 1)[0],
            "sw.js: versão não é a das salas")
    confere("addEventListener('fetch'" in sw,
            "sw.js: sem fetch handler (instalação quebra)")

    if FALHAS:
        print("FALHA vigia PWA salas:")
        for f in FALHAS:
            print(" -", f)
        sys.exit(1)
    print(f"ok vigia PWA salas: {len(pwa_salas.SALAS)} salas, "
          f"{len(pwa_salas.todos_manifestos())} manifestos, "
          f"{len(pwa_salas.PAGINAS)} páginas")


if __name__ == "__main__":
    main()
