#!/usr/bin/env python3
"""Parser de ícones dos portais de 道の駅 (Karutaro, 2026-11-30).

O olho (LLM) é o gargalo da caça de fatos: cada leitura de página
custa cota diária. Mas alguns portais oficiais publicam a ficha da
estação em MARCAS ESTRUTURADAS — pictogramas com estado ligado/
desligado — acompanhadas da LEGENDA que define cada pictograma.
Isso é regra, não interpretação: dá pra ler sem o olho.

CONFIANÇA (condição do Fabricio — "tem que deixar confiável"):

1. Só responde em portal HABILITADO em parser_portais.json. Um
   portal só habilita passando no portão de confiança
   (teste_parser.py): amostra de estações JÁ lidas pelo olho, com
   100% de concordância nos vereditos de PRESENÇA e zero
   contradições reais. Portal sem legenda publicada nem entra.
2. Ícone NUNCA responde preço (o preço do banho continua do olho)
   e NUNCA responde fechamento/reforma.
3. Sem o bloco da legenda NA PÁGINA, silêncio total — a legenda é
   metade da prova.
4. A citação de cada resposta é a prova conferível por um humano:
   a fatia da legenda que define o símbolo + a fatia da marca da
   estação, copiadas verbatim do HTML. O hunter passa as duas
   fatias pela mesma coleira (_quote_ok) das citações do olho.
5. Estado "desligado" (off) só vira veredito "nao" porque o bloco
   do portal é uma enumeração EXPLÍCITA e completa: toda
   facilidade da legenda aparece para toda estação, com o estado
   marcado — é o equivalente à célula negativa de uma tabela
   ○/×. Facilidade que NÃO aparece no bloco = silêncio (nao_diz
   do olho), nunca "nao".
6. Divergência parser×olho em produção NUNCA se resolve em
   silêncio: o hunter registra em 'parser_divergencias' da
   entrega, e 2+ divergências do mesmo portal numa entrega
   DESLIGAM o portal aqui (desativa_portal) — a dúvida escala
   pro Jarbas em vez de acumular.

Levantamento dos portais (2026-11-30, páginas reais no relatório
do teste): só o portal Kanto (www.kanto-michinoeki.jp) tem
pictogramas + legenda publicada na página da estação. Tohoku não
publica facilidades; Hokuriku é app JS sem HTML aproveitável;
Hokkaido/CBR/KKR/CGR são prosa; QSR tem pictogramas mas nenhuma
legenda em texto; SKR marca por classe CSS ('inactive') sem
legenda publicada do significado — os dois últimos ficam
registrados em parser_portais.json como NÃO habilitados.
"""

import json
import re
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent
PORTAIS_PATH = BASE / "parser_portais.json"

_CACHE = {"mtime": None, "data": None}


def _portais():
    """parser_portais.json com cache por mtime (o arquivo pode ser
    atualizado pela auto-desconfiança no meio do turno)."""
    try:
        mtime = PORTAIS_PATH.stat().st_mtime
        if _CACHE["mtime"] != mtime:
            _CACHE["data"] = json.loads(
                PORTAIS_PATH.read_text(encoding="utf-8"))
            _CACHE["mtime"] = mtime
        return _CACHE["data"] or {}
    except Exception:
        return {}


def config_portal(host):
    """A ficha do portal em parser_portais.json, ou None."""
    data = _portais()
    return (data.get("portais") or {}).get((host or "").lower())


def portal_habilitado(host):
    cfg = config_portal(host)
    return bool(cfg and cfg.get("enabled"))


def desativa_portal(host, motivo):
    """Auto-desconfiança: desliga o portal no parser_portais.json
    (o workflow grava o arquivo junto com a entrega). Nunca
    levanta exceção — desligar é o caminho seguro."""
    host = (host or "").lower()
    try:
        data = json.loads(PORTAIS_PATH.read_text(encoding="utf-8"))
        ficha = (data.get("portais") or {}).get(host)
        if not ficha or not ficha.get("enabled"):
            return False
        ficha["enabled"] = False
        ficha["auto_desativado"] = motivo
        PORTAIS_PATH.write_text(
            json.dumps(data, ensure_ascii=False, indent=1),
            encoding="utf-8")
        _CACHE["mtime"] = None
        return True
    except Exception:
        return False


