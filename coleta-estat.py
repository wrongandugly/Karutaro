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
#
# EXPANSAO 2026-11-30 (parte 2 de "os dois"): alem do 総合, a mesma corrida
# grava o YoY dos grandes grupos de itens da MESMA tabela/classe no campo
# "itens" da linha do mes (食料, エネルギー e a classe do arroz — 米類, ou
# 穀類 se 米類 nao existir como classe propria). So entra item cujo NOME
# exista de verdade na meta; item ausente e registrado no log, nunca
# inventado. O campo cpi_total_yoy_pct e a forma da linha nao mudam.
# Guarda: o 総合 recusa |YoY| > 20. Item fora de ±20 so entra com
# TESTEMUNHA (YoY recalculado dos indices oficiais concorda em ±0,3) —
# porque item de verdade passa de 20: 米類 leu -29,7% em 2026-10, o
# valor publicado depois da disparada de 2025.
#
# EXPANSAO 2026-11-30 (calculadoras da cesta): a linha do mes ganha o
# campo "historico" — a serie mensal de INDICES (tab=指数, nao a
# variacao) de 総合/食料/エネルギー/米類 nos ultimos 120 meses, p/ a
# calculadora de poder de compra. Entradas {mes, total, comida,
# energia, arroz} em ordem crescente; mes sem uma classe = null
# naquele campo, nunca chute. A serie mora na linha vigente (a pagina
# le a ultima linha do caderno) e anda junto quando o mes vira. So os
# meses que faltam sao buscados (+ o vigente, sempre refrescado);
# janela ausente/curta = a busca cobre a janela inteira (backfill).
# Falha do historico NAO derruba o selo: log em voz alta e a serie
# anterior, se houver, e mantida como esta.
import json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
BASE = "https://api.e-stat.go.jp/rest/3.0/app/json"
CAD = "indice-estat.json"
LOG = "coleta-estat.log"
CREDITO = ("このサービスは、政府統計総合窓口(e-Stat)のAPI機能を使用していますが、"
           "サービスの内容は国によって保証されたものではありません。")
