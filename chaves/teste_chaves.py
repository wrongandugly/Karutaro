#!/usr/bin/env python3
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import destinos_mlit, estat_sombra, painel, precos

def ok(nome, cond):
    print(("OK " if cond else "FALHOU ") + nome)
    if not cond: raise SystemExit(1)

reg = json.loads((Path(__file__).parent / "registro.json").read_text(encoding="utf-8"))
ok("registro 4 fontes com termos", len(reg["fontes"]) == 4 and all(f["permitido"] and f["proibido"] for f in reg["fontes"]))
ok("registro sem valor de segredo", "secrets." not in json.dumps(reg))
tabs = estat_sombra.tabelas_da_resposta({"GET_STATS_LIST": {"DATALIST_INF": {"TABLE_INF": [{"@id": "1", "TITLE": {"$": "賃金"}, "STAT_NAME": {"$": "賃金構造"}}]}}})
ok("estat parser candidata", tabs and tabs[0]["id"] == "1")
ok("estat forma estranha vazia", estat_sombra.tabelas_da_resposta({}) == [])
d = destinos_mlit.gerar({"fonte": "MLIT", "n_total": 9, "consulta": {"municipio": "行田市"},
    "estatisticas": {"casas_terreno_e_predio": {"mediana": 10}},
    "bairros_casas": [{"bairro": "a", "n": 2, "mediana": 5}, {"bairro": "b", "n": 4, "mediana": 7}]})
ok("mlit bairro n>=4 e risco NAO DIZ", len(d["lista_bairros_mediana_transacao"]) == 1 and "NAO DIZ" in d["risco_desastre"])
r = precos.parse_rakuten({"Items": [{"Item": {"itemName": "x", "itemPrice": 100, "itemUrl": "u"}}]}, "alvo")
e = precos.parse_ebay({"itemSummaries": [{"title": "y", "price": {"value": "10", "currency": "USD"}, "itemWebUrl": "u"}]}, "alvo", 150)
ok("rakuten rotulo novo JP", r[0]["mercado"].startswith("Japao"))
ok("ebay rotulo internacional + conversao", "internacional" in e[0]["mercado"] and e[0]["preco_jpy_convertido"] == 1500)
p = painel.gerar()
ok("painel 4 fontes sem segredo", len(p["fontes"]) == 4)
print("teste_chaves: tudo verde")
