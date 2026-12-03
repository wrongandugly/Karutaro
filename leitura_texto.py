#!/usr/bin/env python3
"""Leitura de TEXTO das ondas de estações (Karutaro, 2026-12-03).

Nível 3 da aceleração das leituras (depois do parser de ícones
e do molde Kanto): a PASSADA DE TEXTO. O olho é o gargalo da
caça de fatos, mas muita página oficial de estação resolve os
critérios em PROSA com marcador literal inequívoco — ペット同伴 ×,
車中泊禁止, 日帰り温泉あります. Isso é regra, não interpretação:
dá pra ler sem o olho, e o olho só é chamado pros critérios que
o texto não resolveu (o hunter monta 'restantes' como faz pros
outros resolvedores).

CONFIANÇA (as mesmas coleiras dos irmãos mais velhos):

1. As regras vivem em leitor/marcadores.py: marcador literal
   inequívoco ou SILÊNCIO. Menção sem marcador não é prova;
   marcador dos dois lados (sim e nao) pro mesmo tema na
   página é conflito = silêncio; frase interrogativa não é
   afirmação. Fechamento e preço NUNCA são desta passada.
2. A citação de cada resposta é a frase da página, copiada
   verbatim — o hunter passa pela mesma coleira (_quote_ok)
   das citações do olho e do parser.
3. A passada só roda onde o PILOTO manda: o hunter consulta
   leitura_texto_piloto.json (os números de QUERO da fatia) —
   fora da fatia, o comportamento da frota é o de sempre, bit a
   bit. Promover = ampliar a fatia, com o portão do piloto
   (leitor/PILOTO.md) verde.
4. Divergência texto×olho em produção NUNCA se resolve em
   silêncio: o hunter registra em 'texto_divergencias' da
   entrega, e 2+ divergências do mesmo (portal, tema) numa
   entrega DESLIGAM o tema naquele portal aqui
   (desativa_tema, em texto_portais.json) — a dúvida escala
   pro Jarbas em vez de acumular.
"""

import json
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent

try:
    import sys
    if str(BASE) not in sys.path:
        sys.path.insert(0, str(BASE))
    from leitor import marcadores as _marcadores
except Exception:  # núcleo fora do ar = olho lê tudo, como sempre
    _marcadores = None

PORTAIS_PATH = BASE / "texto_portais.json"
_CACHE = {"mtime": None, "data": None}


def _portais():
    """texto_portais.json com cache por mtime (a
    auto-desconfiança pode atualizar no meio do turno)."""
    try:
        mtime = PORTAIS_PATH.stat().st_mtime
        if _CACHE["mtime"] != mtime:
            _CACHE["data"] = json.loads(
                PORTAIS_PATH.read_text(encoding="utf-8"))
            _CACHE["mtime"] = mtime
        return _CACHE["data"] or {}
    except Exception:
        return {}


def tema_habilitado(host, tema):
    """O tema está ligado neste portal? (Default: ligado; a
    auto-desconfiança desliga (portal, tema) específicos.)"""
    ficha = (_portais().get("portais") or {}).get(
        (host or "").lower())
    if not ficha:
        return True
    return tema not in (ficha.get("temas_desativados") or [])


def desativa_tema(host, tema, motivo):
    """Auto-desconfiança: desliga (portal, tema) em
    texto_portais.json (o workflow grava o arquivo junto com a
    entrega). Nunca levanta exceção — desligar é o caminho
    seguro. Devolve True se desligou."""
    host = (host or "").lower()
    try:
        try:
            data = json.loads(
                PORTAIS_PATH.read_text(encoding="utf-8"))
        except Exception:
            data = {"portais": {}}
        portais = data.setdefault("portais", {})
        ficha = portais.setdefault(host, {})
        temas = ficha.setdefault("temas_desativados", [])
        if tema in temas:
            return False
        temas.append(tema)
        ficha["auto_desativado"] = motivo
        PORTAIS_PATH.write_text(
            json.dumps(data, ensure_ascii=False, indent=1),
            encoding="utf-8")
        _CACHE["mtime"] = None
        return True
    except Exception:
        return False


def respostas(url, texto):
    """Respostas da passada de texto pra ESTA página:
    [{"tema", "verdict", "quote", "portal"}] — a mesma forma
    que o parser de ícones e o molde entregam pro hunter.
    Silêncio (lista vazia) é o comportamento normal: sem
    marcador inequívoco, o olho lê, como sempre."""
    if _marcadores is None or not texto:
        return []
    host = urlparse(url or "").netloc.lower()
    out = []
    for r in _marcadores.resolver(texto):
        if not tema_habilitado(host, r["tema"]):
            continue
        out.append({"tema": r["tema"], "verdict": r["verdict"],
                    "quote": r["quote"], "portal": host})
    return out
