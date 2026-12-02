#!/usr/bin/env python3
# coleta-varejo.py — Karutaro: precos de varejo oficiais (e-Stat).
# Dataset: 小売物価統計調査 (総務省統計局, statsCode 00200571) — preco
# MEDIO em ienes por item e cidade, mensal. Diferente do CPI (indice):
# aqui e preco de verdade.
#
# RECON (provada em 2026-11-30, corrida 46433424088): o catalogo tem 10
# tabelas; a util e a 0003421913 "主要品目の都市別小売価格" (mensal,
# atualizada todo mes): tab=価格, cat01=種別(価格), cat02=銘柄 (870
# itens, nomes verbatim — うるち米(単一原料米,...), ガソリン, ...),
# area=95 cidades (inclui さいたま市; NAO tem 全国 — e so cidade),
# time=mensal. A tabela irma 0003449369 e de precos uniformes nacionais
# (tabaco, NHK) — nao serve p/ cesta.
#
# Modos (lidos de coleta-varejo-request.json):
#   "recon"  — varre o catalogo e a meta; grava coleta-varejo-debug.txt.
#   "coleta" — extrai os precos do mes mais recente p/ precos-varejo.json.
#
# Nunca inventa preco: item fora da faixa de sanidade e RECUSADO em voz
# alta (log) e fica fora da linha; os demais itens entram. Nome de item
# ambiguo = item pulado com os candidatos registrados no debug.
# A chave ESTAT_APP_ID nunca aparece em log/debug (so vai na URL da API).
#
# EXPANSAO 2026-11-30 (comparador de cidades): a entrada do mes ganha o
# campo "cidades" — os MESMOS 5 itens resolvidos da manchete, no mesmo
# mes, em TODAS as areas (cidades) da tabela (~95). Estrutura:
# {nome oficial da area: {nome verbatim do item: preco}}. So entra o
# preco que a resposta realmente traz: cidade sem um item nao tem
# aquela chave; preco fora da faixa de sanidade do item e recusado em
# voz alta e fica fora. A manchete de さいたま市 nao muda em nada.
import json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
BASE = "https://api.e-stat.go.jp/rest/3.0/app/json"
CAD = "precos-varejo.json"
LOG = "coleta-varejo.log"
REQ = "coleta-varejo-request.json"
TABELA = "0003421913"
AREA_ALVO = "さいたま市"
CREDITO = ("このサービスは、政府統計総合窓口(e-Stat)のAPI機能を使用していますが、"
           "サービスの内容は国によって保証されたものではありません。")
ULTIMAS = {}
PALAVRAS = ("米", "卵", "乳", "ガソリン", "全国", "さいたま", "埼玉", "東京")
# Itens da cesta: (nome exato na classe de itens, unidade da especificacao
# oficial da pesquisa, faixa de sanidade em ienes). Unidade None = a
# especificacao nao e afirmada (o nome verbatim carrega o significado).
ITENS_EXATOS = [
    ("うるち米(単一原料米,「コシヒカリ」)", "5kg", 1000, 9000),
    ("うるち米(単一原料米,「コシヒカリ」以外)", "5kg", 1000, 9000),
    ("ガソリン", "1L", 100, 300),
]
# Itens achados por busca no nome (candidatos vao p/ o debug):
# (trecho obrigatorio, trecho preferido ou None, unidade, min, max)
ITENS_BUSCA = [
    ("鶏卵", None, None, 100, 900),
    ("牛乳", "店頭", None, 100, 600),
]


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


def _param(oid):
    return "cd" + oid[:1].upper() + oid[1:]


