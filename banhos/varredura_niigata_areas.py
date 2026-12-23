#!/usr/bin/env python3
"""Áreas de Niigata — associação como PORTA, não fonte (Fabricio, 2026-12-23, opção B).

Varredura oficial (にいがた観光ナビ) + casas descobertas nas
listas das associações das áreas famosas (月岡・岩室・越後湯沢・
瀬波・弥彦・松之山・赤倉/妙高・咲花・湯田上・五頭・栃尾又/大湯・
六日町/石打/舞子/塩沢・津南/秋山郷・佐渡). Associação só porta:
nenhum fato dela entrou; candidato só com site oficial da casa;
portal/OTA/social fora. Fato só da página da casa, lido pelo
leitor (PODE day-use só com trecho que afirma, senão NÃO DIZ).
Portão de termos: nenhuma proibição de coleta localizada nas
páginas das portas lidas em 2026-12-23; robots.txt de cada
porta NÃO verificado — descoberta foi leitura manual, sem
coleta automatizada sobre as portas. Este módulo valida
banhos/fila-niigata-areas.json: esquema, ids/URLs únicos,
nenhum portal como url_oficial, dedup contra a fila oficial.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
FILA_AREAS = RAIZ / "banhos" / "fila-niigata-areas.json"
FILA_OFICIAL = RAIZ / "banhos" / "fila-niigata-oficial.json"

# Portas usadas (descoberta apenas), portão de termos 2026-12-21:
# robots sem bloqueio das listas e nenhum termo proibindo coleta
# localizado em nenhuma delas.
PORTAS = (
    "月岡温泉観光協会 (tsukiokaonsen.gr.jp)",
    "岩室温泉観光協会 (iwamurokankou.com)",
    "湯沢町観光協会 (e-yuzawa.gr.jp)",
    "瀬波温泉旅館協同組合 (senami.or.jp)",
    "弥彦観光協会 (e-yahiko.com)",
    "十日町市観光協会 (tokamachishikankou.jp)",
    "妙高観光局 (myokotourism.jp)",
    "五泉市観光協会 (gosen-kankou.niigata.jp)",
    "田上町観光協会 (PDF oficial)",
    "五頭温泉郷旅館協同組合 (gozu.jp)",
    "魚沼市観光協会 (宿ガイド PDF)",
    "南魚沼市観光協会 (m-uonuma.jp)",
    "津南町観光協会 (tsunan.info)",
    "佐渡観光協会 (visitsado.com)",
)

PORTAIS = (
    "tsukiokaonsen.gr.jp", "iwamurokankou.com", "e-yuzawa.gr.jp",
    "senami.or.jp", "e-yahiko.com", "tokamachishikankou.jp",
    "myokotourism.jp", "gosen-kankou.niigata.jp", "gozu.jp",
    "m-uonuma.jp", "tsunan.info", "visitsado.com",
    "niigata-kankou.or.jp", "jalan.net", "rakuten.co.jp",
    "booking.com", "instagram.com", "facebook.com",
    "twitter.com", "x.com", "jhpds.net",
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
            print(f"[niigata-areas] ERRO {e}")
        return 1
    print(f"[niigata-areas] {len(areas)} candidato(s) de área sãos; "
          f"{len(PORTAS)} portas registradas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
