#!/usr/bin/env python3
"""Suíte do cofre da empresa — invariantes offline, sem rede.

A família empresa era a única sem suíte (amarelo do vigia de
código, 2026-12-18). O que dá pra provar sem tocar no Supabase:
a lista LIMPEZA não escapa da raiz, não tem duplicata, a versão
leve é subconjunto sem o arquivo pesado, e o hash local bate.
"""
import hashlib
import importlib.util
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

sys.exit(1 if falhas else 0)
