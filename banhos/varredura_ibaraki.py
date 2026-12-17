#!/usr/bin/env python3
"""Varredura de Ibaraki — DESCOBERTA apenas (Fabricio, 2026-12-17).

Lê as listas oficiais da 観光いばらき (ibarakiguide.jp, turismo
oficial da província; fonte APROVADA no portão de termos em
2026-12-17: robots só barra /?s=, política sem proibição de
coleta automatizada, copyright veda copiar texto/foto) e grava
candidatos com site oficial da casa em
banhos/fila-ibaraki-oficial.json. NENHUM fato entra desta fonte:
mesclador injeta na fila, leitor confirma na página da casa.
Sem site oficial ou só足湯: fora e nomeado. Fonte fora do ar:
fila anterior preservada.
"""
import hashlib
import html
import json
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "banhos" / "fila-ibaraki-oficial.json"
UA = {"User-Agent": "karutaro-banhos/1.0 (varredura Ibaraki; "
                    "descoberta de banhos)"}
PAGINAS = ["https://www.ibarakiguide.jp/special/onsen/page001827.html",
           "https://www.ibarakiguide.jp/special/onsen/page001828.html"]
FONTE = {"nome": "観光いばらき公式ホームページ（いばらき観光"
                 "キャンペーン推進協議会）"}
SOCIAIS = ("instagram.com", "facebook.com", "x.com",
           "twitter.com", "youtube.com", "line.me")


def buscar(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def extrair(pagina):
    """Blocos <strong>nome</strong> (município) ... 公式サイト."""
    achados = []
    partes = re.split(r"<strong>", pagina)[1:]
    for parte in partes:
        m = re.match(r"([^<]+)</strong>\s*(?:</span>)?\s*<br>\s*"
                     r"\(([^)]+)\)", parte)
        if not m:
            continue
        nome = html.unescape(m.group(1)).strip()
        municipio = html.unescape(m.group(2)).strip()
        resto = parte[m.end():]
        oficial = ""
        link = re.search(r'href="(https?://[^"]+)"[^>]*>\s*公式サイト',
                         resto)
        if link and "ibarakiguide.jp" not in link.group(1) \
                and not any(s in link.group(1) for s in SOCIAIS):
            oficial = html.unescape(link.group(1))
        achados.append((nome, municipio, oficial))
    return achados


def main():
    brutos = []
    try:
        for url in PAGINAS:
            for nome, municipio, oficial in extrair(buscar(url)):
                brutos.append((nome, municipio, oficial, url))
            time.sleep(2)
    except Exception as e:
        print(f"[varredura-ibaraki] lista oficial fora do ar "
              f"({e}); fila anterior preservada")
        return 0
    lugares, fora, vistos = [], [], set()
    for nome, municipio, oficial, url in brutos:
        if "休業" in nome or "休館" in nome or nome.endswith("足湯"):
            fora.append((nome, "fechada ou só足湯"))
            continue
        if not oficial:
            fora.append((nome, "sem site oficial nomeado"))
            continue
        chave = (nome, oficial)
        if chave in vistos:
            continue
        vistos.add(chave)
        ident = hashlib.sha1(
            (nome + "|" + oficial).encode()).hexdigest()[:10]
        lugares.append({
            "id": f"ibaraki-{ident}", "nome": nome,
            "municipio": municipio, "prefeitura": "茨城県",
            "url_oficial": oficial,
            "fonte_lista": {**FONTE, "url": url}})
    if not lugares:
        print("[varredura-ibaraki] nenhum candidato; "
              "fila anterior preservada")
        return 0
    doc = {"expandido_em": date.today().isoformat(),
           "fatia": "banhos", "origem": "varredura-ibaraki-oficial",
           "lugares": lugares}
    DESTINO.write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                       encoding="utf-8")
    print(f"[varredura-ibaraki] {len(lugares)} candidato(s) com "
          f"site oficial de {len(brutos)} itens; "
          f"{len(fora)} fora nomeados:")
    for nome, motivo in fora:
        print(f"  fora: {nome} ({motivo})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