ULTIMAS = {}  # path -> trecho da resposta bruta (depuracao; NUNCA contem a chave)
# Grupos de itens pedidos, por conceito: (chave de busca, alternativas).
# A chave gravada em "itens" e o NOME REAL achado na meta.
ITENS_ALVO = [("食料",), ("エネルギー",), ("米類", "穀類")]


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

    # 1b) os grupos de itens: so os que EXISTEM na classe de itens da meta.
    mapa_itens = mclasses.get(item_oid, {})
    ULTIMAS["classe-itens"] = json.dumps(
        {"oid": item_oid, "nomes": sorted(set(mapa_itens.values()))},
        ensure_ascii=False)
    alvos = {}  # nome real -> codigo
    for grupo in ITENS_ALVO:
        achou = None
        for cand in grupo:
            for c, n in mapa_itens.items():
                if n == cand:
                    achou = (cand, c)
                    break
            if achou:
                break
        if achou:
            alvos[achou[0]] = achou[1]
        else:
            log("e-Stat itens: grupo %s NAO existe na classe de itens "
                "(nomes com '米'/'穀'/'食'/'エネル': %s)"
                % ("/".join(grupo),
                   [n for n in sorted(set(mapa_itens.values()))
                    if any(k in n for k in ("米", "穀", "食", "エネル"))][:20]))
    codigos = [item_cod] + [c for c in alvos.values() if c != item_cod]
    params = {"lang": "J", "statsDataId": stats_data_id, "limit": 100000,
              _param(area_oid): area_cod,
              _param(item_oid): ",".join(codigos)}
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
        item_nome = None
        for k, cod in v.items():
            if k.startswith("@") and k != "@time":
                nm = nomes.get((k[1:], cod))
                if nm:
                    rotulos.add(nm)
                if k[1:] == item_oid:
                    item_nome = nm
        tempo = v.get("@time", "")
        try:
            numero = float(v.get("$"))
        except (TypeError, ValueError):
            continue
        linhas.append({"tempo": tempo, "rotulos": rotulos, "valor": numero,
                       "item": item_nome,
                       "ym": _ym(nomes.get(("time", tempo)))})
    alvo = [l for l in linhas if "総合" in l["rotulos"]
            and "全国" in l["rotulos"]]
    if not alvo:
        raise ValueError("valor do 総合/全国 nao encontrado (%d valores lidos)"
                         % len(linhas))

    def yoy_do_item(nome_item, linhas_item, tempo_ref=None, ym_ref=None):
        """YoY do item no mes de referencia (padrao: o do 総合)."""
        tempo_ref = tempo_ref or mes_tempo
        ym_ref = ym_ref or mes_ym
        linhas_item = [l for l in linhas_item if "全国" in l["rotulos"]]
        if not linhas_item:
            return None
        if hyo_oid:
            cand = [l for l in linhas_item if l["tempo"] == tempo_ref]
            return cand[0]["valor"] if cand else None
        por_mes = {l["ym"]: l for l in linhas_item if l["ym"]}
        if ym_ref not in por_mes:
            return None
        ant = (ym_ref[0] - 1, ym_ref[1])
        if ant not in por_mes:
            return None
        return round((por_mes[ym_ref]["valor"] / por_mes[ant]["valor"] - 1)
                     * 100, 1)

    if hyo_oid:
        # a variacao oficial ja veio filtrada pela classe 表章事項
        alvo.sort(key=lambda l: (l["ym"] or (0, 0), l["tempo"]), reverse=True)
        top = alvo[0]
        mes_tempo, mes_ym = top["tempo"], top["ym"]
        total = top["valor"]
    else:
        # tabela so de indices: a variacao ano a ano sai dos indices
        # oficiais do mesmo mes em anos seguidos (derivacao registrada,
        # nunca chute)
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
        mes_tempo, mes_ym = por_mes[ult]["tempo"], ult
        total = round((por_mes[ult]["valor"] / por_mes[ant]["valor"] - 1)
                      * 100, 1)
        log("e-Stat: sem classe de variacao; YoY calculado dos indices "
            "oficiais %s e %s" % (por_mes[ult]["tempo"],
                                  por_mes[ant]["tempo"]))
    itens = {}
    for nome_real in alvos:
        v = yoy_do_item(nome_real,
                        [l for l in linhas if l["item"] == nome_real])
        if v is None:
            log("e-Stat itens: %s sem valor no mes %s — fora desta linha"
                % (nome_real, mes_tempo))
        else:
            itens[nome_real] = v
    log("e-Stat itens lidos: %s"
        % json.dumps(itens, ensure_ascii=False))
    # Guarda dos itens: variacao de item PODE passar de 20 de verdade
    # (o 米類 subiu ~+90% a.a. em 2025 e caiu forte em 2026 — a corrida
    # de 2026-11-30 leu -29,7% e o numero era o publicado). Entao item
    # fora da faixa so entra com TESTEMUNHA: o YoY recalculado dos
    # indices oficiais do mesmo item/mes tem que concordar (±0,3).
    # Sem testemunha ou com discordancia, a linha e recusada em voz
    # alta — o veneno que a guarda barra e indice lido como variacao.
    if hyo_oid:
        mapa_tab = mclasses.get(hyo_oid, {})
        idx_cod = next((c for c, n in mapa_tab.items() if n == "指数"),
                       None)
        for nome_real, v in list(itens.items()):
            if abs(v) <= 20:
                continue
            ok = False
            if idx_cod:
                trecho = ULTIMAS.get("getStatsData")
                try:
                    yoy_idx = _yoy_pelos_indices(
                        appid, stats_data_id, area_oid, area_cod,
                        item_oid, alvos[nome_real], hyo_oid, idx_cod,
                        mes_ym)
                    ok = (yoy_idx is not None
                          and abs(yoy_idx - v) <= 0.3)
                    log("e-Stat itens: testemunha de %s — YoY pelos "
                        "indices = %s; YoY oficial = %s"
                        % (nome_real, yoy_idx, v))
                except Exception as e:
                    log("e-Stat itens: testemunha de %s falhou: %s"
                        % (nome_real, e))
                if trecho is not None:
                    ULTIMAS["getStatsData"] = trecho
            if not ok:
                raise ValueError(
                    "variacao de %s fora da faixa (%s) sem confirmacao "
                    "pelos indices — nao gravo" % (nome_real, v))
            log("e-Stat itens: %s = %s%% CONFIRMADO pela testemunha"
                % (nome_real, v))
    # B16: TODOS os meses presentes na resposta, nao so o ultimo —
    # quem chama decide quais faltam no caderno e preenche o buraco.
    meses = []
    if hyo_oid:
        vistos = {}
        for l in alvo:
            if l["ym"]:
                vistos[l["tempo"]] = (l["ym"], l["valor"])
        ordenados = sorted(vistos.items(), key=lambda kv: kv[1][0])
    else:
        ordenados = [(por_mes[ym]["tempo"], (ym, None))
                     for ym in sorted(por_mes)]
        ordenados = []
        for ym in sorted(por_mes):
            ant = (ym[0] - 1, ym[1])
            if ant in por_mes:
                ordenados.append((por_mes[ym]["tempo"], (ym, round(
                    (por_mes[ym]["valor"] / por_mes[ant]["valor"] - 1)
                    * 100, 1))))
    for tempo_m, (ym_m, valor_m) in ordenados:
        if valor_m is None:
            continue
        if tempo_m == mes_tempo:
            meses.append({"mes": tempo_m, "cpi_total_yoy_pct": valor_m,
                          "itens": itens})
            continue
        itens_m = {}
        for nome_real in alvos:
            v = yoy_do_item(nome_real,
                            [l for l in linhas if l["item"] == nome_real],
                            tempo_m, ym_m)
            if v is not None and abs(v) <= 20:
                itens_m[nome_real] = v
            elif v is not None:
                log("e-Stat itens: %s de %s fora da faixa (%s) em mes "
                    "de preenchimento — fora da linha (sem testemunha)"
                    % (nome_real, tempo_m, v))
        meses.append({"mes": tempo_m, "cpi_total_yoy_pct": valor_m,
                      "itens": itens_m})
    return {"mes": mes_tempo, "cpi_total_yoy_pct": total,
            "itens": itens, "meses": meses}


