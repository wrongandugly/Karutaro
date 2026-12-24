#!/usr/bin/env python3
"""Suíte do cofre da empresa — invariantes offline, sem rede.

A família empresa era a única sem suíte (amarelo do vigia de
código, 2026-12-18). O que dá pra provar sem tocar no Supabase:
a lista LIMPEZA não escapa da raiz, não tem duplicata, a versão
leve é subconjunto sem o arquivo pesado, e o hash local bate.
"""
import hashlib
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "cofre_empresa", AQUI / "cofre_empresa.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

falhas = []


def checa(nome, cond):
    print(("OK  " if cond else "FALHA ") + nome)
    if not cond:
        falhas.append(nome)


checa("LIMPEZA sem duplicata", len(mod.LIMPEZA) == len(set(mod.LIMPEZA)))
checa("LIMPEZA não escapa da raiz",
      all(not p.startswith(("/", "..")) and "/../" not in p
          for p in mod.LIMPEZA))
checa("LIMPEZA_LEVE é subconjunto", set(mod.LIMPEZA_LEVE) <= set(mod.LIMPEZA))
checa("leve fora o arquivo pesado",
      all(not p.startswith(mod.ARQUIVO) for p in mod.LIMPEZA_LEVE))
checa("cadernos são facts/wants",
      mod.CADERNOS == ["facts.json", "wants.json"])
checa("bucket é o da empresa", mod.BUCKET == "cofre-empresa")
checa("manifesto dentro do banco",
      mod.MANIFESTO_LIMPEZA.startswith("banco/"))

with tempfile.TemporaryDirectory() as tmp:
    raiz_velha = mod.RAIZ
    mod.RAIZ = Path(tmp)
    try:
        alvo = Path(tmp) / "x.json"
        alvo.write_text('{"a": 1}', encoding="utf-8")
        esperado = hashlib.sha256(b'{"a": 1}').hexdigest()
        checa("_hash bate com sha256", mod._hash("x.json") == esperado)
        try:
            mod._hash("nada.json")
            checa("_hash de ausente levanta (chamador só passa existente)",
                  False)
        except FileNotFoundError:
            checa("_hash de ausente levanta (chamador só passa existente)",
                  True)
    finally:
        mod.RAIZ = raiz_velha

# Mescla na subida (2026-12-23, onda de Tokushima apagada por
# turno velho): remoto ganhou QUEROs novos durante o turno, o
# local mexeu num QUERO antigo — o fundido guarda os dois.
_base = json.dumps([{"number": 1, "what": "a", "active": True},
                    {"number": 2, "what": "b", "active": True}]).encode()
_remoto = json.dumps([{"number": 1, "what": "a", "active": True},
                      {"number": 2, "what": "b", "active": True},
                      {"number": 3, "what": "onda nova",
                       "active": True}]).encode()
_local = json.dumps([{"number": 1, "what": "a", "active": False},
                     {"number": 2, "what": "b", "active": True}]).encode()
_fundido = {w["number"]: w for w in json.loads(
    mod.mesclar_caderno("wants.json", _base, _remoto, _local))}
checa("mescla wants: onda nova do remoto sobrevive",
      3 in _fundido and _fundido[3]["what"] == "onda nova")
checa("mescla wants: mudanca local sobrevive",
      _fundido[1]["active"] is False)
checa("mescla wants: sem base, onda nova sobrevive igual",
      3 in {w["number"] for w in json.loads(
          mod.mesclar_caderno("wants.json", None, _remoto, _local))})
# Fila leve: remoto enfileirou numeros novos, local deu baixa num
# entregue — uniao 3 vias guarda os novos e respeita a baixa.
_fundido_leve = json.loads(mod.mesclar_caderno(
    "leve.json", b"[10, 11]", b"[10, 11, 12, 13]", b"[11]"))
checa("mescla leve: numeros novos do remoto sobrevivem",
      12 in _fundido_leve and 13 in _fundido_leve)
checa("mescla leve: baixa local respeitada",
      10 not in _fundido_leve and 11 in _fundido_leve)

