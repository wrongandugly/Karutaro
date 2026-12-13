#!/usr/bin/env python3
"""Portão de confiança do parser de tabela + hash (fase 2).

Offline (padrão): unidade — estrutura antes de prosa, sanidade,
trecho-fonte, ambiguidade vira silêncio, hash só acorda o que
mudou, portão por template×campo desligado cala.

--sombra: mede contra o gabarito/olho existente, ao vivo:
- template estação: portal Hokkaido (www.hokkaido-michinoeki.jp),
  campo horario, gabarito = hours de diretorio/wave-hokkaido.json
  (resumo do olho; concordância = toda faixa do gabarito está na
  célula estruturada; oposta = nenhuma faixa bate);
- template banho: ficha oficial (contexto banho), campos
  horario/preco_banho, gabarito = banhos/fichas/*.json
  (horario_day_use/preco_adulto com URL oficial).

Portão por template×campo (promoção nunca do parser inteiro):
divergência oposta ZERO, concordância ≥98% do gabarito (silêncio
conta contra), citação verbatim 100% das respostas, economia
medida (campos resolvidos sem olho + bytes da página × trecho).
--write grava o resultado em parser_tabela_templates.json:
enabled=true só pra fatia que passar; reprovada fica em sombra
com o motivo. Sem --write, só imprime.
"""

import glob
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
import urllib.request
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parser_tabela as PT

BASE = Path(__file__).resolve().parent
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 Chrome/126.0 Safari/537.36")


def _ok(cond, msg):
    if not cond:
        raise AssertionError(msg)


def teste_unidade():
    html = """<html><body>
    <p>営業時間は9時から17時です（prosa — não entra）</p>
    <table>
    <tr><th>開館時間</th><td>9：00～17：00</td></tr>
    <tr><th>休館日</th><td>毎週月曜日</td></tr>
    <tr><th>住所</th><td>三笠市岡山1056番地1</td></tr>
    </table>
    <dl><dt>入浴料</dt><dd>大人650円 小中学生300円</dd></dl>
    </body></html>"""
    campos = PT.campos_da_pagina("https://exemplo.jp/", html,
                                 contexto="banho")
    _ok(campos["horario"]["detalhe"]["faixas"] == [(540, 1020)],
        campos)
    _ok(campos["preco_banho"]["detalhe"]["preco_adulto"] == 650,
        campos)
    _ok(campos["folga"]["valor_texto"] == "毎週月曜日", campos)
    for c in campos.values():
        if isinstance(c, dict):
            _ok(c["trecho"] in html, "trecho fora do HTML")

    # prosa sem linha rotulada = silêncio (NÃO DIZ preservado)
    so_prosa = "<p>営業時間 9:00～17:00 入浴料 大人800円</p>"
    _ok(PT.campos_da_pagina("https://exemplo.jp/", so_prosa,
                            contexto="banho") == {}, "prosa vazou")

    # sanidade: preço sem marcador de adulto cala; faixa torta cala
    sem_marcador = ("<table><tr><th>入浴料</th>"
                    "<td>300円</td></tr></table>")
    c = PT.campos_da_pagina("https://exemplo.jp/", sem_marcador,
                            contexto="banho")
    _ok("preco_banho" not in c, c)
    faixa_torta = ("<table><tr><th>営業時間</th>"
                   "<td>25:99～99:00</td></tr></table>")
    c = PT.campos_da_pagina("https://exemplo.jp/", faixa_torta)
    _ok("horario" not in c, c)

    # ambiguidade: mesmo campo, valores diferentes = silêncio
    ambiguo = ("<table><tr><th>営業時間</th><td>9:00～17:00</td></tr>"
               "<tr><th>開館時間</th><td>10:00～18:00</td></tr>"
               "</table>")
    c = PT.campos_da_pagina("https://exemplo.jp/", ambiguo)
    _ok("horario" not in c and c.get("_ambiguos"), c)

    # hash: página igual = zero releitura; menu mudou = zero;
    # célula mudou = só aquele rótulo
    est = PT.estado_da_pagina(html)
    _ok(PT.decidir_releitura(html, est)["mudou"] is False, "hash igual")
    com_banner = html.replace("<body>", "<body><div>banner novo</div>")
    _ok(PT.decidir_releitura(com_banner, est)["mudou"] is False,
        "ruído fora da tabela acordou o olho")
    mudou = html.replace("9：00～17：00", "9：00～18：00")
    d = PT.decidir_releitura(mudou, est)
    _ok(d["mudou"] and d["rotulos_mudados"] == ["開館時間"], d)
    _ok(PT.decidir_releitura(html, None)["mudou"] is True, "sem estado")

    # portão: template/campo desligado cala na leitura promovida
    _ok(PT.ler("https://desconhecido.jp/", html) == {},
        "host fora de template respondeu")
    print("ok — unidade: estrutura, sanidade, trecho, ambiguidade, "
          "hash e portão")


