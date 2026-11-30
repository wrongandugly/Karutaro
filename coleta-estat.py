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
#
# FORMA REAL (provada com chave em 2026-11-30, via coleta-estat-debug.txt):
# o statsCode 00200573 tem SO 5 tabelas — as edicoes por ano-base do banco
# (2005/2010/2015/2020/2025). TITLE/STAT_NAME sao OBJETOS {"$": nome}, nao
# strings. A tabela vigente e a de MAIOR ano-base. A variacao ano a ano vem
# da classe de variacao (表章事項) quando ela existe; senao, e calculada dos
# indices oficiais do mesmo mes em anos seguidos (nunca chutada).
import json, os, re, sys, urllib.parse, urllib.request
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


def _texto(x):
    """TITLE/STAT_NAME da API sao objetos {"$": nome}; aceita string tambem."""
    if isinstance(x, dict):
        return str(x.get("$", ""))
    return str(x or "")


def _ano_base(t):
    s = _texto(t.get("STATISTICS_NAME")) + _texto(t.get("TITLE"))
    m = re.search(r"平成(\d+)年基準", s)
    if m:
        return 1988 + int(m.group(1))
    m = re.search(r"令和(\d+)年基準", s)
    if m:
        return 2018 + int(m.group(1))
    m = re.search(r"(\d{4})年基準", s)
    if m:
        return int(m.group(1))
    return 0


def acha_tabela_cpi(appid):
    """A tabela vigente do CPI: a edicao de MAIOR ano-base das 5 do banco."""
    d = api("getStatsList", {"lang": "J", "statsCode": "00200573",
                             "limit": 100}, appid)
    infos = (d.get("GET_STATS_LIST", {}).get("DATALIST_INF", {})
             .get("TABLE_INF", []))
    if isinstance(infos, dict):
        infos = [infos]
    if not infos:
        raise ValueError("lista de tabelas do CPI vazia")
    infos.sort(key=lambda t: (_ano_base(t), str(t.get("UPDATED_DATE", ""))),
               reverse=True)
    return str(infos[0].get("@id"))


def _nome_limpo(n):
    """Na base 2025 os nomes vem prefixados do codigo ("0001 総合")."""
    return re.sub(r"^\d+\s+", "", str(n or ""))


def _classes(class_inf):
    """{oid: {codigo: nome}} a partir de um CLASS_INF."""
    saida = {}
    cinf = class_inf.get("CLASS_OBJ", [])
    if isinstance(cinf, dict):
        cinf = [cinf]
    for obj in cinf:
        classes = obj.get("CLASS", [])
        if isinstance(classes, dict):
            classes = [classes]
        saida[obj.get("@id")] = {c.get("@code"): _nome_limpo(c.get("@name", ""))
                                 for c in classes}
    return saida


def _param(oid):
    return "cd" + oid[:1].upper() + oid[1:]


def _ym(nome_tempo):
    m = re.match(r"(\d{4})年(\d{1,2})月", str(nome_tempo or ""))
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)))


