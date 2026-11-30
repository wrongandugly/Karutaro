#!/usr/bin/env python3
"""Molde do portal Kanto (Karutaro, 2026-11-30) — nível 2 do
programa de aceleração: generaliza o parser de ícones.

O parser_icones.py lê UMA marca estruturada (o pictograma do
onsen). Este molde lê a FICHA INTEIRA da estação no portal
www.kanto-michinoeki.jp, porque a página da estação é um molde
(template) fixo:

- bloco de pictogramas da estação (<!-- ピクト表示ここから -->):
  um <li> por facilidade, facilityN_on.jpg (tem) / facilityN_off.jpg
  (não tem), com title=nome da facilidade;
- a legenda (<!-- ピクトグラム説明ここから -->): os MESMOS
  pictogramas nomeados, na mesma página — é metade da prova;
- a tabela de informações da estação (<table class="table02">):
  道の駅名 / 所在地 / 電話番号 / 駐車場 / ホームページ.

O que o molde EXTRAI (extrair_ficha): TODOS os pictogramas com
estado, e o bloco de informações (nome, endereço, telefone,
estacionamento, homepage — e horário SE a tabela um dia tiver
essa linha; nas páginas reais de 2026-11-30 ela NÃO tem: a
extração devolve horario=None, sem inventar).

O que o molde RESPONDE como veredito (respostas) — só onde o
significado é IDÊNTICO ao que o olho responde hoje:

- onsen (温泉施設, facility5): presença sim/nao pelo estado do
  pictograma. É enumeração explícita e completa (toda facilidade
  da legenda aparece pra toda estação, com estado marcado), o
  mesmo fundamento do parser de ícones. Preço NUNCA é do molde.
- pernoite no carro (tema shachuhaku): SÓ a partir de um campo
  RVパーク explícito — pictograma nomeado RVパーク na legenda +
  marca da estação, ou linha RVパーク na tabela de informações.
  (Um RVパーク é, por definição publicada, um espaço pra dormir
  no carro — foi assim que o olho respondeu 'sim' no QUERO 120
  citando a página do RVパーク.) Marca ON / campo presente =
  'sim'. Marca OFF ou campo ausente = SILÊNCIO (nao_diz do olho):
  ausência de RVパーク NÃO é proibição publicada de pernoite —
  nunca 'nao' por ausência. 'nao' só com campo negativo explícito
  (ex.: linha RVパーク com 不可/禁止 no valor).
  LEVANTAMENTO 2026-11-30: o portal Kanto NÃO tem pictograma de
  RVパーク na legenda (são 18, nenhum RV) nem a expressão RVパーク
  ou 車中泊 em nenhuma das 22 páginas amostradas de todas as
  províncias do portal — então, hoje, este mapa nunca dispara no
  Kanto. Ele existe pronto pro dia em que o portal publicar o
  campo, e o portão (teste_molde.py) o mantém desligado.
- cachorro/dog run: NÃO há pictograma de cachorro na legenda do
  Kanto e as páginas amostradas não citam ペット/ドッグラン —
  o molde CALA nesse critério (a lacuna fica registrada, não
  preenchida com chute).
- preço: NUNCA. fechamento/reforma: NUNCA.

CONFIANÇA (o molde tem portão e arquivo PRÓPRIOS — não mexe no
portão do parser de ícones):

1. Só responde critério HABILITADO em molde_portais.json. Um
   critério só habilita passando no portão de confiança
   (teste_molde.py): amostra >= 20 estações já lidas pelo olho
   na camada oficial, 100% de concordância nas PRESENÇAS e zero
   contradições reais — por critério, não por portal.
2. Sem o bloco da legenda NA PÁGINA, silêncio total.
3. A citação de cada resposta é a prova conferível: a fatia da
   legenda que define o símbolo + a fatia da marca da estação
   (ou a fatia da linha da tabela, pro campo RVパーク), verbatim
   do HTML. O hunter passa cada fatia pela mesma coleira
   (_quote_ok) das citações do olho e do parser.
4. Divergência molde×olho em produção NUNCA se resolve em
   silêncio: o hunter registra em 'molde_divergencias' da
   entrega, e 2+ divergências do mesmo critério numa entrega
   DESLIGAM só aquele critério em molde_portais.json
   (desativa_criterio) — a dúvida escala pro Jarbas.
"""

import json
import re
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent
CONFIG_PATH = BASE / "molde_portais.json"

_CACHE = {"mtime": None, "data": None}

KANTO_HOST = "www.kanto-michinoeki.jp"

