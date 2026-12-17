#!/usr/bin/env python3
"""
banhos/secao_cafes.py — a seção "Cafés com chuveiro" da
página pública dos banhos (diretorio/banhos.html).

Categoria própria da fatia (decisão do Fabricio, 2026-12-07):
internet cafés com chuveiro, SEPARADOS dos onsen na página —
a seção entra depois dos blocos de onsen, com o mesmo visual
(.qa, caixa do Karutaro, fonte+data+citação por fato).

Função pura: render(lugares, fichas) → (html, pulse_extra).
- lugares: entradas de banhos/fila-cafes.json;
- fichas: {id: ficha} das lojas lidas (tipo cafe_chuveiro).
Loja da fila ainda não lida entra SÓ como nome + site
oficial, sem veredito — igual à regra dos onsen.
Módulo autossuficiente (não importa banhos.montagem) pra o
engate na montagem ser mínimo e sem import circular.
"""

import html
from urllib.parse import quote as _quote

PREFS = [("山形県", "Yamagata"), ("福島県", "Fukushima"),
         ("茨城県", "Ibaraki"),
         ("新潟県", "Niigata"), ("長野県", "Nagano")]
PT_OF = dict(PREFS)

CAMPOS = ("chuveiro", "preco_chuveiro", "preco_pacote",
          "funcionamento_24h", "sala_privativa")


def _esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def _fmt_data(iso):
    if not iso:
        return ""
    parte = str(iso)[:10]
    a = parte.split("-")
    if len(a) == 3 and all(x.isdigit() for x in a):
        return f"{a[2]}/{a[1]}/{a[0]}"
    return str(iso)


def _evidencia(fato):
    """Linha de fonte de um fato (mesma regra da montagem):
    NAO_DIZ não tem evidência — devolve ''."""
    if not fato or fato.get("veredito") in (None, "NAO_DIZ"):
        return ""
    partes = []
    if fato.get("fonte"):
        partes.append(_esc(fato["fonte"]))
    if fato.get("url"):
        partes.append(
            f'<a href="{_esc(fato["url"])}" target="_blank" '
            f'rel="noopener">página oficial</a>')
    if fato.get("data"):
        partes.append("lido em " + _fmt_data(fato["data"]))
    linha = " · ".join(partes)
    if fato.get("trecho"):
        linha += f'<br>Trecho: 「{_esc(fato["trecho"])}」'
    return f'<div class="note">Fonte: {linha}</div>'


def _qa(pergunta, resposta, fato=None):
    return (f'<div><span class="q">{pergunta}</span><br>{resposta}'
            f'{_evidencia(fato)}</div>')


def _resp_chuveiro(fato):
    fato = fato or {}
    if fato.get("veredito") == "PODE":
        return ("<b>PODE</b> — a página oficial da loja anuncia "
                "chuveiro （シャワー).")
    if fato.get("veredito") == "NAO_PODE":
        return ("<b>NÃO PODE</b> — a página oficial da loja diz "
                "que não há chuveiro.")
    return ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não "
            "resolve o chuveiro.")


def _resp_preco_chuveiro(fato):
    fato = fato or {}
    if fato.get("veredito") == "PODE" and fato.get("valor") is not None:
        if fato["valor"] == 0:
            return ("<b>¥0 — gratuito</b>: a página oficial da "
                    "loja marca o chuveiro como gratuito "
                    "（シャワー無料）, pra quem está usando um "
                    "assento da loja.")
        return (f"<b>¥{int(fato['valor']):,}</b> — preço avulso "
                "do chuveiro publicado em texto na página "
                "oficial da loja.")
    return ("<b>NÃO DIZ</b> — a página oficial foi lida, mas o "
            "preço do chuveiro não está publicado em texto nela "
            "(tabela em imagem não conta).")


def _resp_preco_pacote(fato):
    fato = fato or {}
    if fato.get("veredito") == "PODE" and fato.get("valor") is not None:
        return (f"<b>¥{int(fato['valor']):,}</b> — o menor "
                "pacote (pack) com preço em texto na página "
                "oficial da loja.")
    return ("<b>NÃO DIZ</b> — nenhum pacote com preço em texto "
            "na página oficial (a tabela da rede é imagem).")


def _resp_24h(fato):
    fato = fato or {}
    if fato.get("veredito") == "PODE":
        return ("<b>PODE</b> — a página oficial declara esta "
                "loja 24 horas / ano inteiro （24時間営業・"
                "年中無休).")
    if fato.get("veredito") == "NAO_PODE":
        v = fato.get("valor")
        extra = f" ({_esc(v)})" if isinstance(v, str) else ""
        return (f"<b>NÃO PODE</b> — a página oficial publica "
                f"horário que não é 24h{extra}.")
    return ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não "
            "declara o horário desta loja de forma conclusiva.")


