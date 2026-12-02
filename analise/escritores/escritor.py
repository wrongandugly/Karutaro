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

ANALISTA_REFAZER=1: além dos lugares novos, REPROCESSA os já
feitos (página e fatos são regerados com os dados frescos da
OTA e o motor atual) — é assim que uma melhoria do motor
(ex.: a camada NOSSA LEITURA) chega às páginas já publicadas
pelas corridas normais deste escritor. Lugar refeito não
consome o lote dos novos.
"""

import argparse
import json
import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # analise/
sys.path.insert(0, str(BASE.parent))

from analise.motor import leitura, processa  # noqa: E402


def _ler_json(path, padrao):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return padrao


def _gravar_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=1),
                          encoding="utf-8")


def _conjunto(shard):
    """Resumos comparáveis dos lugares já gravados DESTA fatia —
    o campo de comparação da NOSSA LEITURA (posição/normas)."""
    out = []
    pasta = BASE / "fatos" / shard
    if pasta.exists():
        for arq in sorted(pasta.glob("*.json")):
            resumo = leitura.resumo_de_auditoria(_ler_json(arq, {}))
            if resumo:
                out.append(resumo)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", required=True)
    args = ap.parse_args()
    shard = args.shard
    lote = int(os.environ.get("ANALISTA_LOTE", "3"))
    refazer = os.environ.get("ANALISTA_REFAZER") == "1"
    fila = _ler_json(BASE / "filas" / f"{shard}.json", {"lugares": []})
    estado = _ler_json(BASE / "estado" / f"{shard}.json",
                       {"feitos": {}, "estacionados": {}, "excluidos": {}})
    estado_path = BASE / "estado" / f"{shard}.json"
    rankings, areas = {}, {}
    conjunto = _conjunto(shard)
    feitos_hoje = 0
    refeitos_hoje = 0
    vis_instalacao = 0  # B37: rótulos de instalação não tratados
    vis_desconhecidos = 0  # B37: pictogramas desconhecidos
    for lugar in fila.get("lugares", []):
        lid = lugar["id"]
        if lugar.get("excluido"):
            estado["excluidos"][lid] = {"motivo": lugar["excluido"],
                                        "em": processa.HOJE}
            _gravar_json(estado_path, estado)  # B38: incremental
            continue
        ja_feito = lid in estado["feitos"]
        if ja_feito and not refazer:
            continue
        if not ja_feito and feitos_hoje >= lote:
            break
        try:
            auditoria, pagina = processa.processar(
                lugar, lugar.get("ficha"), "hospedagem", rankings, areas,
                conjunto)
        except processa.LugarEstacionado as e:
            estado["estacionados"][lid] = {"motivo": str(e),
                                           "em": processa.HOJE}
            _gravar_json(estado_path, estado)  # B38: incremental
            print(f"ESTACIONADO {lid}: {e}")
            continue
        destino = BASE / "paginas" / shard / f"{lid}.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina, encoding="utf-8")
        _gravar_json(BASE / "fatos" / shard / f"{lid}.json", auditoria)
        estado["feitos"][lid] = {"em": processa.HOJE,
                                 "pagina": f"analise/paginas/{shard}/{lid}.html"}
        estado["estacionados"].pop(lid, None)
        # B38: estado gravado A CADA lugar — se o job morrer
        # (timeout de 30 min com REFAZER=1), o progresso parcial
        # já está no disco e o passo salva (if: always()) o sobe.
        _gravar_json(estado_path, estado)
        _vis = auditoria.get("visibilidade") or {}
        vis_instalacao += int(
            _vis.get("rotulos_instalacao_encontrados_nao_tratados") or 0)
        vis_desconhecidos += int(_vis.get("picto_desconhecidos") or 0)
        resumo = leitura.resumo_de_auditoria(auditoria)
        conjunto = [c for c in conjunto if c.get("id") != lid]
        if resumo:
            conjunto.append(resumo)
        if ja_feito:
            refeitos_hoje += 1
        else:
            feitos_hoje += 1
        print(f"OK {lid} -> {destino}")
    _gravar_json(estado_path, estado)
    print(f"shard {shard}: {feitos_hoje} página(s) nova(s) e "
          f"{refeitos_hoje} refeita(s) nesta corrida; "
          f"feitos={len(estado['feitos'])} "
          f"estacionados={len(estado['estacionados'])} "
          f"excluidos={len(estado['excluidos'])}")
    # B37: deriva do dicionário VISÍVEL no resumo da corrida
    print(f"visibilidade B37 shard {shard}: "
          f"rotulos_instalacao_nao_tratados={vis_instalacao} "
          f"picto_desconhecidos={vis_desconhecidos}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