def _yoy_pelos_indices(appid, stats_data_id, area_oid, area_cod,
                       item_oid, item_cod, tab_oid, idx_cod, mes_ym):
    """YoY de UM item recalculado dos indices oficiais (classe 指数)."""
    params = {"lang": "J", "statsDataId": stats_data_id, "limit": 100000,
              _param(area_oid): area_cod, _param(item_oid): item_cod,
              _param(tab_oid): idx_cod}
    d = api("getStatsData", params, appid)
    stat = d.get("GET_STATS_DATA", {}).get("STATISTICAL_DATA", {})
    classes = _classes(stat.get("CLASS_INF", {}))
    nomes = {(oid, cod): nome for oid, mapa in classes.items()
             for cod, nome in mapa.items()}
    valores = stat.get("DATA_INF", {}).get("VALUE", [])
    if isinstance(valores, dict):
        valores = [valores]
    por_mes = {}
    for v in valores:
        rotulos = set()
        for k, cod in v.items():
            if k.startswith("@") and k != "@time":
                nm = nomes.get((k[1:], cod))
                if nm:
                    rotulos.add(nm)
        if "全国" not in rotulos:
            continue
        ym = _ym(nomes.get(("time", v.get("@time", ""))))
        try:
            numero = float(v.get("$"))
        except (TypeError, ValueError):
            continue
        if ym:
            por_mes[ym] = numero
    ant = (mes_ym[0] - 1, mes_ym[1])
    if mes_ym not in por_mes or ant not in por_mes:
        return None
    return round((por_mes[mes_ym] / por_mes[ant] - 1) * 100, 1)


