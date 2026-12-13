#!/usr/bin/env python3
"""Gabarito da amostra Kanto (fase 1, 2026-12-13).

Fecha a amostra do portao do parser de icones / molde Kanto
(teste_parser.py / teste_molde.py) com evidencia do olho que ja
existe no repo, sem gastar olho novo:

1. Ondas do diretorio (diretorio/wave-*.json das provincias do
   portal Kanto): veredito de banho por estacao, lido pelo olho
   na pagina oficial da estacao. A URL do portal vem do cadastro
   (cadastro-michi.json), casada por provincia + nome.
2. Entregas oficiais (results-*.json / facts.json, camada
   oficial) com URL do portal, como antes.

HIGIENE (desconhecido sai desconhecido, nunca "mais parecido"):
- banho.tem=True sem tipo='onsen' = DESCONHECIDO (pode ser
  chuveiro/ashiyu; nao vira sim no gabarito).
- olho 'nao_diz' = DESCONHECIDO, fora do denominador.
- gabarito 'sim' cuja citacao e so o termo da legenda
  (ex.: o termo japones de "instalacao onsen") =
  OLHO_ERRO_LEGENDA, fora da conta: a legenda nao e marca da
  estacao (regra antiga do portao).
- gabarito 'sim' cuja citacao nomeia OUTRA estacao (colagem de
  paginas) = CONTAMINADO, fora da conta.
- IDENTIDADE: o nome na tabela da pagina do portal tem que ser
  o da estacao esperada; URL que hoje aponta pra outra estacao
  sai da amostra, listada, nao vira divergencia.
- Conflito sim x nao entre fontes pra mesma estacao =
  CONTAMINADO, fora da conta.

So o LIMPO (gabarito sim/nao) entra no denominador do portao:
amostra >= 20, presencas 100%, zero divergencias opostas.
Medicao de 2026-12-13: o portao NAO passa - icone ON inclui
estacao so com ashiyu (banho de pe nao e banho) e icone OFF
nao ve banho em predio anexo; numeros em parser_portais.json
/ molde_portais.json.
"""

import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent
HOST = "www.kanto-michinoeki.jp"

_PREFS = {
    "ibaraki": "茨城県", "tochigi": "栃木県", "gunma": "群馬県",
    "saitama": "埼玉県", "chiba": "千葉県", "toquio": "東京都",
    "kanagawa": "神奈川県", "yamanashi": "山梨県",
    "nagano": "長野県",
}
_LEGENDA_TERMOS = {"温泉施設", "温泉", "onsen"}
_TEMAS = (
    ("onsen", ("温泉", "入浴", "風呂", "onsen", "banho")),
    ("dog", ("ペット", "ドッグラン", "dog", "cachorro", "pet")),
    ("shachuhaku", ("車中泊", "shachuhaku", "car_sleep",
                    "pernoit", "pernoite")),
)


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = re.sub(r"[\s　・「」『』]", "", s)
    return s.replace("道の駅", "")


