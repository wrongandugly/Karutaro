#!/usr/bin/env python3
"""Suite da mescla de banhos (offline, pastas temporarias).

Classe do defeito 2026-12-23: dedup por substring de nome
derrubou casas distintas (xara em outra provincia, nome contido
noutro) e o leitor lia 0 com candidatos restantes fora da fila.
Duplicata e mesmo host oficial ou nome exato+prefeitura+municipio.
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from banhos import mescla

falhas = []


def checa(nome, cond):
    print(("OK  " if cond else "FALHA ") + nome)
    if not cond:
        falhas.append(nome)


def cenario(fichas, candidatos):
    tmp = Path(tempfile.mkdtemp())
    (tmp / "fichas").mkdir()
    for i, f in enumerate(fichas):
        (tmp / "fichas" / f"f{i}.json").write_text(
            json.dumps(f, ensure_ascii=False), encoding="utf-8")
    (tmp / "fila.json").write_text(
        json.dumps({"lugares": []}), encoding="utf-8")
    (tmp / "estado.json").write_text(
        json.dumps({"feitos": {}, "estacionados": {}}),
        encoding="utf-8")
    (tmp / "fila-gunma-areas.json").write_text(
        json.dumps({"lugares": candidatos}, ensure_ascii=False),
        encoding="utf-8")
    mescla.BANHOS = tmp
    mescla.FILA = tmp / "fila.json"
    mescla.ESTADO = tmp / "estado.json"
    mescla.FICHAS = tmp / "fichas"
    mescla.main()
    fila = json.loads((tmp / "fila.json").read_text(encoding="utf-8"))
    return {c["id"] for c in fila["lugares"]}


FICHAS = [
    {"nome": "本白根温泉", "prefeitura": "群馬県",
     "fontes": ["http://www.princehotels.co.jp/tsumagoi/"]},
    {"nome": "柏屋旅館", "prefeitura": "福島県", "municipio": "岩瀬郡天栄村",
     "fontes": ["https://kashiwayaryokan.com/"]},
    {"nome": "檜の宿　水上山荘", "prefeitura": "群馬県",
     "municipio": "みなかみ町",
     "fontes": ["https://www.minakamisansou.co.jp/"]},
]
CANDS = [
    {"id": "g1", "nome": "白根温泉", "prefeitura": "群馬県",
     "municipio": "", "url_oficial": "https://www.karakurakan.com/"},
    {"id": "g2", "nome": "柏屋旅館", "prefeitura": "群馬県",
     "municipio": "中之条町", "url_oficial": "http://www.kashiwaya.org/"},
    {"id": "g3", "nome": "水上山荘", "prefeitura": "群馬県",
     "municipio": "みなかみ町",
     "url_oficial": "https://www.minakamisansou.co.jp/"},
    {"id": "g4", "nome": "柏屋旅館", "prefeitura": "福島県",
     "municipio": "岩瀬郡天栄村",
     "url_oficial": "https://outra-casa.example.jp/"},
]
entraram = cenario(FICHAS, CANDS)
checa("nome contido noutro entra (白根温泉)", "g1" in entraram)
checa("xara em outra provincia entra (柏屋 Gunma)", "g2" in entraram)
checa("mesmo host oficial e duplicata (水上山荘)", "g3" not in entraram)
checa("nome exato+prefeitura+municipio e duplicata", "g4" not in entraram)

sys.exit(1 if falhas else 0)