# Campos do historico: (campo no JSON, nomes candidatos na classe de
# itens). O nome gravado e o campo em PT; a classe e achada pelo nome
# real na meta, como no resto do coletor.
CAMPOS_HIST = (("total", ("総合",)), ("comida", ("食料",)),
               ("energia", ("エネルギー",)), ("arroz", ("米類", "穀類")))
JANELA_HIST = 120


def le_historico(appid, stats_data_id, mes_ref, guardado):
    """Serie mensal de INDICES (tab=指数) dos ultimos JANELA_HIST meses.

    Devolve [{mes, total, comida, energia, arroz}] em ordem crescente;
    campo sem classe ou sem valor no mes = None (nunca chute). So
    busca os meses que faltam no guardado (+ sempre o mes vigente,
    refrescado); janela ausente/curta = backfill da janela inteira.
    """
    meta = api("getMetaInfo", {"lang": "J", "statsDataId": stats_data_id},
               appid)
    gmi = meta.get("GET_META_INFO", {})
    mclasses = _classes(gmi.get("METADATA_INF", {}).get("CLASS_INF", {})
                        or gmi.get("CLASS_INF", {}))
    area_oid = area_cod = None
    for oid, mapa in mclasses.items():
        for c, n in mapa.items():
            if n == "全国":
                area_oid, area_cod = oid, c
    item_oid = None
    for oid, mapa in mclasses.items():
        if oid in (area_oid, "time"):
            continue
        nomes_cls = set(mapa.values())
        if "総合" in nomes_cls and "食料" in nomes_cls:
            item_oid = oid
            break
    tab_oid = idx_cod = None
    for oid, mapa in mclasses.items():
        if oid in (area_oid, item_oid, "time"):
            continue
        if "指数" in mapa.values() and "前年同月比" in mapa.values():
            tab_oid = oid
            idx_cod = next(c for c, n in mapa.items() if n == "指数")
            break
    if area_cod is None or item_oid is None or idx_cod is None:
        raise ValueError("historico: classes 全国/itens/指数 nao resolvidas")
    mapa_itens = mclasses[item_oid]
    cod_campo = {}  # codigo do item -> campo do historico
    for campo, cands in CAMPOS_HIST:
        cod = None
        for cand in cands:
            cod = next((c for c, n in mapa_itens.items() if n == cand),
                       None)
            if cod:
                break
        if cod:
            cod_campo[cod] = campo
        else:
            log("e-Stat historico: campo %s sem classe (%s) — fica null"
                % (campo, "/".join(cands)))
    if "total" not in cod_campo.values():
        raise ValueError("historico: 総合 nao esta na classe de itens")
    # meses avulsos: codigo YYYY00MMMM (ano civil, sem recorte, ini==fim)
    # e nome "AAAA年M月" — ano (AAAA000000) e trimestre (ini!=fim) fora.
    tempos = {}
    time_oid = None
    for oid, mapa in mclasses.items():
        for cod, nome in mapa.items():
            ym = _ym(nome)
            if (ym and re.fullmatch(r"\d{4}00\d{2}\d{2}", cod or "")
                    and cod[6:8] == cod[8:10]):
                tempos[cod] = ym
                if cod == mes_ref:
                    time_oid = oid
    if mes_ref not in tempos:
        raise ValueError("historico: mes %s fora da classe de tempo"
                         % mes_ref)
    ordenados = sorted(tempos, key=lambda c: tempos[c])
    corte = ordenados.index(mes_ref)
    janela = ordenados[max(0, corte - JANELA_HIST + 1):corte + 1]
    presentes = {e.get("mes"): e for e in guardado
                 if isinstance(e, dict) and e.get("mes")}
    faltam = [c for c in janela if c not in presentes]
    if mes_ref not in faltam:
        faltam.append(mes_ref)  # o mes vigente e sempre refrescado
    if faltam:
        lidos = {}  # codigo do mes -> {campo: valor}
        for i in range(0, len(faltam), 60):
            lote = faltam[i:i + 60]
            params = {"lang": "J", "statsDataId": stats_data_id,
                      "limit": 100000,
                      _param(area_oid): area_cod,
                      _param(item_oid): ",".join(cod_campo),
                      _param(tab_oid): idx_cod,
                      _param(time_oid): ",".join(lote)}
            d = api("getStatsData", params, appid)
            stat = d.get("GET_STATS_DATA", {}).get("STATISTICAL_DATA", {})
            valores = stat.get("DATA_INF", {}).get("VALUE", [])
            if isinstance(valores, dict):
                valores = [valores]
            for v in valores:
                if v.get("@" + tab_oid) != idx_cod:
                    continue
                if v.get("@" + area_oid) != area_cod:
                    continue
                campo = cod_campo.get(v.get("@" + item_oid))
                tempo = v.get("@time", "")
                if campo is None or tempo not in janela:
                    continue
                try:
                    numero = float(v.get("$"))
                except (TypeError, ValueError):
                    continue
                if not (40 <= numero <= 300):
                    raise ValueError(
                        "historico: indice fora da faixa (%s em %s = %s)"
                        % (campo, tempo, numero))
                lidos.setdefault(tempo, {})[campo] = numero
        for cod in faltam:
            campos = lidos.get(cod)
            if not campos:
                log("e-Stat historico: mes %s sem nenhum indice lido"
                    % cod)
                continue
            presentes[cod] = {"mes": cod,
                              "total": campos.get("total"),
                              "comida": campos.get("comida"),
                              "energia": campos.get("energia"),
                              "arroz": campos.get("arroz")}
    saida = [presentes[c] for c in janela if c in presentes]
    log("e-Stat historico: %d meses (%s..%s); %d buscados nesta corrida"
        % (len(saida), janela[0], janela[-1], len(faltam)))
    return saida


