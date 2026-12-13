#!/usr/bin/env python3
"""Painel de chaves: ultimo uso, dado e destino. Nunca le valor de segredo."""
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
BASE = Path(__file__).resolve().parent
RAIZ = BASE.parent
JST = timezone(timedelta(hours=9))

def ler(p, padrao=None):
    try: return json.loads((RAIZ / p).read_text(encoding="utf-8"))
    except Exception: return padrao

def resumo_estat():
    cpi = ler("indice-estat.json", []) or []
    varejo = ler("precos-varejo.json", {}) or {}
    sombra = ler("chaves/estat-sombra.json", {}) or {}
    ult = cpi[-1] if cpi else {}
    return {"ultimo_uso": ult.get("coletado_em"), "dado": f"CPI {len(cpi)} linha(s); varejo {'sim' if varejo else 'sem arquivo'}; descoberta sombra {sombra.get('estado','nao rodada')}", "destino": "cesta, banco preco_datado, ferramentas de dinheiro, listas"}

def resumo_mlit():
    c = ler("coleta-casas.json", {}) or {}
    d = ler("chaves/mlit-destinos.json", {}) or {}
    return {"ultimo_uso": c.get("coletado_em"), "dado": f"{c.get('n_total','NAO DIZ')} transacoes {c.get('consulta',{}).get('municipio','')}; destinos {d.get('estado','nao gerados')}", "destino": "Quanto Vale casa, lista de bairros, ficha de bairro"}

def resumo_precos(fonte):
    p = ler("chaves/precos-declarados.json", {}) or {}
    itens = [i for i in p.get("itens", []) if i.get("fonte") == fonte]
    return {"ultimo_uso": p.get("coletado_em"), "dado": f"{len(itens)} item(ns) na camada declarada; estado {p.get('estado','nao rodada')}", "destino": "cartas, carro, Karutaro (mercado sempre rotulado)"}

def gerar():
    reg = ler("chaves/registro.json", {})
    resumos = {"estat": resumo_estat(), "mlit": resumo_mlit(), "rakuten": resumo_precos("Rakuten"), "ebay": resumo_precos("eBay")}
    fontes = []
    for f in reg.get("fontes", []):
        r = resumos.get(f["id"], {})
        fontes.append({**f, **r})
    painel = {"gerado_em": datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"), "regra": reg.get("regra"), "fontes": fontes}
    (BASE / "painel.json").write_text(json.dumps(painel, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    linhas = ["# Painel de chaves", "", f"Gerado em {painel['gerado_em']}. Valores de segredo nunca aparecem aqui.", ""]
    for f in fontes:
        linhas += [f"## {f['nome']}", f"- Segredos (so nomes): {', '.join(f['segredos'])}", f"- Licenca: {f['licenca']}", f"- Ultimo uso: {f.get('ultimo_uso') or 'NAO DIZ'}", f"- Dado: {f.get('dado')}", f"- Destino: {f.get('destino')}", f"- Estado: {f['estado']}", ""]
    (BASE / "PAINEL.md").write_text("\n".join(linhas), encoding="utf-8")
    return painel

if __name__ == "__main__":
    p = gerar(); print(f"painel: {len(p['fontes'])} fontes")
