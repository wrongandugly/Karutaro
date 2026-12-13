#!/usr/bin/env python3
"""Destinos MLIT a partir do caderno XIT001 ja coletado.
Transacao nao e preco de terra oficial; risco sem endpoint provado = NAO DIZ."""
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
BASE = Path(__file__).resolve().parent; RAIZ = BASE.parent
JST = timezone(timedelta(hours=9))

def gerar(caderno=None):
    c = caderno if caderno is not None else json.loads((RAIZ / "coleta-casas.json").read_text(encoding="utf-8"))
    bairros = [b for b in c.get("bairros_casas", []) if (b.get("n") or 0) >= 4]
    bairros.sort(key=lambda b: b.get("mediana") or 0, reverse=True)
    return {"gerado_em": datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"), "estado": "derivado do caderno XIT001",
            "fonte": c.get("fonte"), "credito_api": c.get("credito_api"), "coletado_em": c.get("coletado_em"),
            "municipio": c.get("consulta", {}).get("municipio"), "n_total": c.get("n_total"),
            "quanto_vale_casa": c.get("estatisticas", {}).get("casas_terreno_e_predio"),
            "lista_bairros_mediana_transacao": bairros,
            "rotulo": "mediana de transacao real, nao preco de terra oficial nem avaliacao",
            "risco_desastre": "NAO DIZ: endpoint nao provado nesta frente"}

if __name__ == "__main__":
    d = gerar()
    (BASE / "mlit-destinos.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("mlit destinos:", d["n_total"], "transacoes,", len(d["lista_bairros_mediana_transacao"]), "bairros")