def _grava_debug():
    try:
        with open("coleta-estat-debug.txt", "w", encoding="utf-8") as f:
            for pth, trecho in ULTIMAS.items():
                f.write("=== %s ===\n%s\n" % (pth, trecho))
    except Exception:
        pass


def meses_desde(codigos_disponiveis, ultimo_gravado):
    """Codigos (ordem crescente) posteriores ao ultimo gravado.

    B16: a corrida mensal que so le o mes mais recente deixa buraco
    eterno quando o mes novo atrasa; buscar desde o ultimo gravado
    preenche todos os meses do intervalo.
    """
    disp = sorted(set(codigos_disponiveis))
    if not ultimo_gravado:
        return disp[-1:] if disp else []
    return [c for c in disp if c > ultimo_gravado]


def atualiza_caderno_estat(caderno, linha_nova):
    """Insere ou REVISA a linha do mes. Devolve (mudou, revisoes).

    B16: no ramo 'mes ja gravado' a manchete (cpi_total_yoy_pct)
    tambem atualiza — revisao oficial nao pode deixar o caderno
    velho para sempre. Cada revisao e registrada em voz alta.
    """
    revisoes = []
    existente = next((e for e in caderno
                      if e.get("mes") == linha_nova.get("mes")), None)
    if existente is None:
        caderno.append(dict(linha_nova))
        caderno.sort(key=lambda e: str(e.get("mes") or ""))
        return True, revisoes
    if existente.get("cpi_total_yoy_pct") != linha_nova.get("cpi_total_yoy_pct"):
        revisoes.append("cpi_total_yoy_pct: %s -> %s"
                        % (existente.get("cpi_total_yoy_pct"),
                           linha_nova.get("cpi_total_yoy_pct")))
        existente["cpi_total_yoy_pct"] = linha_nova["cpi_total_yoy_pct"]
    if linha_nova.get("itens") and existente.get("itens") != linha_nova["itens"]:
        revisoes.append("itens: %s -> %s"
                        % (json.dumps(existente.get("itens"), ensure_ascii=False),
                           json.dumps(linha_nova["itens"], ensure_ascii=False)))
        existente["itens"] = linha_nova["itens"]
    for rev in revisoes:
        log("e-Stat REVISAO mes %s: %s" % (linha_nova.get("mes"), rev))
    return bool(revisoes), revisoes


