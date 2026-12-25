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
    mescla.DUPLICATAS = tmp / "duplicatas.json"
    mescla.FICHAS = tmp / "fichas"
    mescla.main()
    fila = json.loads((tmp / "fila.json").read_text(encoding="utf-8"))
    dup = {}
    if (tmp / "duplicatas.json").exists():
        dup = json.loads((tmp / "duplicatas.json").read_text(encoding="utf-8"))
    return {c["id"] for c in fila["lugares"]}, dup, tmp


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
entraram, duplicatas, _tmp = cenario(FICHAS, CANDS)
checa("nome contido noutro entra (白根温泉)", "g1" in entraram)
checa("xara em outra provincia entra (柏屋 Gunma)", "g2" in entraram)
checa("mesmo host oficial e duplicata (水上山荘)", "g3" not in entraram)
checa("nome exato+prefeitura+municipio e duplicata", "g4" not in entraram)

# Classe 2026-12-25: duplicata registrada, nunca so no log.
checa("duplicata por host registrada com motivo",
      duplicatas.get("g3", {}).get("motivo") == "mesmo_host_raiz")
checa("duplicata por nome registrada",
      "g4" in duplicatas and "duplicata_de_nome" in duplicatas["g4"])
checa("quem entrou nao esta no registro",
      "g1" not in duplicatas and "g2" not in duplicatas)

# Mesmo dominio de grupo, trecho outro = casa distinta, entra.
FICHAS_GRUPO = [
    {"id": "iwamuro", "nome": "遊雁の湯よりなれ", "prefeitura": "新潟県",
     "municipio": "新潟市西蒲区",
     "fontes": ["https://www.vertex-group.co.jp/iwamurokenkozoshin/"]},
    {"id": "sakura", "nome": "さくらの湯", "prefeitura": "新潟県",
     "municipio": "弥彦村",
     "fontes": ["https://www.hotel-juraku.co.jp/sakura/"]},
]
CANDS_GRUPO = [
    {"id": "n1", "nome": "クアテルメ佐渡", "prefeitura": "新潟県",
     "municipio": "佐渡市",
     "url_oficial": "https://www.vertex-group.co.jp/kuaterume-sado/index.html"},
    {"id": "n2", "nome": "やひこ桜井郷温泉 さくらの湯", "prefeitura": "新潟県",
     "municipio": "弥彦村",
     "url_oficial": "http://www.hotel-juraku.co.jp/sakura/"},
    {"id": "n3", "nome": "ゆ処そば処 磐舟", "prefeitura": "新潟県",
     "municipio": "村上市",
     "url_oficial": "http://www.taikanso.senaminoyu.co.jp/bansyu/index.php"},
]
FICHAS_GRUPO.append(
    {"id": "taikanso", "nome": "大観荘せなみの湯", "prefeitura": "新潟県",
     "municipio": "村上市",
     "fontes": ["https://www.taikanso.senaminoyu.co.jp/",
                "https://www.taikanso.senaminoyu.co.jp/onsen/"]})
entraram2, duplicatas2, tmp2 = cenario(FICHAS_GRUPO, CANDS_GRUPO)
checa("grupo mesmo host trecho outro entra (クアテルメ佐渡)", "n1" in entraram2)
checa("subdominio trecho outro entra (磐舟)", "n3" in entraram2)
checa("mesmo host+trecho e duplicata registrada",
      "n2" not in entraram2
      and duplicatas2.get("n2", {}).get("motivo") == "mesmo_host+trecho"
      and duplicatas2["n2"].get("duplicata_de") == "sakura")

# Idempotencia: segunda rodada nao muda fila nem registro.
antes_fila = (tmp2 / "fila.json").read_text(encoding="utf-8")
antes_dup = (tmp2 / "duplicatas.json").read_text(encoding="utf-8")
mescla.main()
checa("segunda rodada idempotente",
      (tmp2 / "fila.json").read_text(encoding="utf-8") == antes_fila
      and (tmp2 / "duplicatas.json").read_text(encoding="utf-8") == antes_dup)

sys.exit(1 if falhas else 0)
