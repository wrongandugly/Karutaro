#!/usr/bin/env python3
"""Varredura de Gunma — DESCOBERTA apenas (Fabricio, 2026-12-21).

Lê a categoria 温泉 dos spots do 心にググっと観光ぐんま
(gunma-kanko.jp, 群馬県観光公式サイト; fonte APROVADA no portão
de termos em 2026-12-21: robots livre, política sem proibição de
coleta automatizada, copyright veda copiar texto/foto) e grava
candidatos com site oficial da casa em
banhos/fila-gunma-oficial.json. NENHUM fato entra desta fonte:
mesclador injeta na fila, leitor confirma na página da casa.
Sem site oficial, só rede social, URL de associação de turismo
ou só足湯: fora e nomeado. Fonte fora do ar: fila anterior
preservada.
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
DESTINO = RAIZ / "banhos" / "fila-gunma-oficial.json"
UA = {"User-Agent": "karutaro-banhos/1.0 (varredura Gunma; "
                    "descoberta de banhos)"}
LISTA = ("https://gunma-kanko.jp/spots"
         "?q%5Bcategories_id_in%5D%5B%5D=24")
FONTE = {"nome": "心にググっと観光ぐんま（群馬県観光公式サイト）"}
SOCIAIS = ("instagram.com", "facebook.com", "x.com",
           "twitter.com", "youtube.com", "line.me")
# Portais de associação/área que o 公式URL nomeia no lugar da
# casa (conferidos na varredura de 2026-12-21): fato de área
# não é fato da casa, então ficam fora e nomeados.
PORTAIS = ("enjoy-minakami.jp", "oze-info.com", "oigami.net",
           "kusatsu-onsen.ne.jp", "tomioka-silk.jp",
           "minakami-port.com")


def buscar(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def extrair_ids(pagina):
    """Ids dos spots na página da lista (categoria 温泉)."""
    ids = []
    for m in re.finditer(r'href="/spots/(\d+)[?"]', pagina):
        if m.group(1) not in ids:
            ids.append(m.group(1))
    return ids


def _celula(pagina, rotulo):
    m = re.search(r"<th[^>]*>" + rotulo + r"</th>\s*"
                  r"<td[^>]*>(.*?)</td>", pagina, re.S)
    return m.group(1) if m else ""


def extrair_detalhe(pagina):
    """(nome, municipio, url_oficial) da página do spot."""
    m = re.search(r"<title>([^|<]+)", pagina)
    nome = html.unescape(m.group(1)).strip() if m else ""
    endereco = html.unescape(
        re.sub(r"<[^>]+>", "", _celula(pagina, "住所"))).strip()
    municipio = ""
    mm = re.search(r"郡([^郡]{1,6}?[町村])", endereco) or \
        re.search(r"^([^/]{1,8}?[市町村])", endereco)
    if mm:
        municipio = mm.group(1)
    oficial = ""
    link = re.search(r'href="(https?://[^"]+)"',
                     _celula(pagina, "公式URL"))
    if link:
        url = html.unescape(link.group(1))
        dominio = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
        if "gunma-kanko.jp" not in dominio \
                and "kanko" not in dominio \
                and not any(s in dominio for s in SOCIAIS) \
                and not any(p in dominio for p in PORTAIS):
            oficial = url
    return nome, municipio, oficial


def main():
    ids = []
    try:
        pagina_num = 1
        while pagina_num <= 20:
            url = LISTA if pagina_num == 1 else \
                f"{LISTA}&page={pagina_num}"
            novos = [i for i in extrair_ids(buscar(url))
                     if i not in ids]
            if not novos:
                break
            ids.extend(novos)
            pagina_num += 1
            time.sleep(2)
    except Exception as e:
        print(f"[varredura-gunma] lista oficial fora do ar "
              f"({e}); fila anterior preservada")
        return 0
    lugares, fora, vistos = [], [], set()
    for sid in ids:
        url_spot = f"https://gunma-kanko.jp/spots/{sid}"
        try:
            nome, municipio, oficial = extrair_detalhe(
                buscar(url_spot))
        except Exception as e:
            fora.append((f"spot {sid}", f"detalhe fora do ar ({e})"))
            continue
        time.sleep(1)
        if not nome:
            fora.append((f"spot {sid}", "sem nome no detalhe"))
            continue
        if "休業" in nome or "休館" in nome or nome.endswith("足湯"):
            fora.append((nome, "fechada ou só足湯"))
            continue
        if not oficial:
            fora.append((nome, "sem site oficial da casa nomeado"))
            continue
        chave = (nome, oficial)
        if chave in vistos:
            continue
        vistos.add(chave)
        ident = hashlib.sha1(
            (nome + "|" + oficial).encode()).hexdigest()[:10]
        lugares.append({
            "id": f"gunma-{ident}", "nome": nome,
            "municipio": municipio, "prefeitura": "群馬県",
            "url_oficial": oficial,
            "fonte_lista": {**FONTE, "url": url_spot}})
    if not lugares:
        print("[varredura-gunma] nenhum candidato; "
              "fila anterior preservada")
        return 0
    doc = {"expandido_em": date.today().isoformat(),
           "fatia": "banhos", "origem": "varredura-gunma-oficial",
           "lugares": lugares}
    DESTINO.write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                       encoding="utf-8")
    print(f"[varredura-gunma] {len(lugares)} candidato(s) com "
          f"site oficial de {len(ids)} spots; "
          f"{len(fora)} fora nomeados:")
    for nome, motivo in fora:
        print(f"  fora: {nome} ({motivo})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
