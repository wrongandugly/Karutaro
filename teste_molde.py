#!/usr/bin/env python3
"""Portão de confiança do MOLDE Kanto (Karutaro, 2026-11-30).

O molde (molde_kanto.py) generaliza o parser de ícones: lê a
ficha inteira da estação no portal Kanto. Mas molde novo não
ganha confiança de graça — este teste é o portão DELE, com
arquivo próprio (molde_portais.json), sem tocar no portão do
parser (teste_parser.py / parser_portais.json).

HIGIENE DA AMOSTRA (a mesma lei do teste_parser): só conta como
verdade de campo o lugar que a entrega manteve na camada
OFICIAL. Lugar rebaixado pra fora_do_assunto foi ANULADO pela
própria casa — fica listado à parte, fora da conta.

Como mede (por CRITÉRIO, não por portal):
- Amostra: estações do portal Kanto (map_single.php) já lidas
  pelo olho na camada oficial, vindas de results-*.json +
  facts.json. Províncias do portal: Ibaraki/Tochigi/Gunma/
  Saitama/Chiba/Tokyo/Kanagawa (+Yamanashi/Nagano).
- Pra cada estação, busca a página ao vivo, roda o molde
  (ignorando o portão) e compara critério a critério:
  - onsen (presença): molde "sim" exige olho "sim" —
    concordância de presença exigida = 100%. Molde "nao" x olho
    "sim": se a citação do olho é a própria LEGENDA do portal,
    é o erro conhecido do olho (OLHO_ERRO_LEGENDA, com
    evidência); senão é CONTRADIÇÃO REAL e reprova o critério.
    Molde "nao" x olho "nao_diz" = compatível.
  - shachuhaku (pernoite): o molde só fala com campo RVパーク
    explícito. No Kanto de hoje o campo NÃO existe (levantamento
    no molde_portais.json), então o molde cala em toda a amostra
    — concordância de presença fica sem denominador e o
    critério NÃO habilita.
- Habilita um critério (com --write) somente se: amostra >= 20
  estações, presenças 100%, contradições reais = 0. Amostra
  menor que 20 = critério DESLIGADO com o tamanho da amostra
  declarado (déficit honesto, a mesma lei do parser).

MEDIÇÃO DE EFEITO (rotulada: medido na amostra): quantas
leituras de critério o molde teria poupado do olho por estação
— critérios que o molde responde na camada do portal e que o
olho não leria mais ali. (Chamada inteira do olho só some
quando TODOS os critérios da estação vêm do molde; esse número
também é impresso, sem maquiagem.)

CHECKS DE UNIDADE (offline, sempre rodam; exit != 0 se falhar):
- ficha sintética: extrai facilidades + info; onsen on->sim,
  off->nao; RV sintético on->shachuhaku sim, off->silêncio;
  sem legenda -> silêncio total.
- portão FECHADO (config como está no disco): molde cala tudo
  e hunter._molde_respostas devolve {} — com o molde desligado
  o comportamento do hunter é idêntico ao de hoje.
- portão aberto à força (só em memória): hunter._molde_respostas
  responde via 'molde-kanto' e a citação passa na coleira
  (_quote_ok) fatia a fatia.
- hunter._molde_divergencias registra a briga sem trocar
  veredito, e 2+ divergências do mesmo critério chamam
  desativa_criterio daquele critério (mock — disco intocado).
"""

import json
import re
import sys
import unicodedata
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
from unittest import mock
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gabarito_kanto
import molde_kanto

BASE = Path(__file__).resolve().parent
JST = timezone(timedelta(hours=9))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
HOST = molde_kanto.KANTO_HOST

_TEMAS = (
    ("onsen", ("温泉", "入浴", "風呂", "onsen", "banho")),
    ("dog", ("ペット", "ドッグラン", "dog", "cachorro", "pet")),
    ("shachuhaku", ("車中泊", "shachuhaku", "car_sleep", "sleep",
                    "pernoit", "pernoite")),
)