def _ym(nome_tempo):
    m = re.match(r"(\d{4})年(\d{1,2})月", str(nome_tempo or ""))
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)))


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
    tabela = str(pedido.get("tabela") or TABELA)
    meta = api("getMetaInfo", {"lang": "J", "statsDataId": tabela}, appid)
    gmi = meta.get("GET_META_INFO", {})
    mclasses = _classes(gmi.get("METADATA_INF", {}).get("CLASS_INF", {})
                        or gmi.get("CLASS_INF", {}))

    def mapa_de(nome_classe, trecho_nome):
        for oid, cls in mclasses.items():
            if oid == "time":
                continue
            if nome_classe in (cls["nome"] or "") or \
                    any(trecho_nome in n for n in cls["itens"].values()):
                return oid, cls["itens"]
        return None, {}

    # classe de itens = a que contem ガソリン (nome curto e unico)
    item_oid = None
    for oid, cls in mclasses.items():
        if oid != "time" and "ガソリン" in cls["itens"].values():
            item_oid = oid
            break
    if item_oid is None:
        raise ValueError("classe de itens (com ガソリン) nao achada na meta")
    itens_map = mclasses[item_oid]["itens"]
    area_oid = None
    for oid, cls in mclasses.items():
        if oid != "time" and AREA_ALVO in cls["itens"].values():
            area_oid = oid
            break
    if area_oid is None:
        raise ValueError("classe de area (com %s) nao achada" % AREA_ALVO)
    area_map = mclasses[area_oid]["itens"]
    area_cod = next(c for c, n in area_map.items() if n == AREA_ALVO)

    alvos = []  # (nome, codigo, unidade, min, max)
    for nome, un, mn, mx in ITENS_EXATOS:
        cod = next((c for c, n in itens_map.items() if n == nome), None)
        if cod is None:
            log("varejo: item exato NAO achado na meta: %s" % nome)
        else:
            alvos.append((nome, cod, un, mn, mx))
    for trecho, pref, un, mn, mx in ITENS_BUSCA:
        cands = [(c, n) for c, n in itens_map.items()
                 if trecho in n and "調査終了" not in n]
        ULTIMAS["candidatos:" + trecho] = json.dumps(
            [n for _, n in cands], ensure_ascii=False)
        if not cands:
            log("varejo: nenhum candidato atual p/ %s" % trecho)
            continue
        escolha = None
        if pref:
            pref_c = [(c, n) for c, n in cands if pref in n]
            if len(pref_c) == 1:
                escolha = pref_c[0]
        if escolha is None and len(cands) == 1:
            escolha = cands[0]
        if escolha is None and any(n == trecho for _, n in cands):
            escolha = next((c, n) for c, n in cands if n == trecho)
        if escolha is None:
            log("varejo: %s ambiguo (%d candidatos: %s) — pulado"
                % (trecho, len(cands), [n for _, n in cands][:6]))
            continue
        alvos.append((escolha[1], escolha[0], un, mn, mx))
    if not alvos:
        raise ValueError("nenhum item alvo resolvido na meta")
    log("varejo: itens alvo: %s" % [a[0] for a in alvos])

    params = {"lang": "J", "statsDataId": tabela, "limit": 100000,
              _param(item_oid): ",".join(a[1] for a in alvos),
              _param(area_oid): area_cod}
    d = api("getStatsData", params, appid)
    stat = d.get("GET_STATS_DATA", {}).get("STATISTICAL_DATA", {})
    classes = _classes(stat.get("CLASS_INF", {})) or mclasses
    nomes = {}
    for oid, cls in classes.items():
        for cod, nome in cls["itens"].items():
            nomes[(oid, cod)] = nome
    valores = stat.get("DATA_INF", {}).get("VALUE", [])
    if isinstance(valores, dict):
        valores = [valores]
    por_item = {}  # nome -> {ym: (tempo, valor)}
    for v in valores:
        cod_item = v.get("@" + item_oid)
        nome_item = nomes.get((item_oid, cod_item))
        if nome_item is None:
            continue
        tempo = v.get("@time", "")
        ym = _ym(nomes.get(("time", tempo)))
        if ym is None:
            continue
        try:
            numero = float(v.get("$"))
        except (TypeError, ValueError):
            continue
        por_item.setdefault(nome_item, {})[ym] = (tempo, numero)
    if not por_item:
        raise ValueError("nenhum valor lido da tabela %s" % tabela)
    mes_ym = max(max(meses) for meses in por_item.values())
    # B16: meses a aplicar = o mais recente (revisao) + todos desde
    # o ultimo gravado (mes pulado nao vira buraco eterno)
    caderno = []
    if os.path.exists(CAD):
        with open(CAD, encoding="utf-8") as f:
            caderno = json.load(f)
    ultimo_ym = None
    for e in caderno:
        cod = str(e.get("mes_codigo") or "")
        if len(cod) >= 10 and cod[:4].isdigit():
            ym_e = (int(cod[:4]), int(cod[8:10]))
            if ultimo_ym is None or ym_e > ultimo_ym:
                ultimo_ym = ym_e
    todos_ym = sorted({ym for meses in por_item.values() for ym in meses})
    if ultimo_ym is None:
        meses_alvo = [mes_ym]
    else:
        meses_alvo = [ym for ym in todos_ym
                      if ym > ultimo_ym or ym == mes_ym]
    mudou_algo = False
    for ym_alvo in meses_alvo:
        mes_tempo = None
        precos = []
        for nome, cod, un, mn, mx in alvos:
            meses = por_item.get(nome, {})
            if ym_alvo not in meses:
                log("varejo: %s sem preco no mes %s — fora da linha"
                    % (nome, ym_alvo))
                continue
            tempo, valor = meses[ym_alvo]
            mes_tempo = tempo
            if not (mn <= valor <= mx):
                log("varejo: PRECO RECUSADO %s = %s (faixa %s..%s)"
                    % (nome, valor, mn, mx))
                continue
            precos.append({"item": nome, "preco_yen": valor,
                           "unidade": un})
        if not precos:
            if ym_alvo == mes_ym:
                raise ValueError("todos os precos recusados/sem valor no mes")
            log("varejo: mes de preenchimento %s sem precos — pulado"
                % (ym_alvo,))
            continue
        cidades, total_areas = _cidades(appid, tabela, mclasses, item_oid,
                                        area_oid, alvos, mes_tempo)
        entrada = {
            "mes": "%d年%d月" % ym_alvo, "mes_codigo": mes_tempo,
            "area": AREA_ALVO, "precos": precos,
            "coletado_em": agora().strftime("%Y-%m-%d %H:%M JST"),
            "fonte": ("総務省統計局 小売物価統計調査（動向編）"
                      "主要品目の都市別小売価格 via e-Stat API"),
            "credito": CREDITO, "tabela": tabela,
            "cidades": cidades}
        mudou, _rev = atualiza_caderno_varejo(caderno, entrada)
        mudou_algo = mudou_algo or mudou
        log("varejo: %s em %s: %s"
            % (entrada["mes"], AREA_ALVO,
               json.dumps(precos, ensure_ascii=False)))
    if mudou_algo:
        with open(CAD, "w", encoding="utf-8") as f:
            json.dump(caderno, f, ensure_ascii=False, indent=1)
    _grava_debug()
    return 0


