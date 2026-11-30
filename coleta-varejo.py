#!/usr/bin/env python3
# coleta-varejo.py — Karutaro: precos de varejo oficiais (e-Stat).
# Dataset: 小売物価統計調査 (総務省統計局) — preco MEDIO em ienes por
# item e cidade, mensal. Diferente do CPI (indice): aqui e preco.
#
# Modos (lidos de coleta-varejo-request.json):
#   "recon"  — varre o catalogo (getStatsList) e a meta das tabelas
#              candidatas; grava tudo em coleta-varejo-debug.txt.
#   "coleta" — extrai os precos da tabela escolhida p/ precos-varejo.json
#              (so depois da recon provar a forma; ver _coleta).
#
# Nunca inventa preco: desencontro de formato = falha registrada.
# A chave ESTAT_APP_ID nunca aparece em log/debug (so vai na URL da API).
import json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
BASE = "https://api.e-stat.go.jp/rest/3.0/app/json"
CAD = "precos-varejo.json"
LOG = "coleta-varejo.log"
REQ = "coleta-varejo-request.json"
CREDITO = ("このサービスは、政府統計総合窓口(e-Stat)のAPI機能を使用していますが、"
           "サービスの内容は国によって保証されたものではありません。")
ULTIMAS = {}
PALAVRAS = ("米", "卵", "乳", "ガソリン", "全国", "さいたま", "埼玉", "東京")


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
    ULTIMAS[path + ":" + str(params.get("statsDataId")
                             or params.get("searchWord")
                             or params.get("statsCode") or "")] = bruto[:6000]
    d = json.loads(bruto)
    for raiz in d.values():
        res = raiz.get("RESULT", {})
        if res.get("STATUS") not in (0, "0"):
            raise ValueError("e-Stat STATUS %s: %s" % (res.get("STATUS"),
                                                       res.get("ERROR_MSG")))
    return d


def _texto(x):
    if isinstance(x, dict):
        return str(x.get("$", ""))
    return str(x or "")


def _nome_limpo(n):
    return re.sub(r"^\d+\s+", "", str(n or ""))


def _classes(class_inf):
    saida = {}
    cinf = class_inf.get("CLASS_OBJ", [])
    if isinstance(cinf, dict):
        cinf = [cinf]
    for obj in cinf:
        classes = obj.get("CLASS", [])
        if isinstance(classes, dict):
            classes = [classes]
        saida[obj.get("@id")] = {
            "nome": obj.get("@name", ""),
            "itens": {c.get("@code"): _nome_limpo(c.get("@name", ""))
                      for c in classes}}
    return saida


def _grava_debug():
    try:
        with open("coleta-varejo-debug.txt", "w", encoding="utf-8") as f:
            for pth, trecho in ULTIMAS.items():
                f.write("=== %s ===\n%s\n" % (pth, trecho))
    except Exception:
        pass


def recon(appid):
    """Varredura do catalogo: acha as tabelas da pesquisa de varejo."""
    resumo = []
    for busca in ({"searchWord": "小売物価統計調査"},
                  {"searchWord": "小売物価"}):
        d = api("getStatsList", dict(busca, lang="J", limit=100), appid)
        infos = (d.get("GET_STATS_LIST", {}).get("DATALIST_INF", {})
                 .get("TABLE_INF", []))
        if isinstance(infos, dict):
            infos = [infos]
        for t in infos:
            resumo.append({
                "id": str(t.get("@id")),
                "statsCode": (t.get("STAT_NAME") or {}).get("@code"),
                "estatistica": _texto(t.get("STATISTICS_NAME")),
                "titulo": _texto(t.get("TITLE")),
                "atualizada": str(t.get("UPDATED_DATE", "")),
                "valores": t.get("OVERALL_TOTAL_NUMBER")})
    vistos = {}
    for r in resumo:
        vistos[r["id"]] = r
    resumo = sorted(vistos.values(),
                    key=lambda r: r["atualizada"], reverse=True)
    ULTIMAS["recon-resumo"] = json.dumps(resumo, ensure_ascii=False,
                                         indent=1)
    log("varejo recon: %d tabelas candidatas" % len(resumo))
    for r in resumo[:12]:
        log("varejo recon: %s | %s | %s | atualizada %s | %s valores"
            % (r["id"], r["statsCode"], r["titulo"][:60],
               r["atualizada"], r["valores"]))
    # meta das 3 tabelas atualizadas mais recentemente
    for r in resumo[:3]:
        try:
            meta = api("getMetaInfo",
                       {"lang": "J", "statsDataId": r["id"]}, appid)
        except Exception as e:
            log("varejo recon: meta de %s falhou: %s" % (r["id"], e))
            continue
        gmi = meta.get("GET_META_INFO", {})
        mclasses = _classes(gmi.get("METADATA_INF", {}).get("CLASS_INF", {})
                            or gmi.get("CLASS_INF", {}))
        desc = {}
        for oid, cls in mclasses.items():
            nomes = sorted(set(cls["itens"].values()))
            desc[oid] = {
                "nome": cls["nome"], "n": len(nomes),
                "com_palavras": [n for n in nomes
                                 if any(p in n for p in PALAVRAS)][:40],
                "primeiros": nomes[:15]}
        ULTIMAS["meta:" + r["id"]] = json.dumps(desc, ensure_ascii=False,
                                                indent=1)
        log("varejo recon: meta de %s: classes %s"
            % (r["id"], {k: v["n"] for k, v in desc.items()}))
    _grava_debug()
    return 0


def _coleta(appid, pedido):
    raise ValueError("modo coleta ainda nao implementado — recon primeiro")


def main():
    appid = os.environ.get("ESTAT_APP_ID", "").strip()
    if not appid:
        log("sem a chave ESTAT_APP_ID — coleta de varejo pulada")
        return 0
    pedido = {}
    if os.path.exists(REQ):
        with open(REQ, encoding="utf-8") as f:
            pedido = json.load(f)
    try:
        if pedido.get("modo") == "coleta":
            return _coleta(appid, pedido)
        return recon(appid)
    except Exception as e:
        log("varejo FALHOU: %s" % e)
        _grava_debug()
        return 1


if __name__ == "__main__":
    sys.exit(main())
