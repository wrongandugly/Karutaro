#!/usr/bin/env python3
"""Mesclador da fatia de banhos: injeta candidatos na fila de leitura.

O leitor (banhos/leitor.py) so le banhos/fila.json. Os arquivos de
descoberta (sementes do construtor e radares Places/OSM) gravam
banhos/fila-*.json vizinhos. Este robo faz a ponte: junta os
candidatos com url_oficial de todos os banhos/fila-*.json (menos
fila.json e fila-cafes.json), tira quem ja esta na fila, quem ja
tem ficha e quem ja foi lido/estacionado, e acrescenta os novos
em banhos/fila.json.

Fila reconstruida do repo quando o cofre esta restrito
(2026-12-24, cota 402): o leitor roda a mescla antes de ler.
DESCOBERTA apenas: nenhum fato entra aqui — a leitura confirma
tudo na pagina oficial de cada casa (regra da casa).

Autochecagem: se a fila resultante perder algum id que ja tinha,
aborta sem gravar. Idempotente: sem novos, nao grava nada.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

RAIZ = Path(__file__).resolve().parents[1]
BANHOS = RAIZ / "banhos"
FILA = BANHOS / "fila.json"
ESTADO = BANHOS / "estado.json"
FICHAS = BANHOS / "fichas"
IGNORAR = {"fila.json", "fila-cafes.json"}


def _ler(p, padrao):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return padrao


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    return re.sub(r"[\s・　（）()「」]", "", s)


def _host(url):
    return (urlparse(url or "").hostname or "").removeprefix("www.")


def _duplicata(cand, conhecido):
    host_c = _host(cand.get("url_oficial"))
    urls_k = [conhecido.get("url_oficial")] + list(
        conhecido.get("fontes") or [])
    if host_c and any(_host(u) == host_c for u in urls_k if u):
        return True
    return (norm(cand.get("nome")) == norm(conhecido.get("nome"))
            and cand.get("prefeitura")
            and cand.get("prefeitura") == conhecido.get("prefeitura")
            and cand.get("municipio")
            and cand.get("municipio") == conhecido.get("municipio"))


def main():
    fila = _ler(FILA, {"lugares": []})
    estado = _ler(ESTADO, {"feitos": {}, "estacionados": {}})
    ids_fila = {c["id"] for c in fila.get("lugares", [])}
    ids_estado = set(estado.get("feitos", {})) | set(estado.get("estacionados", {}))
    # Dedup (conserto 2026-12-23): era por SUBSTRING de nome e
    # derrubou em silencio 3 casas distintas de Gunma — 白根温泉
    # (casa em 本白根温泉), 柏屋旅館 e 紅葉館 (xaras de Fukushima).
    # Leitor lia 0 com 4 restantes: elas nunca entraram na fila.
    # Duplicata agora e: mesmo host oficial, OU nome exato +
    # mesma prefeitura + mesmo municipio (ambos conhecidos).
    conhecidos = list(fila.get("lugares", []))
    if FICHAS.exists():
        for f in FICHAS.glob("*.json"):
            d = _ler(f, {})
            if d.get("nome"):
                conhecidos.append(d)

    novos = []
    for fonte in sorted(BANHOS.glob("fila-*.json")):
        if fonte.name in IGNORAR:
            continue
        doc = _ler(fonte, {})
        for c in doc.get("lugares", []):
            if not c.get("url_oficial") or not c.get("id") or not c.get("nome"):
                continue
            if c["id"] in ids_fila or c["id"] in ids_estado:
                continue
            if any(_duplicata(c, k) for k in conhecidos):
                print(f"[mescla] duplicata declarada, fora: "
                      f"{c['id']} {c['nome']}")
                continue
            ids_fila.add(c["id"])
            conhecidos.append(c)
            novos.append(c)

    if not novos:
        print("[mescla] nenhum candidato novo")
        return 0
    fila["lugares"] = fila.get("lugares", []) + novos
    depois = {c["id"] for c in fila["lugares"]}
    assert ids_fila <= depois, "autochecagem falhou: id perdido na mescla"
    FILA.write_text(json.dumps(fila, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print(f"[mescla] {len(novos)} candidato(s) novo(s) na fila de leitura")
    return 0


if __name__ == "__main__":
    sys.exit(main())