def le_cpi(appid, stats_data_id):
    # 1) meta primeiro: os codigos de 全国/総合 (e da variacao, se houver
    #    classe 表章事項) vem dos NOMES das classes, nunca do chute — e o
    #    pedido de dados ja vai filtrado (a tabela crua tem 13M de valores).
    meta = api("getMetaInfo", {"lang": "J", "statsDataId": stats_data_id},
               appid)
    gmi = meta.get("GET_META_INFO", {})
    # a meta embrulha as classes em METADATA_INF (provado no debug de
    # 2026-11-30); sem o embrulho, o mapa de classes vinha vazio
    mclasses = _classes(gmi.get("METADATA_INF", {}).get("CLASS_INF", {})
                        or gmi.get("CLASS_INF", {}))

    def acha(nome, pular=()):
        """(oid, codigo) da classe que tem um item com esse NOME exato."""
        for oid, mapa in mclasses.items():
            if oid in pular:
                continue
            for c, n in mapa.items():
                if n == nome:
                    return oid, c
        return None, None

    area_oid, area_cod = acha("全国")
    item_oid = item_cod = None
    for oid, mapa in mclasses.items():
        if oid in (area_oid, "time"):
            continue
        nomes_cls = set(mapa.values())
        if "総合" in nomes_cls and "食料" in nomes_cls:
            item_oid = oid
            item_cod = next(c for c, n in mapa.items() if n == "総合")
            break
    if item_oid is None:
        item_oid, item_cod = acha("総合", pular=(area_oid, "time"))
    hyo_oid, hyo_cod = acha("前年同月比", pular=(area_oid, "time", item_oid))
    if area_cod is None or item_cod is None:
        raise ValueError("classes 全国/総合 nao achadas na meta da tabela")
    params = {"lang": "J", "statsDataId": stats_data_id, "limit": 100000,
              _param(area_oid): area_cod, _param(item_oid): item_cod}
    if hyo_oid:
        params[_param(hyo_oid)] = hyo_cod
    d = api("getStatsData", params, appid)
    stat = d.get("GET_STATS_DATA", {}).get("STATISTICAL_DATA", {})
    classes = _classes(stat.get("CLASS_INF", {})) or mclasses
    nomes = {(oid, cod): nome for oid, mapa in classes.items()
             for cod, nome in mapa.items()}
    valores = stat.get("DATA_INF", {}).get("VALUE", [])
    if isinstance(valores, dict):
        valores = [valores]
    linhas = []
    for v in valores:
        rotulos = set()
        for k, cod in v.items():
            if k.startswith("@") and k != "@time":
                nm = nomes.get((k[1:], cod))
                if nm:
                    rotulos.add(nm)
        tempo = v.get("@time", "")
        try:
            numero = float(v.get("$"))
        except (TypeError, ValueError):
            continue
        linhas.append({"tempo": tempo, "rotulos": rotulos, "valor": numero,
                       "ym": _ym(nomes.get(("time", tempo)))})
    alvo = [l for l in linhas if "総合" in l["rotulos"]
            and "全国" in l["rotulos"]]
    if not alvo:
        raise ValueError("valor do 総合/全国 nao encontrado (%d valores lidos)"
                         % len(linhas))
    if hyo_oid:
        # a variacao oficial ja veio filtrada pela classe 表章事項
        alvo.sort(key=lambda l: (l["ym"] or (0, 0), l["tempo"]), reverse=True)
        top = alvo[0]
        return {"mes": top["tempo"], "cpi_total_yoy_pct": top["valor"]}
    # tabela so de indices: a variacao ano a ano sai dos indices oficiais
    # do mesmo mes em anos seguidos (derivacao registrada, nunca chute)
    por_mes = {}
    for l in alvo:
        if l["ym"]:
            por_mes[l["ym"]] = l
    if not por_mes:
        raise ValueError("tempos mensais nao reconhecidos")
    ult = max(por_mes)
    ant = (ult[0] - 1, ult[1])
    if ant not in por_mes:
        raise ValueError("sem o mesmo mes do ano anterior p/ a variacao")
    yoy = round((por_mes[ult]["valor"] / por_mes[ant]["valor"] - 1) * 100, 1)
    log("e-Stat: sem classe de variacao; YoY calculado dos indices oficiais "
        "%s e %s" % (por_mes[ult]["tempo"], por_mes[ant]["tempo"]))
    return {"mes": por_mes[ult]["tempo"], "cpi_total_yoy_pct": yoy}


def main():
    appid = os.environ.get("ESTAT_APP_ID", "").strip()
    if not appid:
        log("sem a chave ESTAT_APP_ID — coleta do e-Stat pulada (caderno intocado)")
        return 0
    try:
        tabela = acha_tabela_cpi(appid)
        cpi = le_cpi(appid, tabela)
        if abs(cpi["cpi_total_yoy_pct"]) > 20:
            raise ValueError("variacao fora da faixa (%s) — nao gravo"
                             % cpi["cpi_total_yoy_pct"])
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