# Título da legenda -> tema que o hunter reconhece (os mesmos
# temas de hunter._PARSER_TEMAS / _tema_do_criterio).
TEMA_ONSEN = "onsen"
TEMA_PERNOITE = "shachuhaku"
TITULO_ONSEN = "温泉施設"
TITULOS_RV = ("RVパーク", "RVパーク施設", "ＲＶパーク")

_LEGENDA_RE = re.compile(
    r"<li>(<img src=\"[^\"]*?facility(\d+)_on\.jpg\" "
    r"title=\"([^\"]+)\">)([^<]*)</li>")
_MARCA_RE = re.compile(
    r"(<img src=\"[^\"]*?facility(\d+)_(on|off)\.jpg\" "
    r"title=\"([^\"]+)\">)")
_LINHA_RE = re.compile(
    r"<tr>\s*<th>([^<]+)</th>\s*<td>(.*?)</td>\s*</tr>",
    re.DOTALL)
_TAG_RE = re.compile(r"<[^>]+>")

# Linha da tabela -> campo da ficha. 営業時間/開館時間 entram no
# mapa prontos, mas nas páginas reais do Kanto (2026-11-30) a
# tabela NÃO tem linha de horário: o campo fica None.
_INFO_CAMPOS = {
    "道の駅名": "nome",
    "所在地": "endereco",
    "電話番号": "telefone",
    "駐車場": "estacionamento",
    "ホームページ": "homepage",
    "営業時間": "horario",
    "開館時間": "horario",
    "利用時間": "horario",
}
_NEG_RV = ("不可", "禁止", "ありません", "なし", "無し", "不可用")


def _config():
    """molde_portais.json com cache por mtime (a auto-desconfiança
    pode atualizar o arquivo no meio do turno)."""
    try:
        mtime = CONFIG_PATH.stat().st_mtime
        if _CACHE["mtime"] != mtime:
            _CACHE["data"] = json.loads(
                CONFIG_PATH.read_text(encoding="utf-8"))
            _CACHE["mtime"] = mtime
        return _CACHE["data"] or {}
    except Exception:
        return {}


def config_portal(host):
    data = _config()
    return (data.get("portais") or {}).get((host or "").lower())


def criterio_habilitado(host, tema):
    """O critério (tema) está habilitado pro portal? Exige a
    ficha do portal ligada E o critério ligado — os dois nascem
    desligados e só o portão liga."""
    cfg = config_portal(host)
    if not cfg or not cfg.get("enabled"):
        return False
    crit = (cfg.get("criterios") or {}).get(tema) or {}
    return bool(crit.get("enabled"))


def desativa_criterio(host, tema, motivo):
    """Auto-desconfiança por critério: desliga SÓ o mapeamento
    daquele tema em molde_portais.json (os outros critérios do
    molde não pagam pela briga de um). Nunca levanta exceção —
    desligar é o caminho seguro."""
    host = (host or "").lower()
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        ficha = (data.get("portais") or {}).get(host)
        if not ficha:
            return False
        crit = (ficha.get("criterios") or {}).get(tema)
        if not crit or not crit.get("enabled"):
            return False
        crit["enabled"] = False
        crit["auto_desativado"] = motivo
        CONFIG_PATH.write_text(
            json.dumps(data, ensure_ascii=False, indent=1),
            encoding="utf-8")
        _CACHE["mtime"] = None
        return True
    except Exception:
        return False


def _bloco(html, abre, fecha):
    i = html.find(abre)
    if i < 0:
        return ""
    j = html.find(fecha, i)
    return html[i:j] if j > i else html[i:i + 12000]


def _texto(html_frag):
    return _TAG_RE.sub("", html_frag or "").strip()