def _resp_privativa(fato):
    fato = fato or {}
    if fato.get("valor") == "TEM":
        return ("<b>TEM</b> — a página oficial anuncia sala "
                "privativa com chave （鍵付完全個室).")
    if fato.get("valor") == "NAO_TEM":
        return ("<b>NÃO TEM</b> — a página oficial diz que não "
                "há sala privativa.")
    return ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não "
            "resolve a sala privativa.")


def _selo(rotulo, texto, estado):
    return (f'<span class="selo selo-{estado}">'
            f'<span class="selo-rot">{rotulo}</span>'
            f'<span class="selo-val">{texto}</span></span>')


def _selos_loja(f):
    ch = f.get("chuveiro") or {}
    pc = f.get("preco_chuveiro") or {}
    pp = f.get("preco_pacote") or {}
    h24 = f.get("funcionamento_24h") or {}
    pv = f.get("sala_privativa") or {}
    def estado(fato):
        v = fato.get("veredito")
        return ("pode" if v == "PODE" else
                "nao" if v == "NAO_PODE" else "naodiz")
    selos = [_selo("Chuveiro",
                   "PODE" if ch.get("veredito") == "PODE" else
                   "NÃO PODE" if ch.get("veredito") == "NAO_PODE"
                   else "NÃO DIZ", estado(ch))]
    selos.append(_selo(
        "Chuveiro ¥",
        ("¥0 grátis" if pc.get("valor") == 0 else
         f"¥{int(pc['valor']):,}") if pc.get("veredito") == "PODE"
        and pc.get("valor") is not None else "NÃO DIZ", estado(pc)))
    selos.append(_selo(
        "Pacote",
        f"¥{int(pp['valor']):,}" if pp.get("veredito") == "PODE"
        and pp.get("valor") is not None else "NÃO DIZ", estado(pp)))
    selos.append(_selo("24 horas",
                       "PODE" if h24.get("veredito") == "PODE" else
                       "NÃO PODE" if h24.get("veredito") == "NAO_PODE"
                       else "NÃO DIZ", estado(h24)))
    selos.append(_selo("Privativa",
                       "TEM" if pv.get("valor") == "TEM" else
                       "NÃO TEM" if pv.get("valor") == "NAO_TEM"
                       else "NÃO DIZ",
                       "pode" if pv.get("valor") == "TEM" else
                       "nao" if pv.get("valor") == "NAO_TEM"
                       else "naodiz"))
    return "".join(selos)


def _romaji_loja(ficha_id):
    if not ficha_id or any(c.isdigit() for c in ficha_id):
        return ""
    partes = [p.capitalize() for p in ficha_id.split("-")]
    return " ".join(partes)


def _bloco_loja(ficha, lugar):
    f = ficha["ficha"]
    nome = ficha.get("nome") or (lugar or {}).get("nome") or ficha["id"]
    pref = ficha.get("prefeitura") or (lugar or {}).get("prefeitura") or ""
    muni = ficha.get("municipio") or (lugar or {}).get("municipio") or ""
    url_of = (lugar or {}).get("url_oficial") or (
        (ficha.get("fontes") or [None])[0])
    maps = ("https://www.google.com/maps/search/?api=1&query="
            + _quote(f"{nome} {pref}{muni}"))
    romaji = _romaji_loja(ficha["id"])
    pv = (f.get("sala_privativa") or {}).get("valor")
    pc = f.get("preco_chuveiro") or {}
    busca = _esc(f"{nome} {muni} {pref} {PT_OF.get(pref, '')} "
                 f"{romaji} cafe chuveiro".lower())
    h = [f'<article class="ficha" id="{_esc(ficha["id"])}" '
         f'data-busca="{busca}" data-dayuse="naodiz" '
         f'data-tatuagem="naodiz" '
         f'data-privativo="{"tem" if pv == "TEM" else "nao" if pv == "NAO_TEM" else "naodiz"}" '
         f'data-preco="{"sim" if pc.get("veredito") == "PODE" and pc.get("valor") is not None else "nao"}">']
    h.append(f'<h3 class="ficha-nome">{_esc(nome)}</h3>')
    if romaji:
        h.append(f'<div class="ficha-romaji">{_esc(romaji)}</div>')
    h.append(f'<div class="ficha-lugar">{_esc(muni)} · {_esc(pref)} '
             f'{_esc(PT_OF.get(pref, ""))} · '
             f'<a href="{_esc(maps)}" target="_blank" '
             f'rel="noopener">mapa →</a></div>')
    h.append(f'<div class="selos">{_selos_loja(f)}</div>')
    h.append(f'<div class="ficha-fonte">'
             f'<span class="camada">OFICIAL</span> lido em '
             f'{_fmt_data(ficha.get("gerado_em"))}</div>')
    h.append('<details class="evid"><summary>Evidências — fonte, '
             'data e citação de cada campo</summary>')
    h.append('<div class="qa">')
    h.append(_qa("Onde fica?",
                 f'{_esc(muni)} ({_esc(pref)}) — '
                 f'<a href="{_esc(maps)}" target="_blank" '
                 f'rel="noopener">Abrir no Google Maps →</a>'))
    if url_of:
        curto = url_of.replace("https://", "").replace("http://", "")
        h.append(_qa("Site oficial",
                     f'<a href="{_esc(url_of)}" target="_blank" '
                     f'rel="noopener">{_esc(curto)}</a>'))
    else:
        h.append(_qa("Site oficial",
                     "Não consta — a leitura partiu das fontes "
                     "guardadas na ficha."))
    h.append(_qa("Tem chuveiro?",
                 _resp_chuveiro(f.get("chuveiro")), f.get("chuveiro")))
    h.append(_qa("Quanto custa o chuveiro?",
                 _resp_preco_chuveiro(f.get("preco_chuveiro")),
                 f.get("preco_chuveiro")))
    h.append(_qa("E um pacote (pack) pra ficar?",
                 _resp_preco_pacote(f.get("preco_pacote")),
                 f.get("preco_pacote")))
    h.append(_qa("É 24 horas?",
                 _resp_24h(f.get("funcionamento_24h")),
                 f.get("funcionamento_24h")))
    h.append(_qa("Tem sala privativa （鍵付完全個室)?",
                 _resp_privativa(f.get("sala_privativa")),
                 f.get("sala_privativa")))
    h.append("</div>")
    lido = _fmt_data(ficha.get("gerado_em"))
    txt = (f"Ficha lida na página oficial da loja em {lido}: "
           "chuveiro, preço, 24h e sala privativa conferidos na "
           "fonte, com as citações guardadas. O que a página "
           "não diz, continua NÃO DIZ.")
    if ficha.get("duvidas"):
        txt += (" <b>Há divergência registrada nesta ficha</b> — "
                "os campos afetados ficam NÃO DIZ até a decisão "
                "do Jarbas.")
    h.append(f'<div class="comment"><div class="who">KARUTARO, '
             f'O CAÇADOR</div>{txt}</div>')
    h.append("</details></article>")
    return "\n".join(h)


