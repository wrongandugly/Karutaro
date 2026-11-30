#!/usr/bin/env python3
# coleta-estat.py — Karutaro: o SELO OFICIAL mensal da cesta (passo 8, camada 2).
# Fonte: e-Stat API (governo do Japao) — Indice de Precos ao Consumidor (CPI),
# 総務省統計局, statsCode 00200573. Grava indice-estat.json (uma linha por mes).
#
# PRECISA da chave ESTAT_APP_ID (GitHub Secret). Sem a chave: registra no log
# e sai sem tocar no caderno. Cadastro gratis, sem cartao, feito pelo Fabricio
# em api.e-stat.go.jp (a chave NUNCA passa pelo chat — vai direto pro cofre).
#
# ESTADO: endereco e formato PROVADOS sem chave em 2026-11-29 (a API respondeu
# STATUS 100 pedindo o appId). A leitura dos valores NAO foi provada — a
# primeira corrida com a chave e o teste de verdade. Nunca inventa numero:
# qualquer desencontro de formato vira falha registrada, nao chute.
import json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
BASE = "https://api.e-stat.go.jp/rest/3.0/app/json"
CAD = "indice-estat.json"
LOG = "coleta-estat.log"
CREDITO = ("このサービスは、政府統計総合窓口(e-Stat)のAPI機能を使用していますが、"
           "サービスの内容は国によって保証されたものではありません。")
ULTIMAS = {}  # path -> trecho da resposta bruta (depuracao; NUNCA contem a chave)


def agora():
    return datetime.now(JST)


def log(msg):
    line = "[%s] %s" % (agora().strftime("%Y-%m-%d %H:%M JST"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def api(path, params, appid):
    q = dict(params)
    q["appId"] = appid
    url = BASE + "/" + path + "?" + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers={"User-Agent": "Karutaro/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        bruto = r.read().decode("utf-8")
    ULTIMAS[path] = bruto[:6000]
    d = json.loads(bruto)
    for raiz in d.values():
        res = raiz.get("RESULT", {})
        if res.get("STATUS") not in (0, "0"):
            raise ValueError("e-Stat STATUS %s: %s" % (res.get("STATUS"),
                                                       res.get("ERROR_MSG")))
    return d


def acha_tabela_cpi(appid):
    """A tabela mais recente do CPI nacional com variacao anual do 総合."""
    d = api("getStatsList", {"lang": "J", "statsCode": "00200573",
                             "limit": 100}, appid)
    infos = (d.get("GET_STATS_LIST", {}).get("DATALIST_INF", {})
             .get("TABLE_INF", []))
    if isinstance(infos, dict):
        infos = [infos]
    candidatas = []
    for t in infos:
        titulo = str(t.get("TITLE", "")) + str(t.get("STAT_NAME", ""))
        if "前年同月比" in titulo and "総合" in titulo:
            candidatas.append(t)
    if not candidatas:
        # sem a tabela de variacao pronta: pega a mais recente do CPI nacional
        for t in infos:
            if "全国" in str(t.get("TITLE", "")):
                candidatas.append(t)
    if not candidatas:
        raise ValueError("nenhuma tabela do CPI encontrada (lista com %d)" % len(infos))
    candidatas.sort(key=lambda t: str(t.get("UPDATED_DATE", "")), reverse=True)
    return str(candidatas[0].get("@id"))


def le_cpi(appid, stats_data_id):
    d = api("getStatsData", {"lang": "J", "statsDataId": stats_data_id,
                             "limit": 100000}, appid)
    raiz = d.get("GET_STATS_DATA", {})
    stat = raiz.get("STATISTICAL_DATA", {})
    # mapa codigo->nome das classes (pra achar 総合 e 全国 pelo NOME, nao pelo chute)
    nomes = {}
    cinf = stat.get("CLASS_INF", {}).get("CLASS_OBJ", [])
    if isinstance(cinf, dict):
        cinf = [cinf]
    for obj in cinf:
        oid = obj.get("@id")
        classes = obj.get("CLASS", [])
        if isinstance(classes, dict):
            classes = [classes]
        for c in classes:
            nomes[(oid, c.get("@code"))] = c.get("@name", "")
    valores = stat.get("DATA_INF", {}).get("VALUE", [])
    if isinstance(valores, dict):
        valores = [valores]
    linhas = []
    for v in valores:
        rotulos = set()
        for oid_nome in nomes:
            pass
        for k, cod in v.items():
            if k.startswith("@cat") or k.startswith("@area"):
                oid = "cat" + k[4:] if k.startswith("@cat") else "area"
                nm = nomes.get((oid, cod))
                if nm:
                    rotulos.add(nm)
        tempo = v.get("@time", "")
        try:
            numero = float(v.get("$"))
        except (TypeError, ValueError):
            continue
        linhas.append({"tempo": tempo, "rotulos": rotulos, "valor": numero})
    # 総合 (e 全国 quando houver classe de area): o mes mais recente vence
    alvo = [l for l in linhas if "総合" in l["rotulos"]
            and (not any("全国" in x["rotulos"] or "東京都区部" in x["rotulos"]
                         for x in linhas) or "全国" in l["rotulos"])]
    if not alvo:
        raise ValueError("valor do 総合 nao encontrado (%d valores lidos)" % len(linhas))
    alvo.sort(key=lambda l: l["tempo"], reverse=True)
    top = alvo[0]
    return {"mes": top["tempo"], "cpi_total_yoy_pct": top["valor"]}


def main():
    appid = os.environ.get("ESTAT_APP_ID", "").strip()
    if not appid:
        log("sem a chave ESTAT_APP_ID — coleta do e-Stat pulada (caderno intocado)")
        return 0
    try:
        tabela = acha_tabela_cpi(appid)
        cpi = le_cpi(appid, tabela)
    except Exception as e:
        log("e-Stat FALHOU: %s" % e)
        try:
            with open("coleta-estat-debug.txt", "w", encoding="utf-8") as f:
                for pth, trecho in ULTIMAS.items():
                    f.write("=== %s ===\n%s\n" % (pth, trecho))
        except Exception:
            pass
        return 1
    entrada = {"mes": cpi["mes"], "cpi_total_yoy_pct": cpi["cpi_total_yoy_pct"],
               "coletado_em": agora().strftime("%Y-%m-%d %H:%M JST"),
               "fonte": "総務省統計局 消費者物価指数（全国・前年同月比） via e-Stat API",
               "credito": CREDITO, "tabela": tabela}
    caderno = []
    if os.path.exists(CAD):
        with open(CAD, encoding="utf-8") as f:
            caderno = json.load(f)
    if any(e.get("mes") == entrada["mes"] for e in caderno):
        log("mes %s ja registrado; nada a fazer" % entrada["mes"])
        return 0
    caderno.append(entrada)
    with open(CAD, "w", encoding="utf-8") as f:
        json.dump(caderno, f, ensure_ascii=False, indent=1)
    log("e-Stat: CPI %s = %s%% (ano a ano)" % (entrada["mes"], entrada["cpi_total_yoy_pct"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

