#!/usr/bin/env python3
"""Portão de confiança do parser de ícones (Karutaro, 2026-11-30).

Condição do Fabricio: "faz, mas tem que deixar confiável". Este
teste é o portão: um portal só é HABILITADO em parser_portais.json
se o parser concordar com o OLHO nas estações que o olho já leu.

HIGIENE DA AMOSTRA (regra do próprio sistema): só conta como
verdade de campo o lugar que a entrega manteve na camada
OFICIAL. Lugar rebaixado pra fora_do_assunto foi ANULADO pela
própria casa ("fica no registro, sem veredito") — nas ondas de
Gunma, a leitura da página do portal virou colagem de páginas
seguidas (read_pages mistura o site de outra estação) e o selo
de endereço rebaixou a página; usar essas respostas como verdade
seria medir o parser contra uma leitura que o sistema já
deserdou. Os anulados são LISTADOS à parte, com transparência —
não entram na conta do portão em nenhuma direção.

Como mede (na amostra oficial):
- Pra cada lugar, busca a página ao vivo, roda o parser
  (ignorando o portão) e compara critério a critério (hoje: o
  tema onsen, o único que algum portal responde por ícone).
- PRESENÇA (parser diz "sim"): o olho tem que ter dito "sim" —
  concordância exigida = 100%. Qualquer falha reprova o portal.
- Parser "nao" x olho "sim": contradição — investigada, não
  varrida. Se a citação do olho é a própria LEGENDA do portal
  (a palavra da legenda copiada como "prova" — o erro real da
  estação de Ueno, QUERO 101: o olho respondeu "sim" citando só
  o texto da legenda, e a regra do próprio olho proíbe legenda
  como prova), o caso é OLHO_ERRO_LEGENDA, com evidência — não
  conta contra o parser. Outra contradição é REAL e reprova.
- Parser "nao" x olho "nao_diz" = compatível (o olho não lê
  ícone; o portal publica o estado desligado, o olho silencia).

Habilita (com --write) somente se: amostra oficial >= 20
estações, presenças 100%, contradições reais = 0. Sem --write,
só imprime. Rodar de novo no futuro re-mede com a amostra maior
(ondas novas = mais estações lidas pelo olho).
"""

import json
import re
import sys
import unicodedata
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gabarito_kanto
import parser_icones

BASE = Path(__file__).resolve().parent
JST = timezone(timedelta(hours=9))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

