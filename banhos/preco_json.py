#!/usr/bin/env python3
"""Rota DETERMINÍSTICA de preços pelo JSON oficial da rede —
o degrau do meio da escada de preço dos cafés (aprovado pelo
Fabricio, 2026-12-09; descoberta do construtor do leitor de
imagem, registrada no gabarito dele).

A escada do `preco_pacote` dos cafés (banhos/cafes.py):
1. TEXTO da página oficial (o extrator determinístico);
2. JSON OFICIAL da rede (este módulo — só 快活CLUB);
3. IMAGEM da tabela (banhos/preco_imagem.py — o olho).
O JSON vem ANTES do olho: é texto estruturado da própria
rede, determinístico e sem custo de cota de visão.

O fato (provado no gabarito): a 快活CLUB publica, pra cada
loja, o JSON que alimenta a tabela de preços renderizada
por JS na página oficial — https://www.kaikatsu.jp/public/
<código>.json, onde o código é o da URL oficial da loja
(/shop/detail/<código>.html). Os campos *_taxfee são os
preços COM imposto （税込）, no padrão da ficha.

O JSON é uma LISTA de tabelas (revisões de preço). Quem
escolhe a tabela vigente é o JS oficial da loja
(common/js/shop_detail.js, lido pelo construtor em
2026-12-09): a PRIMEIRA tabela com janela
[start_date+start_time, end_date+end_time] contendo AGORA
vence; a tabela SEM data é a reserva (fallback) quando
nenhuma janela contém agora; sem nenhuma das duas, o site
esconde a área de preços (loja sem tabela = sem fato aqui).
`seleciona_registro` replica essa regra à risca — nada de
"menor entre as tabelas" (a reserva pode ser a tabela
ANTIGA, mais barata: misturar as duas fabricaria um preço
que a loja não pratica mais).

NUNCA CHUTA, como o resto da fatia:
- loja que não mapeia com certeza (rede/URL fora do padrão
  快活CLUB, ou shop_code do JSON diferente do código da
  URL) = degrau pulado, sem fato;
- JSON fora do ar, ilegível ou em formato inesperado =
  cai pro degrau seguinte (a imagem), sem fato e sem
  derrubar a leitura da loja;
- a guarda do ACRÉSCIMO vale aqui: a anotação oficial de
  fim de semana ('土日・祝日はパック料金に220円が加算され
  ます') entra nas linhas como fragmento e é o extrator
  quem a descarta (fragmento com 加算 não é pacote) — o
  220円 do acréscimo nunca vira "menor pacote";
- DIVERGÊNCIA com a página: se algum texto oficial da
  loja carrega preço de pacote (pelo MESMO casamento do
  extrator, mas SEM o filtro de pergunta — FAQ que responde
  o preço em texto é evidência) com menor valor diferente
  do valor do JSON, o campo fica NÃO DIZ + dúvida: duas
  fontes oficiais da mesma loja dizendo preços diferentes
  é a divergência clássica da fatia, e NÃO cai pro olho —
  a imagem é parte da mesma página divergente.

Quem extrai o preço das linhas é o MESMO extrator
determinístico dos cafés (injetado pelo chamador), sobre
fragmentos que espelham as linhas da tabela renderizada
("3時間パック 650円"). O fato nasce com citação: URL do
JSON + o fragmento-linha que sustenta o número (o
validador de procedência dos cafés confere, igual ao
texto), marcado com leitura="json_oficial".

Gabarito: banhos/gabarito_preco_json.json — as 14 lojas
da frota, com verdade de campo por leitura direta dos
JSONs crus + a regra de seleção do JS oficial.
"""

import json
import re
from datetime import datetime
from zoneinfo import ZoneInfo

from analise.motor import busca

_RE_LOJA = re.compile(r"kaikatsu\.jp/shop/detail/(\d+)\.html$")
_CATEGORIAS = ("open", "booth", "amuse", "private")
_DIAS = ("weekday", "weekend")
_NOITES = (("night8", None), ("nightA", "night_pack_A_time"),
           ("nightB", "night_pack_B_time"), ("nightC", "night_pack_C_time"))


