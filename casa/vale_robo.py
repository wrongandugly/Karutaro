#!/usr/bin/env python3
"""Karutaro do QUANTO VALE?: caça comparáveis de carro (Yahoo Leilões + Jimoty,
fontes que a frota já caça; CarSensor/Goo-net proibidos nos termos, fora).
Extrai ano/km do título por regra; sem ano+km+preço, descarta. Grava base em
casa/vale-dados.json; a página calcula a curva no aparelho.
Uso: python3 casa/vale_robo.py [modelo...]  (sem args: fila popular)
"""
import json, os, re, sys, time, urllib.parse, urllib.request, datetime
from html import unescape
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS = os.path.join(RAIZ, "casa", "vale-dados.json")
FILA = ["Mazda CX-5","Honda N-BOX","Toyota Prius","Toyota Aqua","Honda Fit",
        "Nissan Note","Nissan Serena","Honda N-ONE","Suzuki Wagon R",
        "Toyota Corolla","Honda Vezel","Nissan Dayz","Daihatsu Tanto",
        "Toyota Sienta","Honda Freed","Subaru Forester"]
LIXO = re.compile(r"部品|パーツ|タイヤ|ホイール|マフラー|バンパー|シート|ドア|ミラー|ライト|エンジン単体|カタログ|ミニカー|プラモデル|鍵|キー|取扱説明書")
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 Againdex"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8","replace")
def ano_km(titulo):
    m = re.search(r"(20[0-2]\d|199\d)\s*年", titulo) or re.search(r"\b(20[0-2]\d)\b", titulo)
    ano = int(m.group(1)) if m else None
    if ano is None:
        m = re.search(r"平成\s*(\d{1,2})\s*年", titulo)
        if m: ano = 1988 + int(m.group(1))
        else:
            m = re.search(r"令和\s*(\d{1,2})\s*年", titulo)
            if m: ano = 2018 + int(m.group(1))
    km = None
    m = re.search(r"([\d,]+)\s*万\s*km", titulo, re.I)
    if m: km = int(float(m.group(1).replace(",",""))*10000)
    else:
        m = re.search(r"([\d,]{4,})\s*km", titulo, re.I)
        if m: km = int(m.group(1).replace(",",""))
    return ano, km
def yahoo(q):
    html = fetch("https://auctions.yahoo.co.jp/search/search?p="+urllib.parse.quote(q+" 車 車検"))
    m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html, re.S)
    if not m: return []
    achados = []
    def walk(o):
        if isinstance(o, dict):
            if "auctionId" in o and "title" in o: achados.append(o)
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(json.loads(m.group(1)))
    return [{"titulo":unescape(i.get("title") or "").strip(),
             "preco":int(i["price"]) if isinstance(i.get("price"),(int,float)) else None,
             "url":f"https://auctions.yahoo.co.jp/jp/auction/{i['auctionId']}",
             "fonte":"Yahoo! Auctions"} for i in achados]
def jimoty(q):
    kw = q.split()[-1]
    try: html = fetch("https://jmty.jp/all/sale-kw-"+urllib.parse.quote(kw))
    except Exception: return []
    itens = []
    for b in re.split(r"p-articles-list-item", html)[1:]:
        m = re.search(r'href="(https://jmty\.jp/[a-z]+/sale-[a-z-]+/article-[a-z0-9]+)"', b)
        tm = re.search(r'p-item-title["\']>\s*<a[^>]*>(.*?)</a>', b, re.S)
        pm = re.search(r'p-item-most-important["\']>\s*<b>([\d,]+)円</b>', b)
        if m and tm:
            itens.append({"titulo":unescape(re.sub(r"<[^>]+>","",tm.group(1))).strip(),
                "preco":int(pm.group(1).replace(",","")) if pm else None,
                "url":m.group(1),"fonte":"Jimoty"})
    return itens
def cacar(modelo, ja=""):
    hoje = datetime.date.today().isoformat()
    brutos = []
    for busca in filter(None, [ja, modelo]):
        try: brutos += yahoo(busca)
        except Exception as e: print("yahoo falhou", busca, e)
        time.sleep(4)
    try: brutos += jimoty(modelo)
    except Exception as e: print("jimoty falhou", e)
    token = modelo.split()[-1].lower()
    out, vistos = [], set()
    for i in brutos:
        t = i["titulo"]
        if i["url"] in vistos or LIXO.search(t): continue
        if token not in t.lower() and (not ja or ja.split("・")[-1] not in t): continue
        ano, km = ano_km(t)
        if not ano or not i["preco"] or not (30000 <= i["preco"] <= 30000000): continue
        if km is not None and km > 400000: continue
        vistos.add(i["url"])
        out.append({"ano":ano,"km":km,"preco":i["preco"],"fonte":i["fonte"],
                    "url":i["url"],"titulo":t[:120],"lido_em":hoje})
    return out
def main():
    dados = json.load(open(DADOS,encoding="utf-8")) if os.path.exists(DADOS) else {"modelos":{}}
    catalogo = {f"{m} {mo}": ja for m,mo,ja in
                json.load(open(os.path.join(RAIZ,"casa","vale-catalogo.json"),encoding="utf-8"))["itens"]}
    fila = sys.argv[1:] or FILA
    for modelo in fila:
        comps = cacar(modelo, catalogo.get(modelo,""))
        entrada = dados["modelos"].setdefault(modelo, {"comparaveis":[]})
        urls = {c["url"] for c in entrada["comparaveis"]}
        novos = [c for c in comps if c["url"] not in urls]
        entrada["comparaveis"] = (entrada["comparaveis"] + novos)[-200:]
        entrada["ultima_caca"] = datetime.date.today().isoformat()
        print(modelo, "comparáveis:", len(entrada["comparaveis"]), "(novos", len(novos),")")
        time.sleep(4)
    json.dump(dados, open(DADOS,"w",encoding="utf-8"), ensure_ascii=False, separators=(",",":"))
if __name__ == "__main__": main()