def _squash(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = re.sub(r"\s+", "", s).lower()
    return re.sub(r"[、。・,.:;!?:：；！？「」『』\[\]\"'“”‘’]",
                  "", s)


def _tema(c):
    partes = [str(c.get("id") or ""), str(c.get("label") or ""),
              str(c.get("ask_jp") or "")]
    partes += [str(k) for k in (c.get("keywords") or [])]
    alvo = " ".join(partes).lower()
    for tema, marcas in _TEMAS:
        if any(m in alvo for m in marcas):
            return tema
    return None


def _higiene(nome, verdict, quote, nomes=()):
    """(classe, motivo): limpo | desconhecido |
    olho_erro_legenda | contaminado."""
    if verdict not in ("sim", "nao"):
        return "desconhecido", "olho disse %r" % (verdict,)
    if verdict == "sim":
        q = _squash(quote)
        if q in {_squash(t) for t in _LEGENDA_TERMOS}:
            return ("olho_erro_legenda",
                    "citacao e so o termo da legenda, nao marca "
                    "desta estacao")
        qn = norm(quote)
        for outro in nomes:
            if len(outro) >= 4 and outro in qn and \
                    outro not in norm(nome):
                return ("contaminado",
                        "citacao nomeia outra estacao: " + outro)
    return "limpo", ""


def coleta(base=BASE):
    """Linhas do gabarito: [{nome, url, verdict, quote, fonte,
    classe, motivo}] - uma por estacao (URL do portal)."""
    por_url = {}
    nomes = []

    def reg(nome, url, verdict, quote, fonte):
        if urlparse(url or "").netloc.lower() != HOST:
            return
        if "map_single" not in (url or ""):
            return
        classe, motivo = _higiene(nome, verdict, quote, nomes)
        nova = {"nome": nome, "url": url, "verdict": verdict,
                "quote": quote or "", "fonte": fonte,
                "classe": classe, "motivo": motivo}
        velha = por_url.get(url)
        if velha is None:
            por_url[url] = nova
            return
        if velha["classe"] == "limpo" and classe == "limpo" and \
                velha["verdict"] != verdict:
            velha["classe"] = "contaminado"
            velha["motivo"] = (
                "conflito entre fontes: %s=%s x %s=%s"
                % (velha["fonte"], velha["verdict"], fonte, verdict))
        elif velha["classe"] != "limpo" and classe == "limpo":
            por_url[url] = nova

    try:
        cadastro = json.loads(
            (base / "cadastro-michi.json").read_text(
                encoding="utf-8"))
    except Exception:
        cadastro = []
    nomes.extend(norm(x.get("name")) for x in cadastro
                 if HOST in (x.get("url") or ""))
    idx = {(x.get("pref"), norm(x.get("name"))): x
           for x in cadastro if HOST in (x.get("url") or "")}
    for slug, pref in _PREFS.items():
        path = base / "diretorio" / ("wave-%s.json" % slug)
        try:
            d = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        for st in d.get("stations") or []:
            m = idx.get((pref, norm(st.get("name"))))
            if not m:
                continue
            banho = st.get("banho") or {}
            tem, tipo = banho.get("tem"), banho.get("tipo")
            if tem is True and tipo == "onsen":
                verdict = "sim"
            elif tem is False:
                verdict = "nao"
            elif tem is True:
                verdict = "desconhecido_sem_tipo"
            else:
                continue
            quotes = st.get("quotes") or {}
            reg(st.get("name"), m["url"], verdict,
                quotes.get("onsen") or quotes.get("banho") or "",
                "diretorio/wave-%s.json" % slug)

    def reg_entrega(url, nome, answers, criteria, fonte, layer):
        if layer != "oficial":
            return
        crit = {c.get("id"): c for c in criteria or []}
        for a in answers or []:
            c = crit.get(a.get("criterion")) or {
                "id": a.get("criterion"), "label": a.get("label")}
            if _tema(c) == "onsen":
                reg(nome, url, a.get("verdict"),
                    a.get("quote") or "", fonte)

    for f in sorted(base.glob("results-*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        for p in d.get("places") or []:
            reg_entrega(p.get("url"), p.get("name"),
                        p.get("answers"), d.get("criteria"),
                        f.name, p.get("layer"))
    facts = base / "facts.json"
    if facts.exists():
        try:
            for r in json.loads(facts.read_text(encoding="utf-8")):
                reg_entrega(r.get("url"), r.get("name"),
                            r.get("answers"), r.get("criteria"),
                            "facts.json", r.get("layer"))
        except Exception:
            pass
    return [por_url[u] for u in sorted(por_url)]


def identidade_ok(nome_esperado, nome_pagina):
    """Nome da tabela da pagina (sem a leitura entre parenteses)
    e o da estacao esperada?"""
    limpo = re.sub(r"（.*）$", "", nome_pagina or "")
    return bool(limpo) and norm(limpo) == norm(nome_esperado)


def nome_na_pagina(html):
    """Nome da estacao na tabela de informacoes da pagina do
    portal (linha do nome), ou '' se nao houver."""
    m = re.search(r"<th>道の駅名</th>\s*<td>([^<]+)</td>",
                  html or "")
    return m.group(1).strip() if m else ""