def main():
    appid = os.environ.get("ESTAT_APP_ID", "").strip()
    if not appid:
        log("sem a chave ESTAT_APP_ID — coleta do e-Stat FALHOU (B18: exit != 0)")
        return 1
    try:
        tabela = acha_tabela_cpi(appid)
        cpi = le_cpi(appid, tabela)
        if abs(cpi["cpi_total_yoy_pct"]) > 20:
            raise ValueError("variacao fora da faixa (%s) — nao gravo"
                             % cpi["cpi_total_yoy_pct"])
        # os itens ja passaram pela guarda com testemunha em le_cpi
    except Exception as e:
        log("e-Stat FALHOU: %s" % e)
        _grava_debug()
        return 1
    caderno = []
    if os.path.exists(CAD):
        with open(CAD, encoding="utf-8") as f:
            caderno = json.load(f)
    if not isinstance(caderno, list):
        caderno = []
    # historico de indices: falha aqui NAO derruba o selo (a linha do
    # mes e o que a pagina mostra) — fica registrada em voz alta no
    # log e o historico anterior, se houver, e mantido como esta.
    guardado = []
    for e in caderno:
        if isinstance(e, dict) and e.get("historico"):
            guardado = e["historico"]
    try:
        historico = le_historico(appid, tabela, cpi["mes"], guardado)
    except Exception as e:
        log("e-Stat historico FALHOU: %s" % e)
        historico = guardado
    _grava_debug()

    def aplica_historico(linha):
        # a serie mora so na linha vigente; as demais a perdem
        for e in caderno:
            if e is not linha:
                e.pop("historico", None)
        if historico:
            linha["historico"] = historico

    # B16: meses a aplicar = o vigente (revisao) + todos os que
    # faltam desde o ultimo gravado (buraco de mes pulado se fecha)
    ultimo = max((str(e.get("mes")) for e in caderno
                  if isinstance(e, dict) and e.get("mes")), default=None)
    disponiveis = [m["mes"] for m in (cpi.get("meses") or [])] or [cpi["mes"]]
    alvo_meses = set(meses_desde(disponiveis, ultimo))
    alvo_meses.add(cpi["mes"])
    por_mes = {m["mes"]: m for m in (cpi.get("meses") or [])}
    por_mes.setdefault(cpi["mes"], cpi)
    mudou_algo = False
    linha_vigente = None
    for mes_cod in sorted(alvo_meses):
        m = por_mes.get(mes_cod)
        if m is None:
            continue
        entrada = {"mes": m["mes"],
                   "cpi_total_yoy_pct": m["cpi_total_yoy_pct"],
                   "coletado_em": agora().strftime("%Y-%m-%d %H:%M JST"),
                   "fonte": "総務省統計局 消費者物価指数（全国・前年同月比） via e-Stat API",
                   "credito": CREDITO, "tabela": tabela}
        if m.get("itens"):
            entrada["itens"] = m["itens"]
        mudou, _rev = atualiza_caderno_estat(caderno, entrada)
        mudou_algo = mudou_algo or mudou
        if mes_cod == cpi["mes"]:
            linha_vigente = next(e for e in caderno
                                 if e.get("mes") == cpi["mes"])
            log("e-Stat: CPI %s = %s%% (ano a ano); itens: %s"
                % (m["mes"], m["cpi_total_yoy_pct"],
                   json.dumps(m.get("itens", {}), ensure_ascii=False)))
        else:
            log("e-Stat: mes de preenchimento %s = %s%% gravado (B16)"
                % (m["mes"], m["cpi_total_yoy_pct"]))
    if linha_vigente is not None and historico:
        if linha_vigente.get("historico") != historico:
            aplica_historico(linha_vigente)
            mudou_algo = True
            log("e-Stat: historico do mes %s atualizado (%d meses)"
                % (cpi["mes"], len(historico)))
    if not mudou_algo:
        log("mes %s ja registrado; nada a fazer" % cpi["mes"])
        return 0
    with open(CAD, "w", encoding="utf-8") as f:
        json.dump(caderno, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())