def extrair_ficha(url, html):
    """A ficha estruturada da estação, sem veredito nenhum:
    {"portal", "facilidades": [{numero, titulo, estado}],
     "info": {nome, endereco, telefone, estacionamento,
              homepage, horario}}.
    Fora do portal Kanto ou sem legenda/marcas íntegras, devolve
    None (a página fugiu do molde conhecido). Os campos de info
    são ENRIQUECIMENTO (endereço/horário de ficha), nunca
    veredito de critério."""
    if not html:
        return None
    host = urlparse(url or "").netloc.lower()
    if host != KANTO_HOST:
        return None
    legenda_html = _bloco(html, "ピクトグラム説明ここから",
                          "ピクトグラム説明ここまで")
    if not legenda_html:
        return None  # sem legenda na página: fora do molde
    legenda = {}  # numero -> (titulo, fatia da legenda)
    for m in _LEGENDA_RE.finditer(legenda_html):
        titulo, texto = m.group(3), (m.group(4) or "").strip()
        if texto and texto != titulo:
            continue  # legenda inconsistente neste item
        legenda[m.group(2)] = (titulo, m.group(0))
    if not legenda:
        return None
    estacao_html = _bloco(html, "ピクト表示ここから",
                          "ピクト表示ここまで")
    if not estacao_html:
        return None
    marcas = {}  # numero -> (estado, titulo, fatia)
    for m in _MARCA_RE.finditer(estacao_html):
        marcas[m.group(2)] = (m.group(3), m.group(4), m.group(1))
    # O bloco da estação é a enumeração completa da legenda: se
    # os conjuntos não batem, a página fugiu do formato — fora.
    if set(marcas) != set(legenda):
        return None
    facilidades = []
    for numero in sorted(legenda, key=lambda n: int(n)):
        titulo, _fl = legenda[numero]
        estado, titulo_marca, _fm = marcas[numero]
        if titulo_marca != titulo:
            continue
        facilidades.append({"numero": int(numero),
                            "titulo": titulo,
                            "estado": estado})
    info = {"nome": None, "endereco": None, "telefone": None,
            "estacionamento": None, "homepage": None,
            "horario": None}
    vistos = set()
    for m in _LINHA_RE.finditer(html):
        campo = _INFO_CAMPOS.get(m.group(1).strip())
        if not campo or campo in vistos:
            continue  # a página repete a tabela (PC/celular)
        vistos.add(campo)
        info[campo] = _texto(m.group(2)) or None
    return {"portal": KANTO_HOST, "facilidades": facilidades,
            "info": info,
            "_legenda": legenda, "_marcas": marcas}


def _respostas_da_ficha(ficha, html):
    """Vereditos crus (sem portão) a partir da ficha + HTML:
    [{"tema", "verdict", "quote", "portal"}]."""
    out = []
    legenda, marcas = ficha["_legenda"], ficha["_marcas"]
    # --- onsen: pictograma 温泉施設 (presença, nunca preço) ---
    for numero, (titulo, fatia_legenda) in legenda.items():
        if titulo != TITULO_ONSEN:
            continue
        estado, _tm, fatia_marca = marcas[numero]
        out.append({
            "tema": TEMA_ONSEN,
            "verdict": "sim" if estado == "on" else "nao",
            "quote": fatia_legenda + " ／ " + fatia_marca,
            "portal": KANTO_HOST,
        })
    # --- pernoite: SÓ campo RVパーク explícito ---
    rv_resp = None
    for numero, (titulo, fatia_legenda) in legenda.items():
        if titulo not in TITULOS_RV:
            continue
        estado, _tm, fatia_marca = marcas[numero]
        if estado == "on":
            rv_resp = {
                "tema": TEMA_PERNOITE, "verdict": "sim",
                "quote": fatia_legenda + " ／ " + fatia_marca,
                "portal": KANTO_HOST}
        # marca OFF = silêncio (ausência não é proibição)
    if rv_resp is None:
        for m in _LINHA_RE.finditer(html or ""):
            if "RV" not in m.group(1) and "ＲＶ" not in m.group(1):
                continue
            valor = _texto(m.group(2))
            if not valor:
                continue
            if any(n in valor for n in _NEG_RV):
                # campo negativo EXPLÍCITO publicado: aí sim, nao
                rv_resp = {"tema": TEMA_PERNOITE, "verdict": "nao",
                           "quote": m.group(0),
                           "portal": KANTO_HOST}
            else:
                rv_resp = {"tema": TEMA_PERNOITE, "verdict": "sim",
                           "quote": m.group(0),
                           "portal": KANTO_HOST}
            break
    if rv_resp is not None:
        out.append(rv_resp)
    # cachorro/dog run: sem pictograma nem campo no Kanto —
    # silêncio por desenho (lacuna registrada no docstring).
    # preço e fechamento: nunca, por desenho.
    return out


def respostas(url, html, ignorar_portao=False):
    """Respostas do molde pra página de uma estação:
    [{"tema", "verdict", "quote", "portal"}]. Fora do Kanto,
    sem ficha íntegra, ou com o critério desligado em
    molde_portais.json, o molde cala naquele critério — o olho
    lê, como sempre. ignorar_portao=True é só do portão de
    confiança (mede o molde antes de habilitar)."""
    ficha = extrair_ficha(url, html)
    if ficha is None:
        return []
    brutas = _respostas_da_ficha(ficha, html)
    if ignorar_portao:
        return brutas
    return [r for r in brutas
            if criterio_habilitado(KANTO_HOST, r["tema"])]


# Nome simétrico ao parser_icones.parse_pagina, pro hunter tratar
# os dois pela mesma forma.
parse_pagina = respostas