# ----------------------------------------------------------------
# Portal Kanto (www.kanto-michinoeki.jp)
#
# Página da estação (map_single.php) traz:
# - o bloco da estação <!-- ピクト表示ここから --> ... <!-- ピクト
#   表示ここまで -->: um <li> por facilidade, com
#   <img src=".../picto/facilityN_on.jpg" title="NOME"> (tem) ou
#   facilityN_off.jpg (não tem);
# - a legenda <!-- ピクトグラム説明ここから --> ...: os mesmos
#   pictogramas em _on com o nome da facilidade ao lado.
#
# Mapa legenda -> tema (SÓ presença):
# - 温泉施設 -> onsen. O critério das ondas pergunta "tem banho?"
#   no rótulo e o preço no ask_jp: o parser responde o VEREDITO de
#   presença; preço continua sendo do olho (nas outras camadas).
# - 宿泊施設 e キャンプ場等 NÃO são 車中泊 (dormir no carro é
#   outra coisa — estação com camping pode proibir pernoite no
#   estacionamento): sem mapa, o parser cala nesse critério.
# - Não há pictograma de cachorro/dog run na legenda: silêncio.
KANTO_HOST = "www.kanto-michinoeki.jp"
KANTO_TEMAS = {"温泉施設": "onsen"}

_LEGENDA_RE = re.compile(
    r"<li>(<img src=\"[^\"]*?facility(\d+)_on\.jpg\" "
    r"title=\"([^\"]+)\">)([^<]*)</li>")
_MARCA_RE = re.compile(
    r"(<img src=\"[^\"]*?facility(\d+)_(on|off)\.jpg\" "
    r"title=\"([^\"]+)\">)")


def _bloco(html, abre, fecha):
    i = html.find(abre)
    if i < 0:
        return ""
    j = html.find(fecha, i)
    return html[i:j] if j > i else html[i:i + 12000]


def _parse_kanto(html):
    legenda_html = _bloco(html, "ピクトグラム説明ここから",
                          "ピクトグラム説明ここまで")
    if not legenda_html:
        return []  # sem legenda na página: silêncio (regra 3)
    legenda = {}  # numero -> (titulo, fatia da legenda)
    for m in _LEGENDA_RE.finditer(legenda_html):
        titulo, texto = m.group(3), (m.group(4) or "").strip()
        if texto and texto != titulo:
            continue  # legenda inconsistente neste item: não usa
        legenda[m.group(2)] = (titulo, m.group(0))
    if not legenda:
        return []
    estacao_html = _bloco(html, "ピクト表示ここから",
                          "ピクト表示ここまで")
    if not estacao_html:
        return []
    marcas = {}  # numero -> (estado, titulo, fatia)
    for m in _MARCA_RE.finditer(estacao_html):
        marcas[m.group(2)] = (m.group(3), m.group(4), m.group(1))
    # O bloco da estação é a enumeração completa da legenda:
    # se o conjunto de facilidades não bate com o da legenda, a
    # página fugiu do formato conhecido — silêncio total.
    if set(marcas) != set(legenda):
        return []
    out = []
    for numero, (titulo, fatia_legenda) in legenda.items():
        tema = KANTO_TEMAS.get(titulo)
        if not tema:
            continue
        estado, titulo_marca, fatia_marca = marcas[numero]
        if titulo_marca != titulo:
            continue  # marca não bate com a legenda: não usa
        out.append({
            "tema": tema,
            "verdict": "sim" if estado == "on" else "nao",
            "quote": fatia_legenda + " ／ " + fatia_marca,
            "portal": KANTO_HOST,
        })
    return out


_PARSERS = {KANTO_HOST: _parse_kanto}


def parse_pagina(url, html, ignorar_portao=False):
    """Respostas do parser para a página de uma estação:
    [{"tema", "verdict", "quote", "portal"}]. Fora de portal
    habilitado (ou sem legenda/marcas), lista vazia — o olho lê
    tudo, como sempre. ignorar_portao=True é só do teste de
    confiança (mede o portal antes de habilitar)."""
    if not html:
        return []
    host = urlparse(url or "").netloc.lower()
    fn = _PARSERS.get(host)
    if fn is None:
        return []
    if not ignorar_portao and not portal_habilitado(host):
        return []
    try:
        return fn(html)
    except Exception:
        return []
