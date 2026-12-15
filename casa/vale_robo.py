#!/usr/bin/env python3
"""Karutaro do QUANTO VALE?: caça comparáveis de carro (Yahoo Leilões + Jimoty,
fontes que a frota já caça; CarSensor/Goo-net proibidos nos termos, fora).
Extrai ano/km do título por regra; sem ano+km+preço, descarta. Grava base em
casa/vale-dados.json; a página calcula a curva no aparelho.
Uso: python3 casa/vale_robo.py [modelo...]  (sem args: fila popular)
"""
import json, os, re, sys, time, unicodedata, urllib.parse, urllib.request, datetime
from html import unescape
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS = os.path.join(RAIZ, "casa", "vale-dados.json")
FILA = ["Mazda CX-5","Honda N-BOX","Toyota Prius","Toyota Aqua","Honda Fit",
        "Nissan Note","Nissan Serena","Honda N-ONE","Suzuki Wagon R",
        "Toyota Corolla","Honda Vezel","Nissan Dayz","Daihatsu Tanto",
        "Toyota Sienta","Honda Freed","Subaru Forester"]
# Nome japones dos modelos da fila: sem isto Prius/Corolla cacam 0
# (token ingles nao aparece no titulo japones e nao ha entrada exata no catalogo).
JA = {"Mazda CX-5":"マツダ・CX-5","Honda N-BOX":"ホンダ・N BOX",
      "Toyota Prius":"トヨタ・プリウス","Toyota Aqua":"トヨタ・アクア",
      "Honda Fit":"ホンダ・フィット","Nissan Note":"日産・ノート",
      "Nissan Serena":"日産・セレナ","Honda N-ONE":"ホンダ・N-ONE",
      "Suzuki Wagon R":"スズキ・ワゴンR","Toyota Corolla":"トヨタ・カローラ",
      "Honda Vezel":"ホンダ・ヴェゼル","Nissan Dayz":"日産・デイズ",
      "Daihatsu Tanto":"ダイハツ・タント","Toyota Sienta":"トヨタ・シエンタ",
      "Honda Freed":"ホンダ・フリード","Subaru Forester":"スバル・フォレスター"}
