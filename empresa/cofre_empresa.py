#!/usr/bin/env python3
"""Cofre da empresa — banco bruto fora do repo publico.

Projeto Supabase Againdex-empresa (ref gvgffzddncrvdgretbta),
bucket privado cofre-empresa. A frota baixa os cadernos
(facts.json, wants.json) no inicio do turno e sobe no fim;
o repo publico fica com site, salas e agregados.

Chave: SUPABASE_EMPRESA_SECRET (segredo do repo, nunca no codigo).
Sem chave, --baixar/--subir FALHAM: melhor o turno quebrar do
que o banco voltar pro publico em silencio.
"""
import argparse, hashlib, json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REF = "gvgffzddncrvdgretbta"
SB_URL = f"https://{REF}.supabase.co"
BUCKET = "cofre-empresa"
SECRET = os.environ.get("SUPABASE_EMPRESA_SECRET", "")
CADERNOS = ["facts.json", "wants.json"]

def _req(method, path, data=None, ctype="application/octet-stream"):
    if not SECRET:
        raise SystemExit("cofre-empresa: SUPABASE_EMPRESA_SECRET ausente")
    req = urllib.request.Request(SB_URL + path, method=method, data=data)
    req.add_header("apikey", SECRET)
    req.add_header("Authorization", "Bearer " + SECRET)
    if data is not None:
        req.add_header("Content-Type", ctype)
        req.add_header("x-upsert", "true")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()

def garantir_bucket():
    st, body = _req("POST", "/storage/v1/bucket",
        json.dumps({"id": BUCKET, "name": BUCKET, "public": False}).encode(),
        "application/json")
    if st in (200, 201):
        return "criado"
    if st in (400, 409) and b"exist" in body.lower():
        return "ja existia"
    raise SystemExit(f"cofre-empresa: bucket falhou HTTP {st}: {body[:200]!r}")

def subir(rel):
    dados = (RAIZ / rel).read_bytes()
    st, body = _req("POST", f"/storage/v1/object/{BUCKET}/banco/{rel}", dados, "application/json")
    if st not in (200, 201):
        raise SystemExit(f"cofre-empresa: subir {rel} HTTP {st}: {body[:200]!r}")
    return {"arquivo": rel, "bytes": len(dados),
            "sha256": hashlib.sha256(dados).hexdigest()}

def baixar(rel):
    st, body = _req("GET", f"/storage/v1/object/{BUCKET}/banco/{rel}")
    if st != 200:
        raise SystemExit(f"cofre-empresa: baixar {rel} HTTP {st}")
    json.loads(body)  # nunca grava caderno quebrado
    (RAIZ / rel).write_bytes(body)
    return {"arquivo": rel, "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest()}

def provar():
    estado = garantir_bucket()
    prova = {"prova": "cofre-empresa", "quando": datetime.now(timezone.utc).isoformat()}
    dados = json.dumps(prova).encode()
    st, _ = _req("POST", f"/storage/v1/object/{BUCKET}/prova.json", dados, "application/json")
    if st not in (200, 201):
        raise SystemExit(f"cofre-empresa: prova subir HTTP {st}")
    st, body = _req("GET", f"/storage/v1/object/{BUCKET}/prova.json")
    ok = st == 200 and json.loads(body) == prova
    if not ok:
        raise SystemExit("cofre-empresa: prova baixar nao confere")
    return {"bucket": BUCKET, "bucket_estado": estado, "chave_funciona": True,
            "quando": prova["quando"]}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provar", action="store_true")
    ap.add_argument("--subir-banco", action="store_true")
    ap.add_argument("--baixar-banco", action="store_true")
    a = ap.parse_args()
    if a.provar:
        r = provar()
        (RAIZ / "empresa/resultado-teste.json").write_text(
            json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        print("cofre-empresa: chave provada, bucket", r["bucket_estado"])
    elif a.subir_banco:
        garantir_bucket()
        itens = [subir(c) for c in CADERNOS]
        man = {"quando": datetime.now(timezone.utc).isoformat(), "itens": itens}
        _req("POST", f"/storage/v1/object/{BUCKET}/banco/manifesto.json",
             json.dumps(man, indent=1).encode(), "application/json")
        (RAIZ / "empresa/resultado-migracao.json").write_text(
            json.dumps({"destino": f"{BUCKET}/banco/", **man},
                       ensure_ascii=False, indent=1), encoding="utf-8")
        print("cofre-empresa: banco subiu", [(i["arquivo"], i["bytes"]) for i in itens])
    elif a.baixar_banco:
        itens = [baixar(c) for c in CADERNOS]
        print("cofre-empresa: banco baixou", [(i["arquivo"], i["bytes"]) for i in itens])
    else:
        ap.print_help(); return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