def _cidades(appid, tabela, mclasses, item_oid, area_oid, alvos,
             mes_tempo):
    """Os 5 itens da cesta em TODAS as cidades da tabela, no mes dado.

    Devolve ({area: {item: preco}}, total de areas da classe). Pagina
    com startPosition se a API truncar. So preco presente na resposta
    entra; fora da faixa de sanidade do item = recusado em voz alta.
    """
    area_map = mclasses[area_oid]["itens"]
    time_oid = None
    for oid, cls in mclasses.items():
        if oid in (item_oid, area_oid):
            continue
        if any(_ym(n) for n in cls["itens"].values()):
            time_oid = oid
            break
    if time_oid is None:
        raise ValueError("classe de tempo nao achada p/ as cidades")
    faixas = {nome: (mn, mx) for nome, cod, un, mn, mx in alvos}
    base = {"lang": "J", "statsDataId": tabela, "limit": 100000,
            _param(item_oid): ",".join(a[1] for a in alvos),
            _param(area_oid): ",".join(area_map.keys()),
            _param(time_oid): mes_tempo}
    cidades = {}
    nomes = None
    pos = None
    paginas = 0
    while True:
        params = dict(base)
        if pos:
            params["startPosition"] = pos
        d = api("getStatsData", params, appid)
        stat = d.get("GET_STATS_DATA", {}).get("STATISTICAL_DATA", {})
        if nomes is None:
            classes = _classes(stat.get("CLASS_INF", {})) or mclasses
            nomes = {}
            for oid, cls in classes.items():
                for cod, nome in cls["itens"].items():
                    nomes[(oid, cod)] = nome
        valores = stat.get("DATA_INF", {}).get("VALUE", [])
        if isinstance(valores, dict):
            valores = [valores]
        for v in valores:
            if v.get("@time") != mes_tempo:
                continue
            nome_item = nomes.get((item_oid, v.get("@" + item_oid)))
            nome_area = nomes.get((area_oid, v.get("@" + area_oid)))
            if nome_item is None or nome_area is None:
                continue
            try:
                numero = float(v.get("$"))
            except (TypeError, ValueError):
                continue
            mn, mx = faixas.get(nome_item, (None, None))
            if mn is not None and not (mn <= numero <= mx):
                log("varejo cidades: PRECO RECUSADO %s em %s = %s "
                    "(faixa %s..%s)" % (nome_item, nome_area, numero,
                                        mn, mx))
                continue
            cidades.setdefault(nome_area, {})[nome_item] = numero
        paginas += 1
        prox = stat.get("RESULT_INF", {}).get("NEXT_KEY")
        if not prox:
            break
        pos = prox
        if paginas > 20:
            raise ValueError("paginacao das cidades nao termina")
    por_item = {}
    for nome, cod, un, mn, mx in alvos:
        por_item[nome] = sum(1 for c in cidades.values() if nome in c)
    sem_nada = [n for n in area_map.values() if n not in cidades]
    ULTIMAS["cidades-resumo"] = json.dumps(
        {"areas_com_preco": len(cidades), "areas_na_classe": len(area_map),
         "por_item": por_item, "areas_sem_nenhum": sem_nada},
        ensure_ascii=False)
    log("varejo cidades: %d de %d areas com preco no mes %s "
        "(%d pagina(s)); por item: %s; sem nenhum: %s"
        % (len(cidades), len(area_map), mes_tempo, paginas,
           json.dumps(por_item, ensure_ascii=False), sem_nada[:10]))
    return cidades, len(area_map)