# Corrida de subida (2026-12-23): dois turnos sobem wants ao
# mesmo tempo a partir da mesma base — um enfileirou onda nova,
# o outro mexeu num QUERO antigo. Nenhum apaga o outro, mesmo
# com a escrita do segundo caindo entre a escrita e a
# conferencia do primeiro (loja falsa, sem rede).
import time as _time
_time.sleep = lambda *_: None  # pausa da conferencia nao e o teste
with tempfile.TemporaryDirectory() as tmp:
    raiz_velha = mod.RAIZ
    mod.RAIZ = Path(tmp)
    loja = {}
    base = json.dumps([{"number": 1, "what": "a", "active": True}])
    loja["wants.json"] = base.encode()
    (Path(tmp) / "wants.json").write_text(json.dumps(
        [{"number": 1, "what": "a", "active": True},
         {"number": 2, "what": "onda Tokushima", "active": True}]),
        encoding="utf-8")
    mod._snapshot_gravar("wants.json", base.encode())
    _remoto_real, _subir_real = mod._remoto_bytes, mod._subir_bytes
    escritas = {"n": 0}

    def _subir_falso(rel, dados):
        escritas["n"] += 1
        loja[rel] = dados
        if escritas["n"] == 1:
            # o outro turno (copia velha, mexeu no QUERO 1) escreve
            # por cima logo depois da nossa primeira escrita
            loja[rel] = json.dumps(
                [{"number": 1, "what": "a", "active": False}]).encode()
        return {"arquivo": rel, "bytes": len(dados),
                "sha256": hashlib.sha256(dados).hexdigest()}

    mod._remoto_bytes = lambda rel: loja.get(rel)
    mod._subir_bytes = _subir_falso
    try:
        mod.subir("wants.json")
    finally:
        mod._remoto_bytes, mod._subir_bytes = _remoto_real, _subir_real
        mod.RAIZ = raiz_velha
    final = {w["number"]: w for w in json.loads(loja["wants.json"])}
    checa("corrida: onda nova sobrevive a subida alheia",
          2 in final)
    checa("corrida: mudanca do outro turno sobrevive",
          final[1]["active"] is False)

# Manifesto: turno parcial nao encolhe o indice do outro.
_man = mod.mesclar_manifesto(
    [{"arquivo": "a.json", "sha256": "1"},
     {"arquivo": "b.json", "sha256": "2"}],
    [{"arquivo": "b.json", "sha256": "3"}])
checa("manifesto mesclado conserva arquivo alheio",
      {i["arquivo"]: i["sha256"] for i in _man}
      == {"a.json": "1", "b.json": "3"})



# Cota 402 (2026-12-24): manifesto restrito degrada declarado,
# nunca vira "manifesto nao existe"; cache com hash igual
# dispensa descida (corte de egress na raiz).
_req_real = mod._req
mod._req = lambda *a, **k: (402, b"exceed_cached_egress_quota")
try:
    try:
        mod._manifesto_remoto()
        checa("402 no manifesto levanta CofreRestrito", False)
    except mod.CofreRestrito:
        checa("402 no manifesto levanta CofreRestrito", True)
    checa("baixar_limpeza degrada em 402 sem derrubar",
          mod.baixar_limpeza() == [])
finally:
    mod._req = _req_real
with tempfile.TemporaryDirectory() as tmp:
    raiz_velha = mod.RAIZ
    mod.RAIZ = Path(tmp)
    dados = b'{"a": 1}'
    (Path(tmp) / "x.json").write_bytes(dados)
    sha = hashlib.sha256(dados).hexdigest()
    mod._req = lambda *a, **k: (_ for _ in ()).throw(
        AssertionError("baixou apesar do cache"))
    try:
        item = mod.baixar("x.json", sha)
        checa("cache com hash igual dispensa descida",
              item.get("cache") is True)
    finally:
        mod._req = _req_real
        mod.RAIZ = raiz_velha

sys.exit(1 if falhas else 0)
