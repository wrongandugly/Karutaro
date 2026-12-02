#!/usr/bin/env python3
"""Escritor de HOTÉIS — o cadastro de hotéis nasce das OTAs.

A frota não tem cadastro de hotéis: este escritor COLHE a lista
de hospedagens das páginas de ranking de área do Jalan (fontes
configuradas na sua fila), pula o que já é lugar do backlog de
banhos/hospedagem (qualquer fatia) e o que está na sua lista de
bloqueio, e escreve as análises com a rubrica de hotel.

Arquivos só dele: analise/filas/hotel.json (config + colheita),
analise/estado/hotel.json, analise/paginas/hotel/,
analise/fatos/hotel/.
"""

import json
import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # analise/
sys.path.insert(0, str(BASE.parent))

from analise.motor import adapt_jalan, busca, leitura, processa  # noqa: E402
from analise.escritores.escritor import _gravar_json, _ler_json  # noqa: E402


def _ids_do_backlog():
    ids = set()
    for fatia in ("hoku", "chubu", "nishi"):
        fila = _ler_json(BASE / "filas" / f"{fatia}.json", {"lugares": []})
        for lugar in fila.get("lugares", []):
            if lugar.get("jalan_id"):
                ids.add(str(lugar["jalan_id"]))
    return ids


def _conjunto():
    """Resumos comparáveis dos hotéis já gravados — o campo de
    comparação da NOSSA LEITURA (posição/normas)."""
    out = []
    pasta = BASE / "fatos" / "hotel"
    if pasta.exists():
        for arq in sorted(pasta.glob("*.json")):
            resumo = leitura.resumo_de_auditoria(_ler_json(arq, {}))
            if resumo:
                out.append(resumo)
    return out


def main():
    lote = int(os.environ.get("ANALISTA_LOTE", "3"))
    refazer = os.environ.get("ANALISTA_REFAZER") == "1"
    cfg = _ler_json(BASE / "filas" / "hotel.json",
                    {"fontes": [], "bloquear_jalan_ids": [], "lugares": []})
    estado = _ler_json(BASE / "estado" / "hotel.json",
                       {"feitos": {}, "estacionados": {}, "excluidos": {}})
    # ---- colheita -------------------------------------------------
    bloquear = set(str(x) for x in cfg.get("bloquear_jalan_ids", []))
    bloquear |= _ids_do_backlog()
    conhecidos = {str(l.get("jalan_id")) for l in cfg.get("lugares", [])}
    for fonte in cfg.get("fontes", []):
        try:
            res = busca.buscar(fonte["url"])
        except busca.BuscaFalhou as e:
            print(f"COLHEITA FALHOU {fonte['nome']}: {e}")
            continue
        for item in adapt_jalan.parse_ranking(res["texto"]):
            jid = str(item["jalan_id"])
            if jid in bloquear:
                estado["excluidos"][f"jalan-{jid}"] = {
                    "motivo": "backlog de banhos ou lista de bloqueio",
                    "em": processa.HOJE}
                continue
            if jid in conhecidos:
                continue
            cfg.setdefault("lugares", []).append({
                "id": f"jalan-{jid}", "jalan_id": jid,
                "nome": item["nome"] or f"jalan {jid}",
                "nome_curto": (item["nome"] or "").split("　")[-1],
                "tipo": "hotel", "area": fonte["nome"],
                "banda_url": fonte["url"],
                "preco_colhido": item.get("preco_min_pessoa"),
            })
            conhecidos.add(jid)
    _gravar_json(BASE / "filas" / "hotel.json", cfg)
    # ---- escrita --------------------------------------------------
    estado_path = BASE / "estado" / "hotel.json"
    rankings, areas = {}, {}
    conjunto = _conjunto()
    feitos_hoje = 0
    refeitos_hoje = 0
    vis_instalacao = 0  # B37
    vis_desconhecidos = 0  # B37
    for lugar in cfg.get("lugares", []):
        lid = lugar["id"]
        ja_feito = lid in estado["feitos"]
        if ja_feito and not refazer:
            continue
        if not ja_feito and feitos_hoje >= lote:
            break
        try:
            auditoria, pagina = processa.processar(
                lugar, None, "hotel", rankings, areas, conjunto)
        except processa.LugarEstacionado as e:
            estado["estacionados"][lid] = {"motivo": str(e),
                                           "em": processa.HOJE}
            _gravar_json(estado_path, estado)  # B38: incremental
            print(f"ESTACIONADO {lid}: {e}")
            continue
        destino = BASE / "paginas" / "hotel" / f"{lid}.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina, encoding="utf-8")
        _gravar_json(BASE / "fatos" / "hotel" / f"{lid}.json", auditoria)
        estado["feitos"][lid] = {"em": processa.HOJE,
                                 "pagina": f"analise/paginas/hotel/{lid}.html"}
        estado["estacionados"].pop(lid, None)
        _gravar_json(estado_path, estado)  # B38: incremental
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
    print(f"hotel: {feitos_hoje} página(s) nova(s) e {refeitos_hoje} "
          f"refeita(s); colhidos={len(cfg.get('lugares', []))} "
          f"feitos={len(estado['feitos'])}")
    # B37: deriva do dicionário VISÍVEL no resumo da corrida
    print(f"visibilidade B37 hotel: "
          f"rotulos_instalacao_nao_tratados={vis_instalacao} "
          f"picto_desconhecidos={vis_desconhecidos}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
