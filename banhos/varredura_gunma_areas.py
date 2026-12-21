#!/usr/bin/env python3
"""Áreas de Gunma — associação como PORTA, não fonte (Fabricio, 2026-12-21, opção B).

A varredura oficial (varredura_gunma.py) excluiu 51 spots sem site
da casa: áreas famosas cujo 公式URL é a associação de turismo
（草津・伊香保・四万・万座・老神・水上 etc.). Nesta segunda passada,
cada associação serviu só de porta de descoberta (lista de casas),
com portão de termos lido por fonte em 2026-12-21 — nenhuma
proibição de coleta encontrada nas portas usadas; copyright das
associações respeitado: nenhum fato delas entrou. Candidato só com
site oficial da própria casa (ou página dedicada da rede
operadora); portal/OTA/rede social fora. Fato continua sendo só
da página da casa, lido pelo leitor (PODE day-use só com trecho
que afirma, senão NÃO DIZ).

Resultado gravado em banhos/fila-gunma-areas.json (mesclador
injeta na fila, leitor drena 4/30min). Este módulo valida o
arquivo: esquema, ids/URLs únicos, nenhum portal como url_oficial
e dedup contra fila-gunma-oficial.json. Casa nova de área entra
por nova varredura nomeada, não por chute.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
FILA_AREAS = RAIZ / "banhos" / "fila-gunma-areas.json"
FILA_OFICIAL = RAIZ / "banhos" / "fila-gunma-oficial.json"

# Portas usadas (descoberta apenas), portão de termos 2026-12-21:
# robots sem bloqueio das listas e nenhum termo proibindo coleta
# localizado em nenhuma delas.
PORTAS = (
    "草津温泉観光協会 (kusatsu-onsen.ne.jp)",
    "渋川伊香保温泉観光協会 (ikaho-kankou.com)",
    "中之条町観光協会 (nakanojo-kanko.jp)",
    "みなかみ町観光協会 (enjoy-minakami.jp)",
    "老神温泉観光協会 (oigami.net)",
    "嬬恋村観光協会 (tsumagoi-kankou.jp)",
    "片品村観光協会 (oze-katashina.info)",
    "川場村観光協会 (kawabakankou.gunma.jp)",
    "沼田市観光協会 (numata-kankou.jp)",
    "高山村観光案内 (takayama-kanko.jp) — 0 casas com site",
    "太田市観光物産協会 (ota-kanko.jp)",
    "富岡市観光協会 (tomioka-silk.jp)",
    "安中市・藤岡市・上野村 (páginas municipais oficiais)",
)

# Domínio de portal/associação/OTA/social nunca é site da casa.
PORTAIS = (
    "kusatsu-onsen.ne.jp", "ikaho-kankou.com", "nakanojo-kanko.jp",
    "enjoy-minakami.jp", "oigami.net", "tsumagoi-kankou.jp",
    "oze-info.com", "oze-katashina.info", "ota-kanko.jp",
    "tomioka-silk.jp", "numata-kankou.jp", "takayama-kanko.jp",
    "minakami-port.com", "gunma-kanko.jp", "onsen-kusatsu.com",
    "shimaonsen.com", "jalan.net", "rakuten.co.jp", "booking.com",
    "instagram.com", "facebook.com", "twitter.com", "jhpds.net",
)


def dominio(url):
    return re.sub(r"^https?://(www\.)?", "", url or "").split("/")[0]


def eh_portal(url):
    dom = dominio(url)
    return any(dom == p or dom.endswith("." + p) for p in PORTAIS)


def norm(s):
    return re.sub(r"[\s・　（）()「」]",
                  "", unicodedata.normalize("NFKC", s or ""))


def validar(areas, oficial):
    """Lista de erros; vazia = fila sã."""
    erros = []
    ids, urls = set(), set()
    nomes_oficial = [norm(c.get("nome")) for c in oficial]
    urls_oficial = {(c.get("url_oficial") or "").rstrip("/")
                    for c in oficial}
    for c in areas:
        nome, url = c.get("nome", ""), c.get("url_oficial", "")
        if not c.get("id") or not nome or not url.startswith("http"):
            erros.append(f"esquema quebrado: {c!r}")
            continue
        if c["id"] in ids:
            erros.append(f"id duplicado: {c['id']}")
        if url.rstrip("/") in urls:
            erros.append(f"url duplicada: {url}")
        ids.add(c["id"])
        urls.add(url.rstrip("/"))
        if eh_portal(url):
            erros.append(f"portal como site da casa: {nome} {url}")
        if url.rstrip("/") in urls_oficial:
            erros.append(f"já estava na fila oficial: {nome}")
        nn = norm(nome)
        if any(nn in n or n in nn for n in nomes_oficial if n):
            erros.append(f"nome já na fila oficial: {nome}")
        if not (c.get("fonte_lista") or {}).get("url"):
            erros.append(f"sem porta registrada: {nome}")
    return erros


def main():
    areas = json.loads(FILA_AREAS.read_text(encoding="utf-8"))["lugares"]
    oficial = json.loads(
        FILA_OFICIAL.read_text(encoding="utf-8"))["lugares"]
    erros = validar(areas, oficial)
    if erros:
        for e in erros:
            print(f"[gunma-areas] ERRO {e}")
        return 1
    print(f"[gunma-areas] {len(areas)} candidato(s) de área sãos; "
          f"{len(PORTAS)} portas registradas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
