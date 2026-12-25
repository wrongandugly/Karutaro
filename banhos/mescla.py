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

Dedup declarado E registrado (conserto 2026-12-25): Niigata ficou
com 20 candidatos "restantes" parados desde 24/12 e o leitor
verde lendo 0. Os 20 ja tinham ficha sob outro id (radar) e a
mescla os derrubava a cada rodada so com um print no log —
nada persistia, entao o fechamento contava 20 restantes para
sempre. Agora toda duplicata entra em banhos/duplicatas.json
(id -> de quem e duplicata, motivo, data), que os workflows
publicam junto. Fechamento conta feitos + estacionados +
duplicatas; candidato fora da fila sem registro e defeito.

Host sozinho tambem nao e duplicata (mesmo conserto): grupo com
varias casas no mesmo dominio (vertex-group, hotel-juraku) tem
uma casa por trecho do caminho (/kuaterume-sado/ x
/iwamurokenkozoshin/). Duplicata por host exige candidato na
raiz do dominio ou mesmo primeiro trecho de uma URL conhecida;
trecho diferente e casa distinta e ENTRA na fila.

Autochecagem: se a fila resultante perder algum id que ja tinha,
aborta sem gravar. Idempotente: sem novos e sem duplicata nova,
nao grava nada.
"""
import json
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

RAIZ = Path(__file__).resolve().parents[1]
BANHOS = RAIZ / "banhos"
FILA = BANHOS / "fila.json"
ESTADO = BANHOS / "estado.json"
DUPLICATAS = BANHOS / "duplicatas.json"
FICHAS = BANHOS / "fichas"
IGNORAR = {"fila.json", "fila-cafes.json"}
HOJE = datetime.now(timezone(timedelta(hours=9))).date().isoformat()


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


def _trecho(url):
    """Primeiro trecho do caminho; '' na raiz ou em arquivo."""
    partes = [p for p in urlparse(url or "").path.split("/") if p]
    if not partes or "." in partes[0]:
        return ""
    return partes[0]


def _duplicata(cand, conhecido):
    """Motivo da duplicata, ou None se e casa distinta."""
    if (norm(cand.get("nome")) == norm(conhecido.get("nome"))
            and cand.get("prefeitura")
            and cand.get("prefeitura") == conhecido.get("prefeitura")
            and cand.get("municipio")
            and cand.get("municipio") == conhecido.get("municipio")):
        return "nome_exato+prefeitura+municipio"
    host_c = _host(cand.get("url_oficial"))
    if not host_c:
        return None
    urls_k = [conhecido.get("url_oficial")] + list(
        conhecido.get("fontes") or [])
    urls_host = [u for u in urls_k if u and _host(u) == host_c]
    if not urls_host:
        return None
    trecho_c = _trecho(cand.get("url_oficial"))
    if not trecho_c:
        return "mesmo_host_raiz"
    if any(_trecho(u) == trecho_c for u in urls_host):
        return "mesmo_host+trecho"
    return None  # mesmo dominio, trecho outro: casa distinta


def main():
    fila = _ler(FILA, {"lugares": []})
    estado = _ler(ESTADO, {"feitos": {}, "estacionados": {}})
    duplicatas = _ler(DUPLICATAS, {})
    ids_fila = {c["id"] for c in fila.get("lugares", [])}
    ids_estado = set(estado.get("feitos", {})) | set(estado.get("estacionados", {}))
    # Dedup (conserto 2026-12-23): era por SUBSTRING de nome e
    # derrubou em silencio 3 casas distintas de Gunma.
    # Leitor lia 0 com 4 restantes: elas nunca entraram na fila.
    # Conserto 2026-12-25: host sozinho derrubava casa distinta
    # de grupo (trecho outro) e duplicata verdadeira nao era
    # registrada — Niigata "20 restantes" com leitor lendo 0.
    conhecidos = list(fila.get("lugares", []))
    if FICHAS.exists():
        for f in sorted(FICHAS.glob("*.json")):
            d = _ler(f, {})
            if d.get("nome"):
                conhecidos.append(d)

    novos = []
    duplicatas_novas = 0
    for fonte in sorted(BANHOS.glob("fila-*.json")):
        if fonte.name in IGNORAR:
            continue
        doc = _ler(fonte, {})
        for c in doc.get("lugares", []):
            if not c.get("url_oficial") or not c.get("id") or not c.get("nome"):
                continue
            if c["id"] in ids_fila or c["id"] in ids_estado:
                continue
            if c["id"] in duplicatas:
                continue  # ja declarada e registrada
            achado = None
            for k in conhecidos:
                motivo = _duplicata(c, k)
                if motivo:
                    achado = (k, motivo)
                    break
            if achado:
                k, motivo = achado
                duplicatas[c["id"]] = {
                    "nome": c["nome"],
                    "duplicata_de": k.get("id"),
                    "duplicata_de_nome": k.get("nome"),
                    "motivo": motivo,
                    "em": HOJE,
                }
                duplicatas_novas += 1
                print(f"[mescla] duplicata declarada e registrada, fora: "
                      f"{c['id']} {c['nome']} = {k.get('id')} "
                      f"{k.get('nome')} ({motivo})")
                continue
            ids_fila.add(c["id"])
            conhecidos.append(c)
            novos.append(c)

    if duplicatas_novas:
        DUPLICATAS.write_text(
            json.dumps(duplicatas, ensure_ascii=False, indent=1,
                       sort_keys=True),
            encoding="utf-8")
        print(f"[mescla] {duplicatas_novas} duplicata(s) registrada(s) "
              f"em duplicatas.json ({len(duplicatas)} no total)")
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
