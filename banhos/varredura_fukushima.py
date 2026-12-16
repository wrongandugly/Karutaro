#!/usr/bin/env python3
"""Varredura de Fukushima — DESCOBERTA apenas (Fabricio, 2026-12-16).

Lê as tabelas oficiais da 福島県旅館ホテル生活衛生同業組合 /
福島県温泉協会 (onsenfukushima.jp — fonte registrada APROVADA no
portão de termos; robots libera com Crawl-Delay 5, respeitado
aqui) e grava candidatos com site oficial da casa em
banhos/fila-fukushima-oficial.json. NENHUM fato entra desta
fonte: o mesclador injeta na fila e o leitor confirma tudo na
página oficial de cada casa. Casa sem site oficial, fechada
（休業/休館） ou só足湯 fica fora e nomeada no log — dúvida é
NÃO DIZ, nunca chute. Fonte fora do ar: fila anterior
preservada, sem apagar nada.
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
DESTINO = RAIZ / "banhos" / "fila-fukushima-oficial.json"
UA = {"User-Agent": "karutaro-banhos/1.0 (varredura Fukushima; "
                    "descoberta de banhos)"}
PAGINAS = [f"https://www.onsenfukushima.jp/onsen-area{i}/"
           for i in (1, 2, 3)]
FONTE = {"nome": "福島県温泉マップ（福島県旅館ホテル生活衛生"
                 "同業組合・福島県温泉協会）"}
SOCIAIS = ("instagram.com", "facebook.com", "x.com",
           "twitter.com", "youtube.com", "line.me")


def buscar(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def municipio(endereco):
    m = re.match(r"(.+?郡.+?[町村])", endereco)
    if m:
        return m.group(1)
    m = re.match(r"(.+?[市町村])", endereco)
    return m.group(1) if m else ""


def extrair(pagina):
    """Linhas da tabela oficial: (onsen, casa, endereço, url)."""
    achados = []
    for linha in re.findall(r"<tr[^>]*>(.*?)</tr>", pagina, re.S):
        celulas = [html.unescape(re.sub(r"<[^>]+>", " ", c))
                   for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",
                                       linha, re.S)]
        celulas = [re.sub(r"\s+", " ", c).strip() for c in celulas]
        if len(celulas) < 3 or celulas[0] == "温泉地名":
            continue
        oficiais = [h for h in re.findall(
            r'href="(https?://[^"]+)"', linha)
            if "onsenfukushima.jp" not in h
            and not any(s in h for s in SOCIAIS)]
        achados.append((celulas[0], celulas[1], celulas[2],
                        oficiais[0] if oficiais else ""))
    return achados


def main():
    brutos = []
    try:
        for url in PAGINAS:
            for onsen, nome, endereco, oficial in extrair(
                    buscar(url)):
                brutos.append((onsen, nome, endereco, oficial, url))
            time.sleep(5)  # Crawl-Delay do robots.txt da fonte
    except Exception as e:
        print(f"[varredura-fukushima] lista oficial fora do ar "
              f"({e}); fila anterior preservada")
        return 0
    lugares, fora, vistos = [], [], set()
    for onsen, nome, endereco, oficial, url in brutos:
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
            "id": f"fukushima-{ident}", "nome": nome,
            "municipio": municipio(endereco),
            "prefeitura": "福島県", "url_oficial": oficial,
            "fonte_lista": {**FONTE, "url": url}})
    if not lugares:
        print("[varredura-fukushima] nenhum candidato; "
              "fila anterior preservada")
        return 0
    doc = {"expandido_em": date.today().isoformat(),
           "fatia": "banhos", "origem": "varredura-fukushima-oficial",
           "lugares": lugares}
    DESTINO.write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                       encoding="utf-8")
    print(f"[varredura-fukushima] {len(lugares)} candidato(s) com "
          f"site oficial de {len(brutos)} linhas; "
          f"{len(fora)} fora nomeados:")
    for nome, motivo in fora:
        print(f"  fora: {nome} ({motivo})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
