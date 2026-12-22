#!/usr/bin/env python3
"""Proposta (frente frota+letreiro, 2026-12-15): atualiza o letreiro da
home a partir das MESMAS fontes que a sonda-fachada confere, para o
numero nunca mais divergir em silencio.

Fontes (identicas as da sonda):
- estacoes lidas/total: pulso de diretorio/michi-no-eki.html
  ("<b>N fichas</b>" / "<b>N lidas a fundo"), com reserva em
  diretorio/resumo.json (montadas/registro) se o pulso nao ler;
- banhos lidos: pulso de diretorio/banhos.html
  ("<b>N ficha(s) lida(s)</b>");
- fatos: dados/metricas.json (total_fatos).

Regras: se qualquer fonte nao ler, NAO escreve nada e sai 2 (numero
velho com data velha e honesto; numero inventado nao). So reescreve
os trechos do letreiro e do bloco .nums nas 3 linguas, com a data
de hoje (JST) carimbada. Pensado para rodar num workflow diario
(ex.: junto da sonda-fachada) e commitar so se algo mudou.

NAO executado contra o repo nesta frente (regra de seguranca +
parada 429); coordenador testa no Actions/vigia antes de ligar.
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))


def _num(t):
    if t is None:
        return None
    limpo = t.replace(".", "").replace(",", "").strip()
    return int(limpo) if limpo.isdigit() else None


def ler_fontes(raiz=RAIZ):
    est_html = (raiz / "diretorio/michi-no-eki.html").read_text(
        encoding="utf-8", errors="ignore")
    ban_html = (raiz / "diretorio/banhos.html").read_text(
        encoding="utf-8", errors="ignore")
    m_total = re.search(r"<b>([\d.,]+) fichas</b>", est_html)
    m_lidas = re.search(r"<b>([\d.,]+) lidas a fundo", est_html)
    m_ban = re.search(r"<b>([\d.,]+) ficha\(s\) lida\(s\)</b>", ban_html)
    est_lidas = _num(m_lidas.group(1)) if m_lidas else None
    est_total = _num(m_total.group(1)) if m_total else None
    if est_lidas is None or est_total is None:
        resumo = json.loads((raiz / "diretorio/resumo.json").read_text(
            encoding="utf-8"))
        est_lidas = est_lidas if est_lidas is not None else resumo.get("montadas")
        est_total = est_total if est_total is not None else resumo.get("registro")
    metricas = json.loads((raiz / "dados/metricas.json").read_text(
        encoding="utf-8"))
    return {
        "estacoes_lidas": est_lidas,
        "estacoes_total": est_total,
        "banhos_lidos": _num(m_ban.group(1)) if m_ban else None,
        "fatos": metricas.get("total_fatos"),
    }


def fmt(n, sep):
    return f"{n:,}".replace(",", sep)


def aplicar(html, lingua, v, hoje):
    """Devolve html novo ou levanta ValueError se algum trecho sumiu."""
    pt = lingua == "pt"
    sep = "." if pt else ","
    e, t, b, f = (v["estacoes_lidas"], v["estacoes_total"],
                  v["banhos_lidos"], v["fatos"])
    if lingua == "pt":
        trocas = [
            (r"<b><i>[\d.,]+</i> de [\d.,]+</b>",
             f"<b><i>{fmt(e, sep)}</i> de {fmt(t, sep)}</b>"),
            (r"(<b><i>)[\d.,]+(</i></b><small>banhos lidos)",
             rf"\g<1>{fmt(b, sep)}\g<2>"),
            (r"(<b><i>)[\d.,]+(</i></b><small>fatos verificados)",
             rf"\g<1>{fmt(f, sep)}\g<2>"),
            (r"<div><b>[\d.,]+</b><small>de [\d.,]+ estações lidas</small></div>",
             f"<div><b>{fmt(e, sep)}</b><small>de {fmt(t, sep)} estações lidas</small></div>"),
            (r"<div><b>[\d.,]+</b><small>banhos lidos</small></div>",
             f"<div><b>{fmt(b, sep)}</b><small>banhos lidos</small></div>"),
            (r"<div><b>[\d.,]+</b><small>fatos verificados</small></div>",
             f"<div><b>{fmt(f, sep)}</b><small>fatos verificados</small></div>"),
            (r"Números conferidos em \d{2}/\d{2}/\d{4}[^<]*",
             f"Números conferidos em {hoje:%d/%m/%Y} — estações e banhos "
             "do diretório, fatos de dados/metricas.json."),
        ]
    elif lingua == "en":
        trocas = [
            (r"<b><i>[\d.,]+</i> of [\d.,]+</b>",
             f"<b><i>{fmt(e, sep)}</i> of {fmt(t, sep)}</b>"),
            (r"(<b><i>)[\d.,]+(</i></b><small>baths read)",
             rf"\g<1>{fmt(b, sep)}\g<2>"),
            (r"(<b><i>)[\d.,]+(</i></b><small>verified facts)",
             rf"\g<1>{fmt(f, sep)}\g<2>"),
            (r"<div><b>[\d.,]+</b><small>of [\d.,]+ stations read</small></div>",
             f"<div><b>{fmt(e, sep)}</b><small>of {fmt(t, sep)} stations read</small></div>"),
            (r"<div><b>[\d.,]+</b><small>baths read</small></div>",
             f"<div><b>{fmt(b, sep)}</b><small>baths read</small></div>"),
            (r"<div><b>[\d.,]+</b><small>verified facts</small></div>",
             f"<div><b>{fmt(f, sep)}</b><small>verified facts</small></div>"),
            (r"Numbers checked on \d{4}-\d{2}-\d{2}[^<]*",
             f"Numbers checked on {hoje:%Y-%m-%d} — stations and baths "
             "from the directory, facts from dados/metricas.json."),
        ]
    else:  # ja
        trocas = [
            (r"<b>[\d.,]+件中 <i>[\d.,]+</i>件</b>",
             f"<b>{fmt(t, sep)}件中 <i>{fmt(e, sep)}</i>件</b>"),
            (r"(<b><i>)[\d.,]+(</i>件</b><small>お風呂)",
             rf"\g<1>{fmt(b, sep)}\g<2>"),
            (r"(<b><i>)[\d.,]+(</i>件</b><small>出典)",
             rf"\g<1>{fmt(f, sep)}\g<2>"),
            (r"<div><b>[\d.,]+</b><small>／道の駅[\d.,]+件</small></div>",
             f"<div><b>{fmt(e, sep)}</b><small>／道の駅{fmt(t, sep)}件</small></div>"),
            (r"<div><b>[\d.,]+</b><small>件のお風呂</small></div>",
             f"<div><b>{fmt(b, sep)}</b><small>件のお風呂</small></div>"),
            (r"<div><b>[\d.,]+</b><small>検証済み事実</small></div>",
             f"<div><b>{fmt(f, sep)}</b><small>検証済み事実</small></div>"),
            (r"\d{4}年\d{1,2}月\d{1,2}日確認[^<]*",
             f"{hoje.year}年{hoje.month}月{hoje.day}日確認 — "
             "駅数とお風呂は名鑑、事実数は dados/metricas.json 出典。"),
        ]
    for padrao, novo in trocas:
        html, n = re.subn(padrao, novo, html, count=1)
        if n != 1:
            raise ValueError(f"{lingua}: trecho nao achado: {padrao}")
    return html


MESES_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def aplicar_empresa(html, lingua, v, hoje):
    """Número de fatos da vitrine Empresas (EN/JP) a partir de
    dados/metricas.json. Nasceu em 2026-12-16: métricas subiram
    pra 6.787 e a vitrine seguia 6.545 — linguas-regenera
    vermelha pela suíte da carta. Número da venda nunca velho."""
    f = fmt(v["fatos"], ",")
    if lingua == "en":
        padrao = (r"<b>[\d.,]+</b><span>verified facts in the bank "
                  r"\([^)]*\)</span>")
        novo = (f"<b>{f}</b><span>verified facts in the bank "
                f"({MESES_EN[hoje.month - 1]} {hoje.day}, "
                f"{hoje.year})</span>")
    else:
        padrao = (r"<b>[\d.,]+</b><span>件の検証済み事実"
                  r"（[^）]*）</span>")
        novo = (f"<b>{f}</b><span>件の検証済み事実"
                f"（{hoje.year}年{hoje.month}月{hoje.day}日時点）"
                "</span>")
    html, n = re.subn(padrao, novo, html, count=1)
    if n != 1:
        raise ValueError(f"empresa/{lingua}: trecho nao achado")
    return html


def nao_regride(valores, casa_html):
    """Letreiro nunca anda pra tras (2026-12-23): quem publica
    numero (banhos, montagem) sincroniza o letreiro na mesma
    corrida, mas o checkout pode trazer fonte mais velha que o
    letreiro ja publicado por outra corrida — vale o maior."""
    m = re.search(r"<b><i>([\d.,]+)</i> de [\d.,]+</b>", casa_html)
    if m:
        valores["estacoes_lidas"] = max(
            valores["estacoes_lidas"] or 0, _num(m.group(1)) or 0)
    m = re.search(r"(<b><i>)([\d.,]+)(</i></b><small>banhos lidos)",
                  casa_html)
    if m:
        valores["banhos_lidos"] = max(
            valores["banhos_lidos"] or 0, _num(m.group(2)) or 0)
    return valores


def main():
    valores = ler_fontes()
    casa_pt = RAIZ / "casa/index.html"
    if casa_pt.exists():
        valores = nao_regride(
            valores, casa_pt.read_text(encoding="utf-8",
                                       errors="ignore"))
    faltando = [k for k, v in valores.items() if v is None]
    if faltando:
        print(f"NAO DIZ: fonte ilegivel {faltando}; nada escrito",
              file=sys.stderr)
        return 2
    hoje = datetime.now(JST).date()
    alvos = [("casa/index.html", "pt"), ("casa/en/index.html", "en"),
             ("casa/ja/index.html", "ja")]
    novos = {}
    for rel, lingua in alvos:  # primeiro calcula tudo; so depois escreve
        html = (RAIZ / rel).read_text(encoding="utf-8")
        novos[rel] = aplicar(html, lingua, valores, hoje)
    for rel, lingua in [("empresa/index.html", "en"),
                        ("empresa/ja/index.html", "ja")]:
        html = (RAIZ / rel).read_text(encoding="utf-8")
        novos[rel] = aplicar_empresa(html, lingua, valores, hoje)
    for rel, html in novos.items():
        (RAIZ / rel).write_text(html, encoding="utf-8")
    print("letreiro:", valores, "conferido em", hoje.isoformat())
    return 0


if __name__ == "__main__":
    sys.exit(main())
