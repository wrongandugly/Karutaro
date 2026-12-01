#!/usr/bin/env python3
"""Escritor de hospedagens/banhos — um por fatia (shard).

Uso: python3 -m analise.escritores.escritor --shard chubu

Lê SOMENTE a sua fila (analise/filas/<shard>.json), escreve
SOMENTE nas suas pastas (analise/paginas/<shard>/,
analise/fatos/<shard>/, analise/estado/<shard>.json). Nenhum
escritor toca no arquivo de outro — a frota já pagou uma vez
pela lição da colisão de gêmeos.

Lote máximo por corrida: ANALISTA_LOTE (padrão 3). Lugar sem
página OTA ou com fetch falho é ESTACIONADO com motivo e a
corrida segue (skip-and-retry).
"""

import argparse
import json
import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # analise/
sys.path.insert(0, str(BASE.parent))

from analise.motor import processa  # noqa: E402


def _ler_json(path, padrao):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return padrao


def _gravar_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=1),
                          encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", required=True)
    args = ap.parse_args()
    shard = args.shard
    lote = int(os.environ.get("ANALISTA_LOTE", "3"))
    fila = _ler_json(BASE / "filas" / f"{shard}.json", {"lugares": []})
    estado = _ler_json(BASE / "estado" / f"{shard}.json",
                       {"feitos": {}, "estacionados": {}, "excluidos": {}})
    rankings, areas = {}, {}
    feitos_hoje = 0
    for lugar in fila.get("lugares", []):
        lid = lugar["id"]
        if lugar.get("excluido"):
            estado["excluidos"][lid] = {"motivo": lugar["excluido"],
                                        "em": processa.HOJE}
            continue
        if lid in estado["feitos"]:
            continue
        if feitos_hoje >= lote:
            break
        try:
            auditoria, pagina = processa.processar(
                lugar, lugar.get("ficha"), "hospedagem", rankings, areas)
        except processa.LugarEstacionado as e:
            estado["estacionados"][lid] = {"motivo": str(e),
                                           "em": processa.HOJE}
            print(f"ESTACIONADO {lid}: {e}")
            continue
        destino = BASE / "paginas" / shard / f"{lid}.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina, encoding="utf-8")
        _gravar_json(BASE / "fatos" / shard / f"{lid}.json", auditoria)
        estado["feitos"][lid] = {"em": processa.HOJE,
                                 "pagina": f"analise/paginas/{shard}/{lid}.html"}
        estado["estacionados"].pop(lid, None)
        feitos_hoje += 1
        print(f"OK {lid} -> {destino}")
    _gravar_json(BASE / "estado" / f"{shard}.json", estado)
    print(f"shard {shard}: {feitos_hoje} página(s) nesta corrida; "
          f"feitos={len(estado['feitos'])} "
          f"estacionados={len(estado['estacionados'])} "
          f"excluidos={len(estado['excluidos'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