def codigo_loja(loja):
    """O código da loja 快活CLUB a partir da URL oficial da
    ficha ('.../shop/detail/20389.html' -> '20389'). Fora
    do padrão (outra rede, outra URL) = None: sem mapa
    certo, o degrau não força nada."""
    if (loja.get("rede") or "") != "kaikatsu-club":
        return None
    m = _RE_LOJA.search(loja.get("url_oficial") or "")
    return m.group(1) if m else None


def url_json(codigo):
    return f"https://www.kaikatsu.jp/public/{codigo}.json"


# ------------------------------------------------------------------
# Seleção da tabela vigente (a regra do JS oficial da loja)
# ------------------------------------------------------------------

def _instante(data, hora):
    """'20260720' + '235500' -> datetime. Formato fora do
    esperado = None (formato mudou: não chuta)."""
    d = (data or "").strip()
    h = ((hora or "").strip() or "000000").ljust(6, "0")[:6]
    if not d:
        return None
    try:
        return datetime.strptime(d + h, "%Y%m%d%H%M%S")
    except ValueError:
        return None


def seleciona_registro(doc, codigo, agora=None):
    """A tabela vigente do JSON, pela regra do shop_detail.js
    oficial: a primeira tabela DATADA cuja janela contém
    `agora` vence; a tabela SEM data é a reserva; nenhuma
    das duas = None (o site esconde os preços).

    Trava de mapeamento: TODOS os registros precisam trazer
    shop_code == código da URL — um JSON de outra loja (ou
    em formato novo) não vira fato de ninguém."""
    if not isinstance(doc, list) or not doc:
        return None
    try:
        cod = int(codigo)
    except (TypeError, ValueError):
        return None
    for reg in doc:
        if not isinstance(reg, dict) or reg.get("shop_code") != cod:
            return None
    agora = agora or datetime.now(ZoneInfo("Asia/Tokyo")).replace(
        tzinfo=None)
    reserva = None
    for reg in doc:
        if not (reg.get("start_date") or "").strip():
            reserva = reg
            continue
        ini = _instante(reg.get("start_date"), reg.get("start_time"))
        fim = _instante(reg.get("end_date"), reg.get("end_time"))
        if ini is None:
            return None  # data ilegível: formato mudou, não chuta
        if ini <= agora and (fim is None or agora <= fim):
            return reg
    return reserva


# ------------------------------------------------------------------
# As linhas da tabela (fragmentos pro MESMO extrator)
# ------------------------------------------------------------------

def _inteiro(v):
    return v if isinstance(v, int) and v > 0 else None


def linhas_do_registro(reg):
    """Fragmentos que espelham as linhas da tabela
    renderizada: '<n>時間パック <preço>円' por categoria ×
    dia (平日/土日) × duração, mais os pacotes da noite e as
    anotações oficiais. A anotação do acréscimo de fim de
    semana entra DE PROPÓSITO: é o extrator, com a guarda
    do 加算, quem a descarta — a guarda vale neste degrau
    como vale no texto e na imagem."""
    frags = []
    for chave in ("annotation_weekend_1", "annotation_weekend_2"):
        texto = (reg.get(chave) or "").strip()
        if texto:
            frags.append(texto)
    for dia in _DIAS:
        for cat in _CATEGORIAS:
            for chave, v in reg.items():
                m = re.fullmatch(
                    rf"{cat}_{dia}_(\d+)h_taxfee", chave)
                if m and _inteiro(v) is not None:
                    frags.append(f"{m.group(1)}時間パック {v:,}円")
            for sufixo, chave_horas in _NOITES:
                v = _inteiro(reg.get(f"{cat}_{dia}_{sufixo}_taxfee"))
                if v is None:
                    continue
                horas = 8 if chave_horas is None else reg.get(chave_horas)
                if isinstance(horas, int) and horas > 0:
                    frags.append(f"ナイト{horas}時間パック {v:,}円")
                else:
                    frags.append(f"ナイトパック {v:,}円")
    return list(dict.fromkeys(frags))