def atualiza_caderno_varejo(caderno, entrada):
    """Insere ou REVISA a linha do mes. Devolve (mudou, revisoes).

    B16: no ramo 'mes ja gravado', os precos-manchete tambem
    atualizam (antes so 'cidades' era incorporado — revisao
    oficial deixava a manchete velha para sempre).
    """
    revisoes = []
    existente = next((e for e in caderno
                      if e.get("mes_codigo") == entrada.get("mes_codigo")
                      and e.get("area") == entrada.get("area")), None)
    if existente is None:
        caderno.append(dict(entrada))
        caderno.sort(key=lambda e: str(e.get("mes_codigo") or ""))
        return True, revisoes
    if existente.get("precos") != entrada.get("precos"):
        revisoes.append("precos: %s -> %s"
                        % (json.dumps(existente.get("precos"), ensure_ascii=False),
                           json.dumps(entrada.get("precos"), ensure_ascii=False)))
        existente["precos"] = entrada["precos"]
    if existente.get("cidades") != entrada.get("cidades"):
        revisoes.append("cidades incorporadas/atualizadas")
        existente["cidades"] = entrada["cidades"]
    for rev in revisoes:
        log("varejo REVISAO mes %s: %s" % (entrada.get("mes"), rev))
    return bool(revisoes), revisoes


def main():
    appid = os.environ.get("ESTAT_APP_ID", "").strip()
    if not appid:
        log("sem a chave ESTAT_APP_ID — coleta de varejo FALHOU (B18: exit != 0)")
        return 1
    pedido = {}
    if os.path.exists(REQ):
        with open(REQ, encoding="utf-8") as f:
            pedido = json.load(f)
    try:
        if pedido.get("modo") == "coleta":
            return _coleta(appid, pedido)
        if pedido.get("modo") == "recon":
            return recon(appid)
        # B18: modo ausente/desconhecido nao e 'recon' disfarcado —
        # nada foi coletado, a corrida e FALHA
        log("varejo FALHOU: modo %r invalido no request (esperado "
            "'coleta' ou 'recon') — nada coletado (B18)"
            % pedido.get("modo"))
        return 1
    except Exception as e:
        log("varejo FALHOU: %s" % e)
        _grava_debug()
        return 1


if __name__ == "__main__":
    sys.exit(main())

