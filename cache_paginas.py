#!/usr/bin/env python3
"""Cache de paginas de portal do Karutaro (pacote velocidade A, item 2).

Os portais regionais de michi-no-eki (Kanto, Tohoku, Hokkaido...)
servem paginas-INDICE e de LEGENDA caras de baixar e re-analisar:
a tabela de links das estacoes de uma provincia inteira, a legenda
dos icones, etc. O mapa de sites oficiais (mapa_sites.py) e o parser
de icones (parser_icones.py) precisam dessas tabelas toda hora.

Este modulo guarda SO o resultado ja extraido dessas paginas (a
tabela de links nome->url), num JSON commitado no repo
(cache-portais.json) — nunca o HTML inteiro. Entrada:

    {url: {"fetched_at": ISO-UTC, "sha": sha256 do payload,
           "data": payload JSON (a tabela extraida)}}

TTL de 7 dias: entrada vencida e refeita na proxima consulta e
APAGADA na proxima gravacao (o arquivo se poda sozinho e fica
pequeno). Se a rede falhar e existir entrada vencida, devolve a
vencida — tabela velha de portal muda devagar e e melhor que nada.
"""
import hashlib
import json
import os
import threading
from datetime import datetime, timedelta, timezone

ARQUIVO = "cache-portais.json"
TTL_DIAS = 7
_LOCK = threading.Lock()


def _agora():
    return datetime.now(timezone.utc)


def _caminho(base):
    return os.path.join(base, ARQUIVO)


def carregar(base="."):
    """Le o cache do disco; qualquer problema = cache vazio."""
    try:
        with open(_caminho(base), encoding="utf-8") as f:
            dados = json.load(f)
        return dados if isinstance(dados, dict) else {}
    except Exception:
        return {}


def _vencida(entrada, agora=None):
    try:
        quando = datetime.fromisoformat(entrada["fetched_at"])
    except Exception:
        return True
    return (agora or _agora()) - quando > timedelta(days=TTL_DIAS)


def podar(cache, agora=None):
    """Remove as entradas vencidas (chamado em toda gravacao)."""
    agora = agora or _agora()
    return {u: e for u, e in cache.items() if not _vencida(e, agora)}


def gravar(base, cache):
    """Grava o cache ja podado. Devolve quantas entradas ficaram."""
    cache = podar(cache)
    with open(_caminho(base), "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=1, sort_keys=True)
    return len(cache)


def obter(url, buscar, extrair, base="."):
    """Devolve o payload extraido de `url` — do cache se fresco.

    buscar(url) -> html (str); extrair(html) -> payload JSON-avel.
    Sem entrada fresca: busca, extrai, guarda e devolve. Se a busca
    falhar e houver entrada vencida, devolve a vencida.
    """
    with _LOCK:
        cache = carregar(base)
        entrada = cache.get(url)
        if entrada is not None and not _vencida(entrada):
            return entrada.get("data")
    try:
        html = buscar(url)
        payload = extrair(html)
    except Exception:
        if entrada is not None:
            return entrada.get("data")
        raise
    sha = hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True)
        .encode("utf-8")).hexdigest()
    with _LOCK:
        cache = carregar(base)
        cache[url] = {"fetched_at": _agora().isoformat(timespec="seconds"),
                      "sha": sha, "data": payload}
        gravar(base, cache)
    return payload


def estatisticas(base="."):
    cache = carregar(base)
    agora = _agora()
    frescas = sum(1 for e in cache.values() if not _vencida(e, agora))
    return {"entradas": len(cache), "frescas": frescas,
            "vencidas": len(cache) - frescas}