def render(lugares, fichas):
    """(html_da_secao, pulse_extra). Sem fila de cafés,
    devolve ('', '') — a página fica só com os onsen."""
    if not lugares:
        return "", ""
    por_id = {c.get("id"): c for c in lugares}
    lidas = [fichas[i] for i in sorted(fichas) if i in por_id]
    na_fila = [c for c in lugares if c.get("id") not in fichas]
    pulse = (f" · cafés com chuveiro: <b>{len(lidas)} lida(s)</b> "
             f"de <b>{len(lugares)} lojas</b> na fila")

    corpo = ['<section class="prov" id="cafes">',
             '<div class="prov-head"><h2>Cafés com chuveiro — '
             'internet cafés （ネットカフェ)</h2>'
             '<a class="voltar" href="#indice">↑ províncias</a>'
             '</div>']
    corpo.append(
        '<div class="meta">Categoria própria: café com chuveiro '
        "é banho no sentido prático — quem dorme no carro, a "
        "qualquer hora. Só entram redes aprovadas no portão de "
        "termos da fatia (termos do site lidos + robots "
        "conferido); cada fato vem da página oficial da loja, "
        "com fonte e data.</div>")
    for pref, pt in PREFS:
        do_pref = [f for f in lidas if f.get("prefeitura") == pref]
        fila_pref = [c for c in na_fila if c.get("prefeitura") == pref]
        if not do_pref and not fila_pref:
            continue
        corpo.append(
            f'<h3 class="prov-sub" id="cafes-{pt.lower()}">'
            f'{_esc(pref)} {pt} — cafés</h3>')
        corpo.append(
            f'<div class="meta">{len(do_pref)} lida(s) · '
            f'{len(fila_pref)} na fila de leitura</div>')
        corpo.append('<div class="grade">')
        for f in do_pref:
            corpo.append(_bloco_loja(f, por_id.get(f["id"])))
        corpo.append("</div>")
        if fila_pref:
            corpo.append('<div class="fila-bloco">'
                         '<div class="meta">'
                         '<b>Na fila de leitura</b> — nome e site '
                         'oficial da lista pública; nenhum '
                         'veredito ainda:</div>')
            for c in fila_pref:
                link = ""
                if c.get("url_oficial"):
                    link = (f' · <a href="{_esc(c["url_oficial"])}" '
                            f'target="_blank" rel="noopener">site '
                            f'oficial</a>')
                corpo.append(
                    f'<div class="line">{_esc(c.get("nome"))} '
                    f'<span class="meta">{_esc(c.get("municipio"))}'
                    f'{link}</span></div>')
            corpo.append("</div>")
    corpo.append("</section>")
    return "\n".join(corpo), pulse