# Peca/eletrodomestico que escapava: amortecedor (ショック), escapamento
# Kakimoto GT box (sem a palavra マフラー), maquina de lavar AQUA (洗濯機).
LIXO = re.compile(r"部品|パーツ|タイヤ|ホイール|マフラー|バンパー|シート|ドア|ミラー|ライト|エンジン単体|カタログ|ミニカー|プラモデル|鍵|キー|取扱説明書|ショック|サスペンション|車高調|GT\s*box|柿本|エキゾースト|洗濯機|冷蔵庫|電子レンジ|掃除機|車用")
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 Againdex"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8","replace")
def ano_km(titulo):
    t = unicodedata.normalize("NFKC", titulo)  # digitos fullwidth viram ASCII
    # Shaken e validade, nao ano do carro: remove o trecho antes de ler o ano.
    # So quando era/numero vem logo apos 車検 (車検付き/車検整備付 + ano real fica).
    t2 = re.sub(r"車検[\s\*★:：]*(令和|平成)\s*\d{1,2}\s*年(\d{1,2}\s*月)?(まで|迄)?", " ", t)
    t2 = re.sub(r"車検[\s\*★:：]*20\d{2}\s*年(\d{1,2}\s*月)?(まで|迄)?", " ", t2)
    t2 = re.sub(r"車検[\s\*★:：]*\d{1,2}\s*年\d{1,2}\s*月(まで|迄)?", " ", t2)
    t2 = re.sub(r"車検\s*R\s*\d{1,2}(年\d{1,2}月)?", " ", t2)
    t2 = re.sub(r"車検満了日\s*(令和|平成)?\s*\d{1,2}\s*年\d{1,2}\s*月\d{1,2}\s*日", " ", t2)
    t2 = re.sub(r"車検取りたて(令和|平成)\s*\d{1,2}\s*年(\d{1,2}\s*月)?(まで|迄)?", " ", t2)
    ano = None
    m = re.search(r"(20[0-2]\d|199\d)\s*年", t2) or re.search(r"\b(20[0-2]\d)\b", t2)
    if m: ano = int(m.group(1))
    if ano is None:
        m = re.search(r"平成\s*(\d{1,2})\s*年", t2)
        if m: ano = 1988 + int(m.group(1))
    if ano is None:
        m = re.search(r"令和\s*(\d{1,2})\s*年", t2)
        if m: ano = 2018 + int(m.group(1))
    if ano is None:  # H25年式 / R5年式
        m = re.search(r"\bH\s*(\d{1,2})\s*年", t2)
        if m: ano = 1988 + int(m.group(1))
    if ano is None:
        m = re.search(r"\bR\s*(\d{1,2})\s*年", t2)
        if m and int(m.group(1)) <= 8: ano = 2018 + int(m.group(1))
    if ano is None:  # 27年式 / 30年 = Heisei abreviado (>=9 nao e Reiwa hoje)
        m = re.search(r"(?<!\d)(\d{2})\s*年式", t2)
        if m and 9 <= int(m.group(1)) <= 31: ano = 1988 + int(m.group(1))
    if ano is None:
        m = re.search(r"(?<!\d)([12]\d|30|31)\s*年(?![\d月])", t2)
        if m and int(m.group(1)) >= 9: ano = 1988 + int(m.group(1))
    if ano is not None and not (1990 <= ano <= datetime.date.today().year):
        ano = None  # ano futuro = era shaken ou leitura errada; NAO DIZ
    km = None
    # 8.7万km / 7.3万キロ (decimal! o regex antigo lia so o digito apos o ponto)
    m = re.search(r"([\d]+(?:\.\d+)?)\s*万\s*(?:km|キロ|㌔)", t, re.I)
    if m: km = int(float(m.group(1))*10000)
    if km is None:  # 9.8Mキロ = 98.000 km (giria de loja)
        m = re.search(r"([\d]+(?:\.\d+)?)\s*M\s*キロ", t)
        if m: km = int(float(m.group(1))*10000)
    if km is None:
        m = re.search(r"([\d,]{4,})\s*(?:km|キロ|㌔)", t, re.I)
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
        if i["url"] in vistos or LIXO.search(unicodedata.normalize("NFKC", t)): continue
        if token not in t.lower() and (not ja or ja.split("・")[-1] not in t): continue
        ano, km = ano_km(t)
        if not ano or not i["preco"] or not (30000 <= i["preco"] <= 30000000): continue
        if km is not None and km > 400000: continue
        vistos.add(i["url"])
        out.append({"ano":ano,"km":km,"preco":i["preco"],"fonte":i["fonte"],
                    "url":i["url"],"titulo":t[:120],"lido_em":hoje})
    return out
def limpar(dados):
    """Rele a base gravada com as regras atuais: peca sai, ano de shaken sai
    ou corrige, km decimal corrige. Sem ano confiavel, comparavel sai
    (NAO DIZ em vez de chutar). Retorna (antes, depois)."""
    antes = depois = 0
    for entrada in dados.get("modelos", {}).values():
        limpos = []
        for c in entrada.get("comparaveis") or []:
            antes += 1
            if LIXO.search(unicodedata.normalize("NFKC", c.get("titulo",""))): continue
            ano, km = ano_km(c.get("titulo",""))
            if not ano: continue
            limpos.append({**c, "ano":ano, "km":km})
        entrada["comparaveis"] = limpos
        depois += len(limpos)
    return antes, depois
def main():
    dados = json.load(open(DADOS,encoding="utf-8")) if os.path.exists(DADOS) else {"modelos":{}}
    a, d = limpar(dados)
    print("limpeza da base:", a, "->", d, "comparaveis")
    catalogo = {f"{m} {mo}": ja for m,mo,ja in
                json.load(open(os.path.join(RAIZ,"casa","vale-catalogo.json"),encoding="utf-8"))["itens"]}
    fila = sys.argv[1:] or FILA
    for modelo in fila:
        comps = cacar(modelo, catalogo.get(modelo) or JA.get(modelo,""))
        entrada = dados["modelos"].setdefault(modelo, {"comparaveis":[]})
        urls = {c["url"] for c in entrada["comparaveis"]}
        novos = [c for c in comps if c["url"] not in urls]
        entrada["comparaveis"] = (entrada["comparaveis"] + novos)[-200:]
        entrada["ultima_caca"] = datetime.date.today().isoformat()
        print(modelo, "comparáveis:", len(entrada["comparaveis"]), "(novos", len(novos),")")
        time.sleep(4)
    json.dump(dados, open(DADOS,"w",encoding="utf-8"), ensure_ascii=False, separators=(",",":"))
if __name__ == "__main__": main()
