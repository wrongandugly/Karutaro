#!/usr/bin/env python3
"""Varredura de Niigata — DESCOBERTA apenas (Fabricio, 2026-12-23).

Lê a categoria 温泉・宿 dos spots do にいがた観光ナビ
(niigata-kankou.or.jp, 新潟県観光公式； portão de termos lido
em 2026-12-23: site-policy só veda copiar texto/foto além do
uso privado/citação, sem proibição de coleta localizada) e
acrescenta candidatos novos com site oficial da casa em
banhos/fila-niigata-oficial.json. NENHUM fato entra desta
fonte: mesclador injeta na fila, leitor confirma na página
da casa. Sem site oficial, social, portal de associação/área,
só足湯 ou fechada: fora. Nunca remove candidato já gravado;
fonte fora do ar: fila anterior preservada.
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
DESTINO = RAIZ / "banhos" / "fila-niigata-oficial.json"
UA = {"User-Agent": "karutaro-banhos/1.0 (varredura Niigata; "
                    "descoberta de banhos)"}
LISTA = "https://niigata-kankou.or.jp/spot/index_{}_2__12.html"
FONTE = {"nome": "にいがた観光ナビ（新潟県観光公式）"}
SOCIAIS = ("instagram.com", "facebook.com", "x.com",
           "twitter.com", "youtube.com", "line.me")
PORTAIS = ("niigata-kankou.or.jp", "tsukiokaonsen.gr.jp",
           "iwamurokankou.com", "e-yuzawa.gr.jp", "senami.or.jp",
           "e-yahiko.com", "tokamachishikankou.jp",
           "myokotourism.jp", "gosen-kankou.niigata.jp",
           "gozu.jp", "m-uonuma.jp", "tsunan.info",
           "visitsado.com", "jalan.net", "rakuten.co.jp",
           "booking.com", "jhpds.net")


def buscar(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def extrair_ids(pagina):
    """Ids dos spots (detail_NNNN.html) na página da lista."""
    ids = []
    for m in re.finditer(r'detail_(\d+)\.html', pagina):
        if m.group(1) not in ids:
            ids.append(m.group(1))
    return ids


def _texto(pagina):
    return html.unescape(re.sub(r"<[^>]+>", " ", pagina))


def extrair_detalhe(pagina):
    """(nome, municipio, url_oficial) da página do spot."""
    m = re.search(r"<title>([^|<]+)", pagina)
    nome = html.unescape(m.group(1)).strip() if m else ""
    texto = _texto(pagina)
    municipio = ""
    mm = re.search(r"新潟県\s*([^\s]{1,10}?[市町村](?:[^\s]{1,4}?区)?)",
                   texto) or \
        re.search(r"([^\s]{1,8}?郡[^\s]{1,6}?[町村])", texto)
    if mm:
        municipio = mm.group(1)
    oficial = ""
    for link in re.finditer(r'href="(https?://[^"]+)"', pagina):
        url = html.unescape(link.group(1))
        dominio = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
        if any(s in dominio for s in SOCIAIS):
            continue
        if any(dominio == p or dominio.endswith("." + p)
               for p in PORTAIS):
            continue
        if "kankou" in dominio or "kanko" in dominio:
            continue
        oficial = url
        break
    return nome, municipio, oficial


def main():
    try:
        anterior = json.loads(
            DESTINO.read_text(encoding="utf-8"))["lugares"]
    except Exception:
        anterior = []
    conhecidos = {(c["nome"], c["url_oficial"]) for c in anterior}
    ids = []
    try:
        for pagina_num in range(1, 31):
            novos = [i for i in extrair_ids(
                buscar(LISTA.format(pagina_num))) if i not in ids]
            if not novos:
                break
            ids.extend(novos)
            time.sleep(2)
    except Exception as e:
        print(f"[varredura-niigata] lista oficial fora do ar "
              f"({e}); fila anterior preservada")
        return 0
    lugares, fora = list(anterior), []
    for sid in ids:
        url_spot = (f"https://niigata-kankou.or.jp/spot/"
                    f"detail_{sid}.html")
        try:
            pagina = buscar(url_spot)
            nome, municipio, oficial = extrair_detalhe(pagina)
        except Exception as e:
            fora.append((f"spot {sid}", f"detalhe fora do ar ({e})"))
            continue
        time.sleep(1)
        if not nome or not oficial:
            fora.append((nome or f"spot {sid}",
                         "sem site oficial da casa nomeado"))
            continue
        # Categoria do spot: área （温泉地） sem casa e só-sauna
        # ficam fora, igual à varredura manual de 2026-12-23.
        texto = _texto(pagina)
        if "日帰り温泉" not in texto \
                and "温泉宿泊施設" not in texto:
            fora.append((nome, "área ou só sauna, sem casa"))
            continue
        if "休業" in nome or "休館" in nome or "閉館" in nome \
                or nome.endswith("足湯"):
            fora.append((nome, "fechada ou só足湯"))
            continue
        if (nome, oficial) in conhecidos:
            continue
        conhecidos.add((nome, oficial))
        ident = hashlib.sha1(
            (nome + "|" + oficial).encode()).hexdigest()[:10]
        lugares.append({
            "id": f"niigata-{ident}", "nome": nome,
            "municipio": municipio, "prefeitura": "新潟県",
            "url_oficial": oficial,
            "fonte_lista": {**FONTE, "url": url_spot}})
    if len(lugares) == len(anterior):
        print(f"[varredura-niigata] nenhum candidato novo de "
              f"{len(ids)} spots; fila preservada")
        return 0
    doc = {"expandido_em": date.today().isoformat(),
           "fatia": "banhos", "origem": "varredura-niigata-oficial",
           "lugares": lugares}
    DESTINO.write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                       encoding="utf-8")
    print(f"[varredura-niigata] {len(lugares)} candidato(s) "
          f"({len(lugares) - len(anterior)} novo(s)) de "
          f"{len(ids)} spots; {len(fora)} fora nomeados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