def _fetch(url, cache_dir):
    cache_dir.mkdir(exist_ok=True)
    p = cache_dir / (hashlib.md5(url.encode()).hexdigest() + ".html")
    if p.exists():
        return p.read_text(encoding="utf-8")
    req = urllib.request.Request(
        url, headers={"User-Agent": UA,
                      "Accept-Language": "ja,en;q=0.8"})
    raw = urllib.request.urlopen(req, timeout=40).read()
    texto = None
    for enc in ("utf-8", "cp932", "euc_jp"):
        try:
            texto = raw.decode(enc)
            break
        except Exception:
            continue
    if texto is None:
        texto = raw.decode("utf-8", "replace")
    p.write_text(texto, encoding="utf-8")
    time.sleep(0.4)
    return texto


def _norm(s):
    return re.sub(r"[\s　・「」『』]", "",
                  unicodedata.normalize("NFKC", s or "")) \
        .replace("道の駅", "")


def _veredito_faixas(gab, fx):
    gab, fx = set(map(tuple, gab)), set(map(tuple, fx))
    if gab and gab <= fx:
        return "concorda"
    if gab and not (gab & fx):
        return "oposta"
    return "parcial"


def sombra(cache_dir):
    """Mede os dois templates contra o gabarito. Devolve
    {template: {campo: {n, concorda, oposta, parcial, silencio,
    erro, citacao_ok, citacao_n, bytes_paginas, bytes_trechos,
    divergencias:[...]}}}"""
    res = {}

    def balde(template, campo):
        return res.setdefault(template, {}).setdefault(campo, {
            "n": 0, "concorda": 0, "oposta": 0, "parcial": 0,
            "silencio": 0, "erro": 0, "citacao_ok": 0,
            "citacao_n": 0, "bytes_paginas": 0, "bytes_trechos": 0,
            "divergencias": []})

    # template estação — portal Hokkaido, campo horario
    wave = json.loads((BASE / "diretorio" / "wave-hokkaido.json")
                      .read_text(encoding="utf-8"))
    for st in wave["stations"]:
        url = st.get("source") or ""
        if "hokkaido-michinoeki" not in url or not st.get("hours"):
            continue
        b = balde("estacao-hokkaido", "horario")
        b["n"] += 1
        gab = PT.faixas_horario(st["hours"].replace("–", "〜")
                                .replace("—", "〜")
                                .replace("-", "〜"))
        try:
            html = _fetch(url, cache_dir)
        except Exception as e:
            b["erro"] += 1
            b["divergencias"].append(
                {"nome": st["name"], "url": url,
                 "tipo": "erro:" + type(e).__name__})
            continue
        b["bytes_paginas"] += len(html)
        if _norm(st["name"]) not in _norm(PT._texto(html)):
            b["erro"] += 1
            b["divergencias"].append(
                {"nome": st["name"], "url": url,
                 "tipo": "identidade_nao_confere"})
            continue
        c = PT.campos_da_pagina(url, html).get("horario")
        if not c:
            b["silencio"] += 1
            continue
        b["citacao_n"] += 1
        b["citacao_ok"] += 1 if c["trecho"] in html else 0
        b["bytes_trechos"] += len(c["trecho"])
        v = _veredito_faixas(gab, c["detalhe"]["faixas"])
        b[v] += 1
        if v != "concorda":
            b["divergencias"].append(
                {"nome": st["name"], "url": url, "tipo": v,
                 "gabarito": st["hours"],
                 "parser": c["valor_texto"][:160]})

    # template banho — ficha oficial, horario + preco_banho
    for f in sorted(glob.glob(str(BASE / "banhos" / "fichas"
                                  / "*.json"))):
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        for campo_gab, campo in (("horario_day_use", "horario"),
                                 ("preco_adulto", "preco_banho")):
            v = (d.get("ficha") or {}).get(campo_gab) or {}
            if v.get("valor") is None or not v.get("url"):
                continue
            b = balde("banho-ficha-oficial", campo)
            b["n"] += 1
            try:
                html = _fetch(v["url"], cache_dir)
            except Exception as e:
                b["erro"] += 1
                b["divergencias"].append(
                    {"nome": d["nome"], "url": v["url"],
                     "tipo": "erro:" + type(e).__name__})
                continue
            b["bytes_paginas"] += len(html)
            campos = PT.campos_da_pagina(v["url"], html,
                                         contexto="banho")
            c = campos.get(campo)
            if c is None and campo == "horario":
                c = campos.get("horario_banho")
            if not c:
                b["silencio"] += 1
                continue
            b["citacao_n"] += 1
            b["citacao_ok"] += 1 if c["trecho"] in html else 0
            b["bytes_trechos"] += len(c["trecho"])
            if campo == "preco_banho":
                p = c["detalhe"].get("preco_adulto")
                ver = "concorda" if p == v["valor"] else "oposta"
            else:
                ver = _veredito_faixas(
                    PT.faixas_horario(str(v["valor"])),
                    c["detalhe"]["faixas"])
            b[ver] += 1
            if ver != "concorda":
                b["divergencias"].append(
                    {"nome": d["nome"], "url": v["url"],
                     "tipo": ver, "gabarito": v["valor"],
                     "parser": c["valor_texto"][:160]})
    return res