# ------------------------------------------------------------------
# Divergência com a página (o casamento do extrator, sem o
# filtro de pergunta — FAQ que responde o preço é evidência)
# ------------------------------------------------------------------

_RE_PACOTE = re.compile(
    r"[^。]{0,28}?パック[^。]{0,24}?"
    r"(\d{1,3}(?:,\d{3})|\d{3,5})\s*円")


def _valores_pacote_pagina(paginas):
    """{valor: (fragmento, url)} dos preços de pacote em
    TEXTO nas páginas oficiais já lidas — o mesmo regex de
    banhos/cafes.py::_extrai_preco_pacote, com a mesma
    guarda do 加算, mas SEM descartar fragmento de
    pergunta: a resposta do FAQ é texto oficial da loja e,
    se diz outro preço, é divergência de verdade."""
    valores = {}
    for url, frags in paginas:
        for fr in frags:
            if "パック" not in fr or "円" not in fr:
                continue
            if "加算" in fr:
                continue
            for m in _RE_PACOTE.finditer(fr):
                v = int(m.group(1).replace(",", ""))
                valores.setdefault(v, (fr, url))
    return valores


# ------------------------------------------------------------------
# A leitura pelo JSON (o degrau)
# ------------------------------------------------------------------

def ler_preco_json(loja, paginas, extrator, buscar_fn=None,
                   agora=None):
    """Tenta o menor pacote pelo JSON oficial da rede.

    loja: a entrada da fila dos cafés. paginas: as MESMAS
    páginas já lidas por texto [(url, fragmentos)] — servem
    só à checagem de divergência. extrator: o determinístico
    dos cafés (cafes._extrai_preco_pacote). buscar_fn: a
    busca contada da ficha (Orcamento.buscar); o padrão é a
    escada da casa (analise/motor/busca.buscar).

    Devolve (fato_ou_None, duvidas, divergiu):
    - fato None + divergiu False = degrau sem fato, a
      escada segue (imagem);
    - divergiu True = JSON e página oficial divergem: o
      campo fica NÃO DIZ com a dúvida, e a escada PARA
      (a imagem é parte da página divergente)."""
    codigo = codigo_loja(loja)
    if codigo is None:
        return None, [], False
    url = url_json(codigo)
    buscar_fn = buscar_fn or busca.buscar
    try:
        res = buscar_fn(url)
        texto = res["texto"]
    except Exception:
        return None, [], False  # JSON fora do ar: próximo degrau
    try:
        doc = json.loads(texto)
    except Exception:
        return None, [], False  # formato inesperado: idem
    reg = seleciona_registro(doc, codigo, agora)
    if reg is None:
        return None, [], False  # sem tabela vigente: idem
    frags = linhas_do_registro(reg)
    if not frags:
        return None, [], False
    fato, duv = extrator([(url, frags)])
    if fato.get("veredito") == "NAO_DIZ":
        return None, duv, False
    valores_pag = _valores_pacote_pagina(paginas)
    if valores_pag:
        menor_pag = min(valores_pag)
        if menor_pag != fato["valor"]:
            _fr, url_pag = valores_pag[menor_pag]
            return None, [{
                "campo": "preco_pacote",
                "motivo": "preço do JSON oficial diverge do "
                          "preço em texto na página oficial "
                          "da loja",
                "valores": [fato["valor"], menor_pag],
                "fontes": [url, url_pag]}], True
    fato["leitura"] = "json_oficial"
    fato["fonte_json"] = url
    if res.get("via"):
        fato["via_busca"] = res["via"]
    if res.get("foto_em"):
        fato["foto_em"] = res["foto_em"]
    return fato, duv, False
