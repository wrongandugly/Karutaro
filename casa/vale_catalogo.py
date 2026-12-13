#!/usr/bin/env python3
"""Catálogo enxuto marca/modelo japonês p/ sugestão do QUANTO VALE?
Fonte: Wikidata (CC0), consulta SPARQL. Robô roda mensal; página só lê o JSON.
Uso: python3 casa/vale_catalogo.py
"""
import json, os, re, urllib.parse, urllib.request, datetime
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "casa", "vale-catalogo.json")
Q = """SELECT ?modelLabel ?makerLabel ?ja WHERE {
 ?maker wdt:P17 wd:Q17; wdt:P31/wdt:P279* wd:Q786820.
 ?model wdt:P176 ?maker; wdt:P31/wdt:P279* wd:Q3231690.
 OPTIONAL{?model rdfs:label ?ja FILTER(LANG(?ja)="ja")}
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
} LIMIT 3000"""
LIMPA_MARCA = {"Suzuki Motor Corporation":"Suzuki","Mitsubishi Motors":"Mitsubishi",
 "Honda Motor Company":"Honda","Toyota Motor Corporation":"Toyota",
 "Nissan Motor Company":"Nissan","Mazda Motor Corporation":"Mazda",
 "Subaru Corporation":"Subaru","Daihatsu Motor Company":"Daihatsu",
 "Isuzu Motors":"Isuzu","Hino Motors":"Hino","Mitsubishi Fuso Truck and Bus Corporation":"Mitsubishi Fuso"}
def main():
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query":Q,"format":"json"})
    req = urllib.request.Request(url, headers={"User-Agent":"Againdex vale-catalogo/1.0"})
    d = json.load(urllib.request.urlopen(req, timeout=90))
    vistos, itens = set(), []
    for r in d["results"]["bindings"]:
        nome = r["modelLabel"]["value"].strip()
        marca = LIMPA_MARCA.get(r["makerLabel"]["value"].strip(), r["makerLabel"]["value"].strip())
        ja = (r.get("ja") or {}).get("value","").strip()
        if not nome or re.match(r"^Q\d+$", nome): continue
        modelo = nome[len(marca)+1:] if nome.lower().startswith(marca.lower()+" ") else nome
        chave = (marca.lower(), modelo.lower())
        if chave in vistos: continue
        vistos.add(chave)
        itens.append([marca, modelo, ja])
    itens.sort(key=lambda x:(x[0], x[1]))
    json.dump({"fonte":"Wikidata (CC0)","lido_em":datetime.date.today().isoformat(),
               "itens":itens}, open(SAIDA,"w",encoding="utf-8"), ensure_ascii=False, separators=(",",":"))
    print(len(itens), "modelos ->", SAIDA)
if __name__ == "__main__": main()
