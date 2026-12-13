#!/usr/bin/env python3
"""Descoberta e-Stat em sombra: salario, emprego e preco por cidade.
So registra tabelas candidatas da API oficial; nenhum numero vira fato
ate a tabela exata ser identificada e provada. Chave nunca em log/arquivo."""
import json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
BASE = Path(__file__).resolve().parent
JST = timezone(timedelta(hours=9))
API = "https://api.e-stat.go.jp/rest/3.0/app/json/getStatsList"
TEMAS = {"salario": "賃金構造基本統計調査", "emprego": "労働力調査", "preco_cidade": "小売物価統計調査"}

def tabelas_da_resposta(d):
    """Extrai candidatas da forma getStatsList; forma estranha = lista vazia."""
    try:
        infos = d["GET_STATS_LIST"]["DATALIST_INF"]["TABLE_INF"]
    except Exception:
        return []
    if isinstance(infos, dict): infos = [infos]
    out = []
    for t in infos:
        titulo = t.get("TITLE")
        if isinstance(titulo, dict): titulo = titulo.get("$", "")
        stat = t.get("STAT_NAME")
        if isinstance(stat, dict): stat = stat.get("$", "")
        out.append({"id": t.get("@id"), "titulo": titulo, "estatistica": stat,
                    "orgao": (t.get("GOV_ORG") or {}).get("$") if isinstance(t.get("GOV_ORG"), dict) else t.get("GOV_ORG"),
                    "ciclo": t.get("CYCLE"), "atualizado": t.get("UPDATED_DATE")})
    return [t for t in out if t["id"] and t["titulo"]]

def buscar(tema, palavra, appid):
    q = urllib.parse.urlencode({"appId": appid, "searchWord": palavra, "limit": 20})
    req = urllib.request.Request(API + "?" + q, headers={"User-Agent": "Karutaro/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return tabelas_da_resposta(json.loads(r.read().decode("utf-8")))

def main():
    appid = os.environ.get("ESTAT_APP_ID", "").strip()
    saida = {"coletado_em": datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"),
             "fonte": "e-Stat API getStatsList", "estado": "sombra",
             "regra": "candidata nao e fato; promover so com tabela exata provada", "temas": {}}
    if not appid:
        saida["estado"] = "sem chave neste ambiente"; saida["temas"] = {k: [] for k in TEMAS}
    else:
        for tema, palavra in TEMAS.items():
            try: saida["temas"][tema] = buscar(tema, palavra, appid)
            except Exception as e: saida["temas"][tema] = []; saida.setdefault("erros", {})[tema] = type(e).__name__
    (BASE / "estat-sombra.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("estat sombra:", {k: len(v) for k, v in saida["temas"].items()}, saida["estado"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