def _tema(c):
    partes = [str(c.get("id") or ""), str(c.get("label") or "")]
    partes.append(str(c.get("ask_jp") or ""))
    partes += [str(k) for k in (c.get("keywords") or [])]
    alvo = " ".join(partes).lower()
    for tema, marcas in _TEMAS:
        if any(m in alvo for m in marcas):
            return tema
    return None


def _squash(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = re.sub(r"\s+", "", s).lower()
    return re.sub(r"[、。・,.:;!?:：；！？「」『』【】\[\]\"'“”‘’]",
                  "", s)


def amostra():
    """(oficiais, anulados): URL da estação Kanto ->
    (nome, {tema: (verdict, quote)}, fonte, quando)."""
    out, anul = {}, {}

    def reg(url, nome, answers, criteria, fonte, quando, layer):
        if urlparse(url or "").netloc.lower() != HOST:
            return
        if "map_single" not in (url or ""):
            return  # só página de estação (a home não é estação)
        crit = {c.get("id"): c for c in criteria or []}
        temas = {}
        for a in answers or []:
            c = crit.get(a.get("criterion")) or {
                "id": a.get("criterion"), "label": a.get("label")}
            t = _tema(c)
            if t:
                temas[t] = (a.get("verdict"), a.get("quote") or "")
        if not temas:
            return
        dest = out if layer == "oficial" else anul
        if url not in dest or quando > dest[url][3]:
            dest[url] = (nome, temas, fonte, quando)

    for f in sorted(BASE.glob("results-*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        for p in d.get("places") or []:
            reg(p.get("url"), p.get("name"), p.get("answers"),
                d.get("criteria"), f.name, d.get("swept_at") or "",
                p.get("layer"))
    facts_path = BASE / "facts.json"
    if facts_path.exists():
        try:
            fatos = json.loads(facts_path.read_text(encoding="utf-8"))
            for r in fatos:
                reg(r.get("url"), r.get("name"), r.get("answers"),
                    r.get("criteria"), "facts.json",
                    r.get("read_at") or "", r.get("layer"))
        except Exception:
            pass
    return out, anul


def _fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "ja,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def _legenda_squash(html):
    bloco = molde_kanto._bloco(html, "ピクトグラム説明ここから",
                               "ピクトグラム説明ここまで")
    return _squash(bloco)


def _novo_st(tema):
    return {"tema": tema, "testadas": 0, "presenca_total": 0,
            "presenca_ok": 0, "compativel": 0, "concorda_nao": 0,
            "olho_erro_legenda": [], "contradicoes": [],
            "presenca_falhas": [], "linhas": []}


def mede():
    """Sombra fase 1 (2026-12-13): mesmo gabarito do parser
    (gabarito_kanto), por criterio. onsen mede contra o
    gabarito limpo; shachuhaku segue sem campo RV no portal
    (molde calado, criterio nao habilita)."""
    sts = {"onsen": _novo_st("onsen"),
           "shachuhaku": _novo_st("shachuhaku")}
    fetch_falhou = 0
    estacoes_testadas = 0
    fora = []
    identidade_falhas = []
    citacao_total = citacao_ok = 0
    for row in gabarito_kanto.coleta():
        nome, url = row["nome"], row["url"]
        if row["classe"] != "limpo":
            fora.append({**row})
            if row["classe"] == "olho_erro_legenda":
                sts["onsen"]["olho_erro_legenda"].append(
                    {"estacao": nome, "url": url, "tema": "onsen",
                     "olho_quote": row["quote"],
                     "evidencia": row["motivo"]})
            continue
        try:
            html = _fetch(url)
        except Exception as e:
            fetch_falhou += 1
            print("  ?? %s: fetch falhou (%s)"
                  % (nome, type(e).__name__))
            continue
        nome_pag = gabarito_kanto.nome_na_pagina(html)
        if not gabarito_kanto.identidade_ok(nome, nome_pag):
            identidade_falhas.append(
                {"estacao": nome, "url": url,
                 "nome_na_pagina": nome_pag, "fonte": row["fonte"]})
            continue
        ficha = molde_kanto.extrair_ficha(url, html)
        if ficha is None:
            print("  -- %s: molde sem ficha" % nome)
            continue
        estacoes_testadas += 1
        resp = {r["tema"]: r for r in molde_kanto.respostas(
            url, html, ignorar_portao=True)}
        st = sts["onsen"]
        r = resp.get("onsen")
        if r is not None:
            st["testadas"] += 1
            partes = [x.strip() for x in r["quote"].split("／")
                      if x.strip()]
            citacao_total += 1
            if partes and all(x in html for x in partes):
                citacao_ok += 1
            pv, olho_v = r["verdict"], row["verdict"]
            if pv == "sim":
                st["presenca_total"] += 1
                if olho_v == "sim":
                    st["presenca_ok"] += 1
                    st["linhas"].append(
                        "  OK %s [onsen]: molde sim = gabarito sim"
                        % nome)
                else:
                    st["presenca_falhas"].append(
                        {"estacao": nome, "url": url,
                         "tema": "onsen", "olho": olho_v,
                         "olho_quote": row["quote"],
                         "molde_quote": r["quote"],
                         "fonte": row["fonte"]})
                    st["linhas"].append(
                        "  XX %s [onsen]: molde sim x gabarito "
                        "nao - PRESENCA FALHOU" % nome)
            elif olho_v == "sim":
                st["contradicoes"].append(
                    {"estacao": nome, "url": url, "tema": "onsen",
                     "olho_quote": row["quote"],
                     "molde_quote": r["quote"],
                     "fonte": row["fonte"]})
                st["linhas"].append(
                    "  XX %s [onsen]: molde nao x gabarito sim "
                    "- CONTRADICAO REAL" % nome)
            else:
                st["concorda_nao"] += 1
                st["linhas"].append(
                    "  OK %s [onsen]: molde nao = gabarito nao"
                    % nome)
        if "shachuhaku" not in resp:
            sts["shachuhaku"]["linhas"].append(
                "  -- %s [shachuhaku]: molde calado (sem campo "
                "RV explicito)" % nome)
    return {"por_tema": sts, "amostra_oficial": estacoes_testadas,
            "anulados": len(fora), "fetch_falhou": fetch_falhou,
            "estacoes_testadas": estacoes_testadas,
            "poupadas_criterio": sts["onsen"]["testadas"],
            "poupadas_chamadas": 0,
            "citacao_total": citacao_total,
            "citacao_ok": citacao_ok,
            "identidade_falhas": identidade_falhas,
            "anulados_lista": fora}


def veredito_tema(st, amostra_n):
    """O portão, por critério: amostra >= 20, presenças 100%,
    zero contradições reais."""
    return (amostra_n >= 20 and st["presenca_total"] >= 1
            and st["presenca_ok"] == st["presenca_total"]
            and not st["contradicoes"]
            and not st["presenca_falhas"])


# ----------------------------------------------------------------
# Checks de unidade (offline)
# ----------------------------------------------------------------
_LEGENDA_BASE = [
    (0, "ATM"), (1, "ベビーベッド"), (2, "レストラン"),
    (3, "軽食・喫茶"), (4, "宿泊施設"), (5, "温泉施設"),
    (6, "キャンプ場等"), (7, "公園"), (8, "展望台"),
    (9, "美術館・博物館"), (10, "ガソリンスタンド"),
    (11, "EV充電施設"), (12, "無線LAN"), (13, "シャワー"),
    (14, "体験施設"), (15, "観光案内"), (16, "身障者用トイレ"),
    (17, "ショップ"),
]


def _html_sintetico(onsen_on=True, rv=None, com_legenda=True):
    """Página Kanto sintética no formato real. rv: None (sem
    pictograma RV, como o portal de verdade), 'on' ou 'off'."""
    legenda = list(_LEGENDA_BASE)
    if rv is not None:
        legenda.append((18, "RVパーク"))
    leg = "".join(
        f'<li><img src="images2018/map/picto/facility{n}_on.jpg" '
        f'title="{t}">{t}</li>' for n, t in legenda)
    marcas = ""
    for n, t in legenda:
        if t == "温泉施設":
            estado = "on" if onsen_on else "off"
        elif t == "RVパーク":
            estado = rv
        else:
            estado = "off"
        marcas += (f'<li><img src="images2018/map/picto/'
                   f'facility{n}_{estado}.jpg" title="{t}"></li>')
    bloco_legenda = (f"<!-- ピクトグラム説明ここから -->{leg}"
                     "<!-- ピクトグラム説明ここまで -->"
                     if com_legenda else "")
    return ("<html><body>"
            f"{bloco_legenda}"
            "<!-- ピクト表示ここから -->"
            f"<ul>{marcas}</ul>"
            "<!-- ピクト表示ここまで -->"
            '<table class="table02">'
            "<tr><th>道の駅名</th><td>テスト駅（てすと）</td></tr>"
            "<tr><th>所在地</th><td>〒370-0000　群馬県テスト市1-1</td></tr>"
            "<tr><th>電話番号</th><td>027-000-0000</td></tr>"
            "<tr><th>駐車場</th><td>普通車：10台</td></tr>"
            '<tr><th>ホームページ</th><td>https://example.jp/</td></tr>'
            "</table></body></html>")


def checks_unidade():
    falhas = []

    def ok(cond, nome):
        print(("PASS " if cond else "FAIL ") + nome)
        if not cond:
            falhas.append(nome)

    url = ("https://www.kanto-michinoeki.jp/map_single.php"
           "?id_name=2&single_name=99")
    html_on = _html_sintetico(onsen_on=True)
    ficha = molde_kanto.extrair_ficha(url, html_on)
    ok(ficha is not None and len(ficha["facilidades"]) == 18,
       "unit: ficha extrai as 18 facilidades")
    ok(ficha and ficha["info"]["endereco"] ==
       "〒370-0000　群馬県テスト市1-1",
       "unit: ficha extrai o endereço (enriquecimento)")
    ok(ficha and ficha["info"]["horario"] is None,
       "unit: sem linha de horário na tabela, horario=None "
       "(não inventa)")
    r = {x["tema"]: x for x in molde_kanto.respostas(
        url, html_on, ignorar_portao=True)}
    ok(r.get("onsen", {}).get("verdict") == "sim",
       "unit: facility5 on -> onsen sim")
    ok("shachuhaku" not in r and "dog" not in r,
       "unit: sem campo RV e sem pictograma de cachorro, o "
       "molde cala em pernoite e pet")
    r_off = {x["tema"]: x for x in molde_kanto.respostas(
        url, _html_sintetico(onsen_on=False), ignorar_portao=True)}
    ok(r_off.get("onsen", {}).get("verdict") == "nao",
       "unit: facility5 off -> onsen nao (enumeração completa)")
    r_rv = {x["tema"]: x for x in molde_kanto.respostas(
        url, _html_sintetico(rv="on"), ignorar_portao=True)}
    ok(r_rv.get("shachuhaku", {}).get("verdict") == "sim",
       "unit: pictograma RVパーク on -> pernoite sim")
    r_rv_off = molde_kanto.respostas(
        url, _html_sintetico(rv="off"), ignorar_portao=True)
    ok(all(x["tema"] != "shachuhaku" for x in r_rv_off),
       "unit: pictograma RVパーク off -> SILÊNCIO (ausência "
       "não é proibição, nunca 'nao')")
    ok(molde_kanto.respostas(
        url, _html_sintetico(com_legenda=False),
        ignorar_portao=True) == [],
       "unit: sem legenda na página, silêncio total")
    ok(molde_kanto.respostas(
        "https://example.jp/x", html_on, ignorar_portao=True) == [],
       "unit: fora do portal Kanto, silêncio")

    # --- integração com o hunter (import real) ---
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "hunter_molde", str(BASE / "hunter.py"))
    H = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(H)
    crit = [
        {"id": "onsen", "label": "Tem banho ou onsen? Quanto custa?",
         "ask_jp": "温泉や入浴施設はありますか？料金はいくらですか？",
         "keywords": ["温泉", "入浴", "料金"]},
        {"id": "car_sleep", "label": "Permite pernoitar no carro?",
         "ask_jp": "車中泊は可能ですか？",
         "keywords": ["車中泊", "駐車"]},
        {"id": "dog", "label": "Cachorro pode entrar? Tem dog run?",
         "ask_jp": "犬の入場は可能ですか？ドッグランはありますか？",
         "keywords": ["犬", "ドッグラン", "ペット"]},
        {"id": "status", "label": "A estação está fechada ou em reforma?",
         "ask_jp": "現在、休業中ですか？",
         "keywords": ["休業", "改装"]},
    ]
    # Portão como está no disco (critérios desligados): o hunter
    # tem que se comportar EXATAMENTE como hoje — molde calado.
    resp_fechado = H._molde_respostas(url, html_on, crit)
    ok(resp_fechado == {},
       "unit: portão fechado no disco -> hunter._molde_respostas "
       "== {} (comportamento idêntico ao de hoje)")
    # Portão aberto só em memória: responde via molde-kanto e a
    # citação passa na coleira do hunter, fatia a fatia.
    with mock.patch.object(molde_kanto, "criterio_habilitado",
                           return_value=True):
        resp = H._molde_respostas(url, html_on, crit)
    ok(set(resp) == {"onsen"}
       and resp["onsen"]["via"] == "molde-kanto"
       and resp["onsen"]["verdict"] == "sim",
       "unit: portão aberto (mock) -> hunter responde onsen "
       "via molde-kanto, e só onsen")
    if resp:
        sq = H._squash(html_on)
        partes = [p.strip() for p in
                  resp["onsen"]["quote"].split("／") if p.strip()]
        ok(bool(partes) and all(H._quote_ok(p, sq) for p in partes),
           "unit: citação do molde passa na coleira (_quote_ok) "
           "fatia a fatia")
    # Divergências: registra sem trocar veredito; 2+ do mesmo
    # critério desligam SÓ aquele critério (mock no disco).
    molde_ans = {"criterion": "onsen", "label": crit[0]["label"],
                 "verdict": "sim", "quote": "q",
                 "via": "molde-kanto", "portal": HOST,
                 "tema": "onsen"}
    olho_ans = {"criterion": "onsen", "label": crit[0]["label"],
                "verdict": "nao", "quote": "q2", "via": "olho"}
    places = [
        {"layer": "oficial", "name": "A", "url": url,
         "answers": [molde_ans]},
        {"layer": "oficial", "name": "B", "url": url + "&x=1",
         "answers": [dict(olho_ans)]},
        {"layer": "oficial", "name": "C", "url": url + "&x=2",
         "answers": [dict(molde_ans)]},
        {"layer": "oficial", "name": "D", "url": url + "&x=3",
         "answers": [dict(olho_ans)]},
    ]
    base = {"notes": []}
    with mock.patch.object(molde_kanto, "desativa_criterio",
                           return_value=True) as desliga:
        H._molde_divergencias({"number": 999}, places, base)
    ok(len(base.get("molde_divergencias") or []) == 4
       and places[0]["answers"][0]["verdict"] == "sim",
       "unit: divergências molde×olho registradas em "
       "'molde_divergencias' sem trocar veredito nenhum")
    ok(desliga.called and desliga.call_args[0][1] == "onsen",
       "unit: 2+ divergências do mesmo critério chamam "
       "desativa_criterio daquele critério")
    return falhas


def main():
    write = "--write" in sys.argv
    falhas = checks_unidade()
    res = mede()
    sts = res["por_tema"]
    print(f"== {HOST} (molde)")
    for tema in sorted(sts):
        st = sts[tema]
        for ln in st["linhas"]:
            print(ln)
        conc = (st["presenca_ok"] + st["concorda_nao"])
        resumo = (
            "amostra limpa: %d estacoes - molde respondeu em %d "
            "- presencas %d/%d - concorda-nao %d - concordancia "
            "%d/%d - divergencias opostas %d - olho-erro-legenda "
            "%d"
            % (res["amostra_oficial"], st["testadas"],
               st["presenca_ok"], st["presenca_total"],
               st["concorda_nao"], conc, st["testadas"],
               len(st["presenca_falhas"]) + len(st["contradicoes"]),
               len(st["olho_erro_legenda"])))
        print(f"  [{tema}] " + resumo)
        ok_gate = veredito_tema(st, res["amostra_oficial"])
        print(f"  [{tema}] PORTÃO: " + (
            "PASSA — pode habilitar" if ok_gate else
            "NÃO PASSA — fica desligado"))
        st["resumo"] = resumo
        st["passa"] = ok_gate
    print(f"  amostra: oficiais {res['amostra_oficial']} · "
          f"testadas {res['estacoes_testadas']} · fetch falhou "
          f"{res['fetch_falhou']} · registros anulados fora do "
          f"portão: {res['anulados']}")
    n = res["estacoes_testadas"]
    print("  MEDIÇÃO (medido na amostra): o molde teria poupado "
          f"{res['poupadas_criterio']} leitura(s) de critério do "
          f"olho em {n} estações "
          f"({(res['poupadas_criterio'] / n if n else 0):.2f} por "
          f"estação) e {res['poupadas_chamadas']} chamada(s) "
          "inteira(s) do olho (só some a chamada quando todos "
          "os critérios da estação vêm do molde).")
    if write:
        path = BASE / "molde_portais.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        ficha = (data.get("portais") or {}).get(HOST)
        if ficha is not None:
            ficha["tested_n"] = res["amostra_oficial"]
            ficha["tested_em"] = datetime.now(JST).isoformat(
                timespec="seconds")
            ficha["amostra_fora_da_conta"] = res["anulados_lista"]
            ficha["identidade_falhas"] = res["identidade_falhas"]
            ficha["citacao_dupla"] = "%d/%d" % (
                res["citacao_ok"], res["citacao_total"])
            ficha["motivo_fechado"] = (
                "portao nao passou na sombra: divergencia "
                "oposta real (icone ON inclui ashiyu; icone OFF "
                "nao ve banho anexo; sem campo RV pro pernoite) "
                "- criterios ficam desligados")
            ficha["medicao_amostra"] = {
                "rotulo": "medido na amostra",
                "estacoes": n,
                "leituras_de_criterio_poupadas":
                    res["poupadas_criterio"],
                "por_estacao": (round(
                    res["poupadas_criterio"] / n, 2) if n else 0),
                "chamadas_inteiras_do_olho_poupadas":
                    res["poupadas_chamadas"]}
            algum = False
            for tema, st in sts.items():
                crit = (ficha.get("criterios") or {}).get(tema)
                if crit is None:
                    continue
                crit["tested_n"] = res["amostra_oficial"]
                crit["agreement"] = st["resumo"]
                crit["enabled"] = bool(st["passa"])
                crit["divergencias_teste"] = (
                    st["presenca_falhas"] + st["contradicoes"])
                crit["olho_erro_legenda"] = st["olho_erro_legenda"]
                algum = algum or bool(st["passa"])
            ficha["enabled"] = bool(algum)
            path.write_text(json.dumps(
                data, ensure_ascii=False, indent=1),
                encoding="utf-8")
            print("molde_portais.json atualizado pelo portão.")
    if falhas:
        print(f"UNIDADE: {len(falhas)} FALHA(S)")
        sys.exit(1)
    print("UNIDADE: tudo PASS")


if __name__ == "__main__":
    main()
