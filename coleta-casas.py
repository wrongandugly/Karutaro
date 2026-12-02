#!/usr/bin/env python3
# coleta-casas.py — Karutaro: a cacada oficial de CASAS (QUANTO VALE? · camada casa).
# Fonte OFICIAL com chave propria: MLIT — API XIT001 (transacoes imobiliarias).
#   GET https://www.reinfolib.mlit.go.jp/ex-api/external/XIT001
#   header: Ocp-Apim-Subscription-Key: <MLIT_API_KEY>  (segredo do repo, nunca impresso)
# Licenca PDL 1.0: uso comercial ok COM atribuicao — o JSON carrega a fonte e a
# frase fixa de credito da API. A chave NUNCA aparece em log nem no caderno.
# Caderno: coleta-casas.json (foto da consulta + estatisticas). Nunca inventa
# numero: ano que falhar entra com http != 200 e fica fora da conta.
import gzip, json, os, statistics, sys, unicodedata, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
API = "https://www.reinfolib.mlit.go.jp/ex-api/external/XIT001"
FONTE = "出典：国土交通省 不動産情報ライブラリ"
CREDITO_API = ("このサービスは、国土交通省不動産情報ライブラリのAPI機能を"
               "使用していますが、サービスの内容は国土交通省によって"
               "保証されたものではありません。")
CITY = "11206"          # 行田市 (Gyoda, Saitama)
MUNICIPIO = "行田市"
PRICE_CLASS = "01"      # 不動産取引価格情報のみ


def anos_consulta(hoje=None, n=3):
    """Os ultimos n anos ATE o ano corrente (B17: derivados do
    calendario — ano fixo congelava o caderno no passado)."""
    ano = (hoje or datetime.now(JST)).year
    return list(range(ano - n + 1, ano + 1))


ANOS = anos_consulta()
CAD = "coleta-casas.json"
LOG = "coleta-casas.log"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


def agora():
    return datetime.now(JST)


def log(msg):
    line = "[%s] %s" % (agora().strftime("%Y-%m-%d %H:%M JST"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def squash(s):
    return unicodedata.normalize("NFKC", s or "")


def chave():
    # Licao da frota (Cloudflare): cola de celular carrega espaco invisivel —
    # chave nao tem espaco por natureza, entao remove TODOS.
    return "".join(os.environ.get("MLIT_API_KEY", "").split())


def busca_ano(key, ano):
    """Uma chamada XIT001 (ano inteiro). Retorna (http, registros, detalhe)."""
    url = "%s?year=%d&city=%s&priceClassification=%s" % (API, ano, CITY, PRICE_CLASS)
    req = urllib.request.Request(url, headers={
        **UA, "Ocp-Apim-Subscription-Key": key, "Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            bruto = r.read()
            status = r.status
            enc = r.headers.get("Content-Encoding", "")
    except urllib.error.HTTPError as e:
        corpo = e.read()[:300].decode("utf-8", "replace")
        return e.code, [], corpo
    if enc == "gzip" or bruto[:2] == b"\x1f\x8b":
        bruto = gzip.decompress(bruto)
    dados = json.loads(bruto.decode("utf-8"))
    regs = dados.get("data") or []
    return status, regs, str(dados.get("status", ""))


def preco(reg):
    bruto = squash(reg.get("TradePrice")).replace(",", "")
    return int(bruto) if bruto.isdigit() else None


def stats(valores):
    if not valores:
        return {"n": 0, "mediana": None, "p25": None, "p75": None}
    valores = sorted(valores)
    p25 = p75 = None
    if len(valores) >= 2:
        q = statistics.quantiles(valores, n=4, method="inclusive")
        p25, p75 = round(q[0]), round(q[2])
    return {"n": len(valores), "mediana": round(statistics.median(valores)),
            "p25": p25, "p75": p75}


def main():
    key = chave()
    log("MLIT_API_KEY presente: %s" % bool(key))
    saida = {
        "fonte": FONTE,
        "credito_api": CREDITO_API,
        "coletado_em": agora().strftime("%Y-%m-%d"),
        "consulta": {"endpoint": "XIT001", "city": CITY, "municipio": MUNICIPIO,
                     "priceClassification": PRICE_CLASS, "anos": ANOS,
                     "http_por_ano": {}},
        "status": "erro",
    }
    anos = anos_consulta()
    saida["consulta"]["anos"] = anos
    if not key:
        # B17/B18: falha NUNCA sobrescreve o caderno bom
        log("ERRO: chave ausente — nada coletado; caderno intocado")
        return 1

    registros, fatal = [], None
    for ano in anos:
        http, regs, detalhe = busca_ano(key, ano)
        saida["consulta"]["http_por_ano"][str(ano)] = http
        log("ano %d: http %s, %d registros (%s)" % (ano, http, len(regs), detalhe[:60]))
        if http in (401, 403):
            fatal = ("autenticacao recusada (http %d) — chave errada ou ainda "
                     "nao ativada" % http)
            break
        if http != 200:
            # B17: ano falho = corrida falha, caderno INTOCADO
            # (antes o ano entrava como zero e o resto sobrescrevia)
            fatal = ("ano %d respondeu http %d — corrida abortada "
                     "sem tocar no caderno" % (ano, http))
            break
        registros.extend(regs)

    if fatal:
        log("ERRO: " + fatal)
        return 1
    if not registros:
        log("ERRO: zero registros; caderno intocado")
        return 1

    por_tipo, todas, casas = {}, [], []
    bairros = {}
    for reg in registros:
        tipo = squash(reg.get("Type"))
        por_tipo[tipo] = por_tipo.get(tipo, 0) + 1
        p = preco(reg)
        if p is None:
            continue
        todas.append(p)
        if "土地と建物" in tipo:  # casa = terreno + predio (a cesta do laudo)
            casas.append(p)
            b = squash(reg.get("DistrictName"))
            if b:
                bairros.setdefault(b, []).append(p)

    lista_bairros = []
    for nome, vals in bairros.items():
        if len(vals) >= 3:
            s = stats(vals)
            lista_bairros.append({"bairro": nome, "n": s["n"], "mediana": s["mediana"]})
    lista_bairros.sort(key=lambda x: -x["mediana"])

    saida.update({
        "status": "ok",
        "n_total": len(registros),
        "periodos": sorted({squash(r.get("Period")) for r in registros if r.get("Period")}),
        "por_tipo": por_tipo,
        "estatisticas": {"todas": stats(todas),
                         "casas_terreno_e_predio": stats(casas)},
        "bairros_casas": lista_bairros,
        "base_csv": {"n": 100, "mediana": 10000000, "p25": 4350000,
                     "p75": 23750000,
                     "nota": "camada anterior (CSV manual, 2026-11-28) — comparacao"},
    })
    with open(CAD, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=1)
    ec = saida["estatisticas"]["casas_terreno_e_predio"]
    log("OK: %d registros; casas (terreno+predio) n=%d mediana=%s" %
        (len(registros), ec["n"], ec["mediana"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