def portao(b):
    """(passou, motivo) — oposta zero, concordância ≥98%,
    citação 100%, economia medida (trecho << página)."""
    if b["n"] == 0:
        return False, "sem amostra"
    conc = b["concorda"] / b["n"]
    if b["oposta"] > 0:
        return False, "divergencia oposta: %d" % b["oposta"]
    if conc < 0.98:
        return False, "concordancia %.1f%% < 98%%" % (conc * 100)
    if b["citacao_n"] == 0 or b["citacao_ok"] != b["citacao_n"]:
        return False, "citacao nao e 100%"
    if b["bytes_trechos"] >= b["bytes_paginas"]:
        return False, "economia nao medida"
    return True, "portao ok"


def gravar(res, hoje):
    cfg_path = BASE / "parser_tabela_templates.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) \
        if cfg_path.exists() else {"templates": {}}
    for template, campos in res.items():
        t = cfg["templates"].setdefault(template, {"campos": {}})
        for campo, b in campos.items():
            passou, motivo = portao(b)
            conc = (b["concorda"] / b["n"] * 100) if b["n"] else 0
            t["campos"][campo] = {
                "enabled": passou,
                "sombra_em": hoje,
                "amostra": b["n"],
                "concordancia_pct": round(conc, 1),
                "opostas": b["oposta"],
                "parciais": b["parcial"],
                "silencios": b["silencio"],
                "erros": b["erro"],
                "citacao": "%d/%d" % (b["citacao_ok"],
                                      b["citacao_n"]),
                "economia": ("trechos %d de %d bytes de pagina"
                             % (b["bytes_trechos"],
                                b["bytes_paginas"])),
                "motivo": motivo,
                "divergencias": b["divergencias"][:20],
            }
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False,
                                   indent=1), encoding="utf-8")
    return cfg


if __name__ == "__main__":
    teste_unidade()
    if "--sombra" in sys.argv:
        from datetime import datetime, timezone, timedelta
        hoje = datetime.now(timezone(timedelta(hours=9))) \
            .date().isoformat()
        cache = Path(os.environ.get(
            "PARSER_TABELA_CACHE", "/tmp/parser-tabela-cache"))
        res = sombra(cache)
        for template, campos in res.items():
            for campo, b in campos.items():
                passou, motivo = portao(b)
                print(template, campo, "n=%d" % b["n"],
                      "concorda=%d oposta=%d parcial=%d "
                      "silencio=%d erro=%d" % (
                          b["concorda"], b["oposta"], b["parcial"],
                          b["silencio"], b["erro"]),
                      "citacao=%d/%d" % (b["citacao_ok"],
                                         b["citacao_n"]),
                      "PROMOVE" if passou else "SOMBRA: " + motivo)
                for dv in b["divergencias"][:10]:
                    print("  ", dv)
        if "--write" in sys.argv:
            gravar(res, hoje)
            print("gravado em parser_tabela_templates.json")
