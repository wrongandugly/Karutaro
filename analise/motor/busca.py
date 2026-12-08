#!/usr/bin/env python3
"""Camada de busca do analista (compartilhada por todos os escritores).

Regras da casa:
- OTA se lê com fetch comum (urllib) e, quando a página é
  bloqueada ou montada por JS, pelo leitor Jina (x-return-format:
  html devolve o HTML renderizado, que os adaptadores parseiam
  deterministicamente). NENHUM olho (LLM) é chamado nesta camada.
- Terceira rota (2026-12-08): quando direto e Jina batem na
  muralha anti-robô do site (provado na Nasteview Yunoyama:
  direto 403 e Jina devolvendo a página de espera do Cloudflare),
  vale a foto mais recente da página no Arquivo da Internet
  (web.archive.org) — é a página oficial NA DATA DA FOTO, e a
  resposta carrega a procedência (via="arquivo", foto_em) pra
  quem chama registrar. Sem foto boa, a falha original é a que
  sobe — a rota nova nunca esconde o motivo antigo.
- Educação (politeness): no mínimo ANALISTA_INTERVALO_SEG segundos
  (padrão 4) entre dois pedidos ao mesmo host, por processo. As
  filas são fatiadas por escritor e os lotes são curtos — o teto
  agregado da frota está no README da sala de análise.
- Cache por corrida: cada URL buscada é gravada em analise/cache/
  (não versionado) e relida dentro da mesma corrida.
- Falha é honesta: quem chama decide estacionar o lugar; aqui só
  levantamos BuscaFalhou com o motivo.
"""

import hashlib
import json
import os
import time
import urllib.parse
import urllib.request
import urllib.error
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # analise/
CACHE = BASE / "cache"
INTERVALO = float(os.environ.get("ANALISTA_INTERVALO_SEG", "4"))
_ULTIMO = {}

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")

# Marcadores de página de bloqueio conhecidos (não são a página).
_BLOQUEIOS = (
    "アプリまたはWebサイトから直接ご覧ください",  # jalan.net
    "閲覧段階ブロック",
)

# B10: a lista de frases de erro/página-de-espera tem UMA fonte —
# dados/nomes.py (a guarda de nomes da casa). Importamos a lista
# dela; se o pacote `dados` não estiver importável neste processo,
# vale a cópia local abaixo (as MESMAS frases, na mesma ordem).
try:
    from dados.nomes import _FRASES_ERRO as _FRASES_ERRO_NOMES
    from dados.nomes import nome_lixo as _nome_lixo
except Exception:  # pragma: no cover - fallback defensivo
    _FRASES_ERRO_NOMES = (
        "forbidden", "not found", "access denied", "denied",
        "internal server error", "bad gateway", "service unavailable",
        "unauthorized", "request timeout", "too many requests",
        "gateway timeout", "method not allowed", "page not found",
        "just a moment", "attention required", "please wait",
        "redirecting", "checking your browser",
        "verificação de segurança", "página de verificação",
        "security check", "bot check",
        "ページが見つかりません", "見つかりませんでした",
        "アクセスできません", "エラーが発生", "アクセスしにくい",
        "ロボットではありません", "セキュリティチェック",
    )
    _nome_lixo = None

FRASES_ERRO = tuple(_FRASES_ERRO_NOMES) + (
    "ただいまアクセスしにくい状況が発生しております",  # título-erro do Jalan
)


def contem_frase_erro(texto):
    """True se o texto carrega alguma frase que só aparece em
    página de erro/espera (lista de dados/nomes.py)."""
    baixo = (texto or "").lower()
    return any(f.lower() in baixo for f in FRASES_ERRO)


def nome_suspeito(nome):
    """Motivo se o 'nome' colhido é página de erro/lixo (B10),
    ou None se pode ser nome de lugar. Delega a dados.nomes
    (nome_lixo) quando importável e soma a checagem de frases."""
    if _nome_lixo is not None:
        motivo = _nome_lixo(nome)
        if motivo:
            return motivo
    if contem_frase_erro(nome):
        return "erro_http"
    return None


class BuscaFalhou(Exception):
    pass


def _educado(host):
    agora = time.time()
    ultimo = _ULTIMO.get(host, 0)
    espera = INTERVALO - (agora - ultimo)
    if espera > 0:
        time.sleep(espera)
    _ULTIMO[host] = time.time()


def _decodifica(raw):
    """UTF-8 primeiro; se sair muito lixo, tenta CP932 (Rakuten)."""
    txt = raw.decode("utf-8", errors="replace")
    if txt.count("�") > 40:
        try:
            alt = raw.decode("cp932", errors="replace")
            if alt.count("�") < txt.count("�"):
                return alt
        except Exception:
            pass
    return txt


