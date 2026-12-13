#!/usr/bin/env python3
"""Camada de preco declarada Rakuten (novo, JP) x eBay (internacional).
Mercados nunca se misturam; preco estrangeiro nunca vira preco japones.
Sem chave neste ambiente = sombra registrada, nenhum numero inventado."""
import base64, json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
BASE = Path(__file__).resolve().parent
JST = timezone(timedelta(hours=9))
CONSULTAS = [
    {"alvo": "carta Blastoise AR 081/078", "rakuten": "カメックス AR 081/078", "ebay": "Blastoise AR 081/078 Japanese"},
    {"alvo": "carta Meowth ex SAR 114/080", "rakuten": "ニャースex SAR 114/080", "ebay": "Meowth ex SAR 114/080 Japanese"},
    {"alvo": "carro Honda N-ONE", "rakuten": "ホンダ N-ONE 中古車", "ebay": "Honda N-ONE"},
]

def http_json(url, headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "Karutaro/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode("utf-8", "replace"))

def parse_rakuten(d, alvo):
    out = []
    for i in d.get("Items", []):
        it = i.get("Item", {})
        if it.get("itemPrice"):
            out.append({"alvo": alvo, "fonte": "Rakuten", "mercado": "Japao, preco novo de loja",
                        "titulo": it.get("itemName", ""), "preco_jpy": it["itemPrice"], "url": it.get("itemUrl", "")})
    return out

def parse_ebay(d, alvo, taxa=None):
    out = []
    for it in d.get("itemSummaries", []):
        p = it.get("price") or {}
        item = {"alvo": alvo, "fonte": "eBay", "mercado": "internacional, nao e preco japones",
                "titulo": it.get("title", ""), "preco_original": p.get("value"), "moeda": p.get("currency"),
                "url": it.get("itemWebUrl", "")}
        if taxa and p.get("currency") == "USD" and p.get("value"):
            item["preco_jpy_convertido"] = int(float(p["value"]) * taxa)
            item["taxa_usd_jpy"] = taxa; item["taxa_fonte"] = "frankfurter/ECB no dia da coleta"
        out.append(item)
    return out

def coletar():
    itens, erros = [], {}
    appid = os.environ.get("RAKUTEN_APP_ID", "").strip()
    if appid:
        for c in CONSULTAS:
            try:
                url = "https://app.rakuten.co.jp/services/api/IchibaItem/Search/20170706?" + urllib.parse.urlencode(
                    {"applicationId": appid, "keyword": c["rakuten"], "hits": 5, "format": "json"})
                itens += parse_rakuten(http_json(url), c["alvo"])
            except Exception as e: erros["rakuten:" + c["alvo"]] = type(e).__name__
    eid, esec = os.environ.get("EBAY_CLIENT_ID", "").strip(), os.environ.get("EBAY_CLIENT_SECRET", "").strip()
    if eid and esec:
        try:
            cred = base64.b64encode(f"{eid}:{esec}".encode()).decode()
            tok = http_json("https://api.ebay.com/identity/v1/oauth2/token",
                            {"Authorization": "Basic " + cred, "Content-Type": "application/x-www-form-urlencoded"},
                            b"grant_type=client_credentials&scope=https%3A%2F%2Fapi.ebay.com%2Foauth%2Fapi_scope")["access_token"]
            taxa = None
            try: taxa = http_json("https://api.frankfurter.app/latest?from=USD&to=JPY")["rates"]["JPY"]
            except Exception: pass
            for c in CONSULTAS:
                url = "https://api.ebay.com/buy/browse/v1/item_summary/search?" + urllib.parse.urlencode({"q": c["ebay"], "limit": 5})
                itens += parse_ebay(http_json(url, {"Authorization": "Bearer " + tok, "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"}), c["alvo"], taxa)
        except Exception as e: erros["ebay"] = type(e).__name__
    estado = "real" if itens else ("sombra sem chave neste ambiente" if not (appid or eid) else "sem itens nesta corrida")
    return {"coletado_em": datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"), "estado": estado,
            "regra": "Rakuten novo JP separado de eBay internacional; nunca misturar mercados",
            "itens": itens, "erros": erros}

if __name__ == "__main__":
    d = coletar()
    (BASE / "precos-declarados.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("precos declarados:", len(d["itens"]), d["estado"])
