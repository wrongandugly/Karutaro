#!/usr/bin/env python3
"""Varredura de Yamagata — DESCOBERTA apenas (Fabricio, 2026-12-16).

Lê a lista oficial de day-use da província (やまがたへの旅,
yamagatakanko.com — fonte registrada APROVADA no portão de
termos) e grava candidatos com site oficial da casa em
banhos/fila-yamagata-oficial.json. NENHUM fato entra desta
fonte: o mesclador injeta na fila e o leitor confirma tudo na
página oficial de cada casa. Casa sem site oficial, fechada
（休業/休館） ou só足湯 fica fora e nomeada no log — dúvida é
NÃO DIZ, nunca chute. Fonte fora do ar: fila anterior
preservada, sem apagar nada.
"""
import html
import json
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "banhos" / "fila-yamagata-oficial.json"
UA = {"User-Agent": "karutaro-banhos/1.0 (varredura Yamagata; "
                    "descoberta de banhos)"}
PAGINAS = ["https://yamagatakanko.com/theme/higaeri-onsen/"] + [
    f"https://yamagatakanko.com/theme/higaeri-onsen/"
    f"index_{i}_0__________.html" for i in (2, 3, 4)]
FONTE = {"nome": "やまがたへの旅（山形県公式観光サイト）"}


def buscar(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def extrair(detail, pagina):
    titulo = re.search(r"<title>([^<|]+)", pagina)
    bruto = html.unescape(titulo.group(1)).strip() if titulo else ""
    nome = bruto.split("｜")[0].strip()
    mun = re.search(r"（([^・）]+)・", bruto)
    oficiais = []
    for href, ancora in re.findall(
            r'href="(https?://[^"]+)"[^>]*>(.*?)</a>',
            pagina, flags=re.S):
        texto = re.sub(r"<[^>]+>", "", ancora).strip()
        if "yamagatakanko.com" in href:
            continue
        if "instagram.com" in href or "x.com" in href:
            continue
        if any(k in texto for k in ("公式", "ホームページ", "HP",
                                     "サイト")):
            oficiais.append(href)
    return nome, (mun.group(1) if mun else ""), oficiais


def main():
    ids = []
    try:
        for pagina in PAGINAS:
            ids += re.findall(r"attractions/detail_(\d+)\.html",
                              buscar(pagina))
            time.sleep(2)
    except Exception as e:
        print(f"[varredura-yamagata] lista oficial fora do ar "
              f"({e}); fila anterior preservada")
        return 0
    lugares, fora = [], []
    for detail in dict.fromkeys(ids):
        url = (f"https://yamagatakanko.com/attractions/"
               f"detail_{detail}.html")
        try:
            nome, municipio, oficiais = extrair(detail, buscar(url))
        except Exception as e:
            fora.append((detail, f"leitura falhou: {e}"))
            continue
        time.sleep(2)
        if "休業" in nome or "休館" in nome or "足湯" in nome:
            fora.append((nome, "fechada ou só足湯"))
            continue
        if not oficiais:
            fora.append((nome, "sem site oficial nomeado"))
            continue
        lugares.append({
            "id": f"yamagata-{detail}", "nome": nome,
            "municipio": municipio, "prefeitura": "山形県",
            "url_oficial": oficiais[0],
            "fonte_lista": {**FONTE, "url": url}})
    if not lugares:
        print("[varredura-yamagata] nenhum candidato; "
              "fila anterior preservada")
        return 0
    doc = {"expandido_em": date.today().isoformat(),
           "fatia": "banhos", "origem": "varredura-yamagata-oficial",
           "lugares": lugares}
    DESTINO.write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                       encoding="utf-8")
    print(f"[varredura-yamagata] {len(lugares)} candidato(s) com "
          f"site oficial; {len(fora)} fora nomeados:")
    for nome, motivo in fora:
        print(f"  fora: {nome} ({motivo})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