def _get(url, headers=None, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, _decodifica(r.read())


def _bloqueada(txt, status):
    if status in (202, 403, 429):
        return True
    if any(m in txt for m in _BLOQUEIOS):
        return True
    # B10: página de erro com status 200 (ex.: o título-erro do
    # Jalan) também é bloqueio — frase de erro no corpo derruba.
    return contem_frase_erro(txt)


def _via_jina(url):
    chave = os.environ.get("JINA_API_KEY", "")
    headers = {"x-return-format": "html"}
    if chave:
        headers["Authorization"] = "Bearer " + chave
    status, txt = _get("https://r.jina.ai/" + url, headers=headers, timeout=120)
    if status == 429:
        raise BuscaFalhou("jina_429")
    if status != 200 or len(txt) < 2000:
        raise BuscaFalhou(f"jina_{status}")
    # B10: o HTML renderizado pode ser a página de ERRO da OTA
    # (status 200, tamanho ok) — sem esta checagem, o título do
    # erro virava "nome da hospedagem" a jusante.
    if _bloqueada(txt, status):
        raise BuscaFalhou("jina_pagina_de_erro")
    return txt


def _via_arquivo(url):
    """Foto mais recente da página no Arquivo da Internet.
    Devolve (texto, foto_em AAAA-MM-DD). Levanta BuscaFalhou
    quando não há foto boa — quem chama decide o que fazer."""
    api = ("https://archive.org/wayback/available?url="
           + urllib.parse.quote(url, safe=""))
    _educado("archive.org")
    _status, txt = _get(api, timeout=30)
    try:
        dados = json.loads(txt)
    except Exception:
        raise BuscaFalhou("arquivo_sem_foto")
    snap = (dados.get("archived_snapshots") or {}).get("closest") or {}
    if not snap.get("available") or snap.get("status") != "200" \
            or not snap.get("timestamp"):
        raise BuscaFalhou("arquivo_sem_foto")
    ts = str(snap["timestamp"])
    # Forma id_: a página crua, sem a barra do arquivo por cima —
    # é o HTML que o site serviu no dia da foto.
    foto_url = f"https://web.archive.org/web/{ts}id_/{url}"
    _educado("web.archive.org")
    try:
        status, txt = _get(foto_url, timeout=60)
    except urllib.error.HTTPError as e:
        if e.code != 429:
            raise
        # O arquivo limita rajada anônima (provado ao vivo em
        # 2026-12-08): uma espera educada e UMA nova tentativa.
        time.sleep(20)
        _educado("web.archive.org")
        status, txt = _get(foto_url, timeout=60)
    if status != 200 or len(txt) < 2000:
        raise BuscaFalhou("arquivo_foto_invalida")
    if _bloqueada(txt, status):
        raise BuscaFalhou("arquivo_pagina_de_erro")
    return txt, f"{ts[0:4]}-{ts[4:6]}-{ts[6:8]}"


def buscar(url, usar_jina=True):
    """Devolve {"texto", "via", "url"}. Levanta BuscaFalhou."""
    CACHE.mkdir(parents=True, exist_ok=True)
    nome = hashlib.sha1(url.encode("utf-8")).hexdigest()[:16] + ".html"
    arq = CACHE / nome
    if arq.exists():
        _cache = arq.read_text(encoding="utf-8", errors="replace")
        if not _bloqueada(_cache, 200):  # B10: cache de erro não volta
            return {"texto": _cache, "via": "cache", "url": url,
                    "foto_em": None}
    host = urllib.parse.urlparse(url).netloc if hasattr(urllib, "parse") else ""
    from urllib.parse import urlparse
    host = urlparse(url).netloc
    _educado(host)
    texto, via, foto_em = None, None, None
    # Jalan: a variante direta (quando nao bloqueia) e uma pagina
    # enxuta/app que FALTA secoes inteiras (grade de amenidades,
    # categorias, banhos) em parte das propriedades — provado ao
    # vivo em 2026-12-02 (Shinyu e Kanaguya vieram vazias no
    # direto e completas no renderizado). Por isso, no Jalan a
    # ordem e Jina primeiro; nos demais hosts, direto primeiro.
    jina_primeiro = "jalan.net" in host
    if jina_primeiro and usar_jina:
        try:
            _educado("r.jina.ai")
            texto, via = _via_jina(url), "jina"
        except Exception:
            texto, via = None, None
    if texto is None:
        try:
            status, txt = _get(url)
            if _bloqueada(txt, status):
                raise BuscaFalhou(f"bloqueio_{status}")
            texto, via = txt, "direto"
        except BuscaFalhou:
            if not usar_jina:
                raise
        except Exception as e:
            if not usar_jina:
                raise BuscaFalhou(f"direto_{type(e).__name__}")
    if texto is None:
        _educado("r.jina.ai")
        try:
            texto, via = _via_jina(url), "jina"
        except Exception as erro_jina:
            # Terceira rota: a foto do Arquivo da Internet. Vale
            # pra QUALQUER falha do Jina (página de erro, 429 cru
            # do urllib etc.). Se o arquivo também não servir,
            # sobe a falha do Jina — o motivo registrado continua
            # o da rota principal.
            try:
                texto, foto_em = _via_arquivo(url)
                via = "arquivo"
            except Exception:
                raise erro_jina
    arq.write_text(texto, encoding="utf-8")
    return {"texto": texto, "via": via, "url": url, "foto_em": foto_em}