# mesmos temas/marcas de hunter._PARSER_TEMAS (cópia curta pra o
# teste rodar sozinho, sem importar o hunter inteiro)
_TEMAS = (
    ("onsen", ("温泉", "入浴", "風呂", "onsen", "banho")),
    ("dog", ("ペット", "ドッグラン", "dog", "cachorro", "pet")),
    ("shachuhaku", ("車中泊", "shachuhaku", "car_sleep",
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
    """(oficiais, anulados): URL -> (nome, {tema: (verdict,
    quote)}, fonte, quando). A entrega mais recente vence."""
    out, anul = {}, {}

    def reg(url, nome, answers, criteria, fonte, quando, layer):
        host = urlparse(url or "").netloc.lower()
        if host not in parser_icones._PARSERS:
            return
        crit = {}
        for c in criteria or []:
            crit[c.get("id")] = c
        temas = {}
        for a in answers or []:
            c = crit.get(a.get("criterion"))
            if c is None:
                c = {"id": a.get("criterion"),
                     "label": a.get("label")}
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
    bloco = parser_icones._bloco(html, "ピクトグラム説明ここから",
                                 "ピクトグラム説明ここまで")
    return _squash(bloco)


def _novo_st(host):
    return {"portal": host, "testadas": 0, "fetch_falhou": 0,
            "presenca_total": 0, "presenca_ok": 0, "compativel": 0,
            "concorda_nao": 0, "olho_erro_legenda": [],
            "contradicoes": [], "presenca_falhas": [], "linhas": [],
            "anulados": []}


def mede():
    """Sombra fase 1 (2026-12-13): gabarito_kanto.coleta() fecha
    a amostra com o olho que ja existe (ondas do diretorio +
    entregas oficiais), com higiene e cheque de identidade.
    So o LIMPO entra no denominador; desconhecido, contaminado,
    olho-erro-legenda e identidade trocada sao listados fora."""
    host = "www.kanto-michinoeki.jp"
    st = _novo_st(host)
    st.update({"limpos": 0, "desconhecidos": 0, "fora": [],
               "identidade_falhas": [], "citacao_total": 0,
               "citacao_ok": 0})
    for row in gabarito_kanto.coleta():
        nome, url = row["nome"], row["url"]
        if row["classe"] != "limpo":
            if row["classe"] == "desconhecido":
                st["desconhecidos"] += 1
            st["fora"].append({**row})
            if row["classe"] == "olho_erro_legenda":
                st["olho_erro_legenda"].append(
                    {"estacao": nome, "url": url, "tema": "onsen",
                     "olho_quote": row["quote"],
                     "evidencia": row["motivo"]})
            continue
        try:
            html = _fetch(url)
        except Exception as e:
            st["fetch_falhou"] += 1
            st["linhas"].append(
                "  ?? %s: fetch falhou (%s)"
                % (nome, type(e).__name__))
            continue
        nome_pag = gabarito_kanto.nome_na_pagina(html)
        if not gabarito_kanto.identidade_ok(nome, nome_pag):
            st["identidade_falhas"].append(
                {"estacao": nome, "url": url,
                 "nome_na_pagina": nome_pag, "fonte": row["fonte"]})
            st["linhas"].append(
                "  -- %s: identidade trocada (pagina e %s), "
                "fora da amostra" % (nome, nome_pag))
            continue
        resp = {r["tema"]: r for r in parser_icones.parse_pagina(
            url, html, ignorar_portao=True)}
        r = resp.get("onsen")
        if r is None:
            st["linhas"].append(
                "  -- %s: parser calado (sem legenda/marcas)" % nome)
            continue
        st["testadas"] += 1
        st["limpos"] += 1
        partes = [x.strip() for x in r["quote"].split("／")
                  if x.strip()]
        st["citacao_total"] += 1
        if partes and all(x in html for x in partes):
            st["citacao_ok"] += 1
        pv, olho_v = r["verdict"], row["verdict"]
        if pv == "sim":
            st["presenca_total"] += 1
            if olho_v == "sim":
                st["presenca_ok"] += 1
                st["linhas"].append(
                    "  OK %s [onsen]: parser sim = gabarito sim"
                    % nome)
            else:
                st["presenca_falhas"].append(
                    {"estacao": nome, "url": url, "tema": "onsen",
                     "olho": olho_v, "olho_quote": row["quote"],
                     "fonte": row["fonte"]})
                st["linhas"].append(
                    "  XX %s [onsen]: parser sim x gabarito nao "
                    "- PRESENCA FALHOU" % nome)
        elif olho_v == "sim":
            st["contradicoes"].append(
                {"estacao": nome, "url": url, "tema": "onsen",
                 "olho_quote": row["quote"], "fonte": row["fonte"]})
            st["linhas"].append(
                "  XX %s [onsen]: parser nao x gabarito sim "
                "- CONTRADICAO REAL" % nome)
        else:
            st["concorda_nao"] += 1
            st["linhas"].append(
                "  OK %s [onsen]: parser nao = gabarito nao" % nome)
    return {host: st}


def veredito(st):
    return (st["testadas"] >= 20 and st["presenca_total"] >= 1
            and st["presenca_ok"] == st["presenca_total"]
            and not st["contradicoes"]
            and not st["presenca_falhas"])


def main():
    write = "--write" in sys.argv
    por_portal = mede()
    for host in sorted(por_portal):
        st = por_portal[host]
        print(f"== {host}")
        for ln in st["linhas"]:
            print(ln)
        conc = (st["presenca_ok"] + st["concorda_nao"])
        resumo = (
            "amostra limpa: testadas %d - presencas %d/%d - "
            "concorda-nao %d - concordancia %d/%d - citacao "
            "dupla %d/%d - divergencias opostas %d - fora da "
            "conta: desconhecidos %d, olho-erro-legenda %d, "
            "identidade trocada %d, fetch falhou %d"
            % (st["testadas"], st["presenca_ok"],
               st["presenca_total"], st["concorda_nao"], conc,
               st["testadas"], st["citacao_ok"],
               st["citacao_total"],
               len(st["presenca_falhas"]) + len(st["contradicoes"]),
               st["desconhecidos"], len(st["olho_erro_legenda"]),
               len(st["identidade_falhas"]), st["fetch_falhou"]))
        print("  " + resumo)
        ok = veredito(st)
        print("  PORTÃO: " + ("PASSA — pode habilitar" if ok
                              else "NÃO PASSA — fica desligado"))
        st["resumo"] = resumo
        st["passa"] = ok
    if write:
        path = BASE / "parser_portais.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for host in por_portal:
            st = por_portal[host]
            ficha = (data.get("portais") or {}).get(host)
            if not ficha:
                continue
            ficha["tested_n"] = st["testadas"]
            ficha["agreement"] = st["resumo"]
            ficha["enabled"] = bool(st["passa"])
            ficha["tested_em"] = datetime.now(JST).isoformat(
                timespec="seconds")
            ficha["divergencias_teste"] = (
                st["presenca_falhas"] + st["contradicoes"])
            ficha["olho_erro_legenda"] = st["olho_erro_legenda"]
            ficha["amostra_fora_da_conta"] = st["fora"]
            ficha["identidade_falhas"] = st["identidade_falhas"]
            ficha["citacao_dupla"] = "%d/%d" % (
                st["citacao_ok"], st["citacao_total"])
            ficha["motivo_fechado"] = (
                "" if st["passa"] else
                "portao nao passou na sombra: divergencia "
                "oposta real (icone ON inclui ashiyu; icone OFF "
                "nao ve banho anexo) - fica desligado")
        path.write_text(json.dumps(data, ensure_ascii=False,
                                   indent=1), encoding="utf-8")
        print("parser_portais.json atualizado pelo portão.")


if __name__ == "__main__":
    main()
