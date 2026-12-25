#!/usr/bin/env python3
"""HOSIKO hunter robot — PROCURO prototype v0.

Reads the active want from want.json, sweeps public Japanese marketplaces
(read-only, gentle rate), classifies what it finds into honesty tiers
(confirmed fits / near-misses over the ceiling / unconfirmed fitment /
discard examples — every shown discard carries its reason), tops the
delivery with a rule-built verdict summary (the resuminho), and writes
it all to results.json. No LLM calls. One source failing never
kills the run.
"""
import json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
from html import unescape
from pathlib import Path

BASE = Path(__file__).resolve().parent
WANT_FILE = BASE / "want.json"
RESULTS_FILE = BASE / "results.json"
WANTS_FILE = BASE / "wants.json"
BOARD_FILE = BASE / "board.json"
LOG_FILE = BASE / "hunter.log"
FACTS_FILE = BASE / "facts.json"
REP_FILE = BASE / "rep.json"
CHANGES_FILE = BASE / "changes.json"
HEART_FILE = BASE / "heartbeat.json"
WATCH_FILE = BASE / "watch.json"
SHOUTLOG_FILE = BASE / "shout-log.json"
PLANS_FILE = BASE / "plans.json"
TRACK_FILE = BASE / "track.json"
GABARITO_FILE = BASE / "gabarito.json"
SELFTEST_FILE = BASE / "selftest.json"
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")
# Cadeia de modelos Gemini (2026-11-29, varredura de olhos): no
# gratis, o Flash "cheio" encolheu pra ~20 leituras/dia e o
# Flash-Lite ficou com ~500/dia (e le imagem igual). A cadeia
# tenta o Lite primeiro; modelo que responder 404 sai da cadeia
# e o seguinte assume — auto-cura dentro da mesma rodada.
GEMINI_MODELS = [m.strip() for m in os.environ.get(
    "GEMINI_MODELS",
    "gemini-3.1-flash-lite,gemini-2.5-flash-lite,gemini-3.8-flash"
    ).split(",") if m.strip()]
if os.environ.get("GEMINI_MODEL"):
    GEMINI_MODELS = [os.environ["GEMINI_MODEL"]] + [
        m for m in GEMINI_MODELS if m != os.environ["GEMINI_MODEL"]]
GEMINI_MODEL = GEMINI_MODELS[0]
_GEMINI_DEAD = set()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
# Rodizio de modelos Groq (2026-11-29, varredura de olhos): no
# Groq gratis o limite e POR MODELO (8 mil tok/min e 200 mil
# tok/dia, por modelo) — tres modelos na mesma conta sao tres
# baldes. Ordem: o leitor provado no gabarito (120b), o melhor
# em japones (qwen3.8-27b, preview) e o rapido (20b). Cada um
# descansa e sai de cena pelas regras de sempre, sozinho.
GROQ_MODELS = [m.strip() for m in os.environ.get(
    "GROQ_MODELS",
    "openai/gpt-oss-120b,qwen/qwen3.8-27b,openai/gpt-oss-20b"
    ).split(",") if m.strip()]
if GROQ_MODEL not in GROQ_MODELS:
    GROQ_MODELS.insert(0, GROQ_MODEL)
# Plugs that sleep until their key exists in the vault (same pattern
# as JINA_API_KEY): Tavily search, OpenRouter 3rd lens, eBay arm,
# Rakuten new-price ruler. No key = the feature is simply off.
TAVILY_KEY = os.environ.get("TAVILY_API_KEY", "")
OR_KEY = os.environ.get("OPENROUTER_API_KEY", "")


def _or_livre(modelo):
    """TRAVA DE GRATUIDADE do OpenRouter (2026-11-30): a conta
    NAO tem creditos — modelo pago nao roda nem por engano.
    So modelo com id terminado em ":free" pode ser enviado a
    lente; qualquer outro (inclusive o roteador automatico,
    cujo id nao termina em ":free") e descartado aqui, na
    montagem da lista, e de novo dentro de openrouter_json,
    um por um, na hora do envio."""
    return isinstance(modelo, str) and modelo.endswith(":free")


# Modelos do OpenRouter aprovados no gabarito (prova em Actions
# 2026-11-30, run 46390240155 — resultados em
# prova-or-resultados.json): so entra modelo com >= 4/5, e so
# modelo ":free" (a trava acima filtra qualquer outro, venha
# de onde vier). Placar da prova: nemotron-3-ultra-550b 4/5
# (ENTROU — o unico erro foi o caso Shibu/crianca, o mesmo que
# a frota inteira erra hoje); nemotron-3-nano-omni-30b 3/5
# (fora); gemma-4-31b, gemma-4-26b e nemotron-3.5-lightning
# SEM NOTA (a prova abortou em 429 do provedor gratis antes de
# ler — saturacao, nao veredito de qualidade); ernie-5.5-flash
# parcial 3/4 quando o 429 o derrubou (sem nota final). Quem
# ficou sem nota pode ser reprovado outro dia; sem >= 4/5
# medido, nao entra. OPENROUTER_MODELS (env) troca a lista —
# e o que a prova usa pra testar UM modelo por vez.
OR_MODELS_PADRAO = ["nvidia/nemotron-3-ultra-550b-a55b:free"]
OR_MODELS = [m.strip() for m in os.environ.get(
    "OPENROUTER_MODELS", ",".join(OR_MODELS_PADRAO)
    ).split(",") if m.strip()]
OR_MODELS = [m for m in OR_MODELS if _or_livre(m)]
# Orcamento diario interno da lente: a conta gratis permite 50
# pedidos/dia (UTC) somando TODOS os modelos ":free"; a lente
# para em 45 e o rodizio segue com as outras — overflow nunca
# pode virar ponto unico de falha. O contador mora no
# heartbeat.json (o workflow ja o grava todo turno; mesmo
# padrao do alarme de doenca: _saude_load/_saude_save).
OR_ORCAMENTO_DIA = 45
_OR_DEAD = set()
# Nivel 4 (2026-11-30): GitHub Models = a QUARTA lente do olho,
# overflow depois de Groq -> Gemini -> OpenRouter. A chave e o
# GITHUB_TOKEN padrao da rodada do Actions (env GITHUB_TOKEN ou
# GH_TOKEN, como os workflows ja passam); o workflow precisa da
# permissao "models: read". Sem token, a lente simplesmente nao
# entra no rodizio — mesmo espirito dos outros plugs.
GHM_KEY = (os.environ.get("GITHUB_TOKEN", "")
           or os.environ.get("GH_TOKEN", ""))
GHM_MODELS = [m.strip() for m in os.environ.get(
    "GHMODELS_MODELS",
    "openai/gpt-4o-mini,meta/llama-3.3-70b-instruct"
    ).split(",") if m.strip()]
# EYE_ONLY=<lente> restringe o rodizio a UMA lente (prova de
# qualidade: o gabarito roda SO pela lente nova). Valores:
# groq, gemini, openrouter, ghmodels, cloudflare.
# Vazio = rodizio normal.
EYE_ONLY = os.environ.get("EYE_ONLY", "").strip().lower()
# TRAVA DA LENTE GHMODELS (2026-11-30): a lente esta CONSTRUIDA
# mas FORA do rodizio ate passar no gabarito. A prova em Actions
# (runs 46366044118/46366143943/46366284321/46366441673 do
# workflow temporario de prova) mostrou o host models.github.ai
# respondendo HTTP 200 text/plain "OK" pra TODAS as rotas
# (raiz, /catalog/models, POST /inference/chat/completions)
# ao GITHUB_TOKEN da rodada — um stub, nao a API: sem JSON,
# sem x-ratelimit-*, e o host legado models.inference.ai.azure
# .com nem resolve no runner (a api.github.com, controle,
# respondeu normal no mesmo runner). Sem prova >= 4/5, a lente
# nao entra: GHM_ENABLE=1 (ou EYE_ONLY=ghmodels, pra prova)
# destrava manualmente quando o servico responder de verdade.
GHM_ENABLE = os.environ.get("GHM_ENABLE", "").strip() not in ("", "0")
# Nivel 5 (2026-11-30): Cloudflare Workers AI = a QUINTA lente
# do olho, overflow final depois de Groq -> Gemini ->
# OpenRouter -> GHModels. Conta PROPRIA do Fabricio no plano
# gratis (10.000 neurons/dia, zera 00:00 UTC): balde separado
# de verdade, nao divide teto com nenhuma outra lente. As
# chaves moram nos Secrets do repo (CLOUDFLARE_API_TOKEN, com
# permissao Workers AI Read+Edit, e CLOUDFLARE_ACCOUNT_ID);
# sem elas, a lente simplesmente nao entra no rodizio — mesmo
# espirito dos outros plugs.
# Segredo colado pelo celular pode trazer espaco/quebra invisivel
# (a prova de 2026-11-30 morreu com InvalidURL por isso): id da
# conta e token nao tem espaco por natureza — some com todos.
CF_TOKEN = "".join(os.environ.get("CLOUDFLARE_API_TOKEN", "").split())
CF_ACCOUNT = "".join(os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").split())
# Modelos da Cloudflare aprovados no gabarito (prova em
# Actions, 2026-11-30): so entra modelo com >= 4/5.
# CLOUDFLARE_MODELS (env) troca a lista — e o que a prova usa
# pra testar UM modelo por vez.
CF_MODELS_PADRAO = ["@cf/meta/llama-4-scout-17b-16e-instruct"]
CF_MODELS = [m.strip() for m in os.environ.get(
    "CLOUDFLARE_MODELS", ",".join(CF_MODELS_PADRAO)
    ).split(",") if m.strip()]
# Orcamento diario interno da lente: a conta gratis tem
# 10.000 neurons/dia e o custo por chamada varia MUITO com o
# modelo (tabela oficial de precos, neurons por milhao de
# tokens de entrada/saida: qwen3-30b-a3b-fp8 ~4,6 mil/30 mil;
# gemma-4-26b ~9,1 mil/27,3 mil; llama-3.3-70b-fp8-fast
# ~26,7 mil/204,8 mil; qwen3.8-27b ~40,9 mil/290,9 mil). Uma
# leitura tipica do olho (~3 mil tokens de entrada, ~500 de
# saida) custa de ~30 neurons (qwen3-30b) a ~270 (qwen3.8-27b,
# o pior caso da lista). Teto interno de 35 chamadas/dia: no
# pior caso ~9,5 mil neurons — encosta no gratis sem
# estourar; no caso tipico fica muito abaixo. Debitado por
# TENTATIVA no heartbeat.json (mesmo padrao do OpenRouter);
# esgotou, levanta _CfLimite e o rodizio segue sem a lente.
# E se a cota gratis acabar mesmo assim, a API devolve erro —
# o cloudflare_json reconhece e trata como cota, nao piscada.
CF_ORCAMENTO_DIA = 35
_CF_DEAD = set()
EBAY_ID = os.environ.get("EBAY_CLIENT_ID", "")
EBAY_SECRET = os.environ.get("EBAY_CLIENT_SECRET", "")
RAKUTEN_APP_ID = os.environ.get("RAKUTEN_APP_ID", "")

try:
    import parser_icones
except Exception:  # parser fora do ar = olho lê tudo, como sempre
    parser_icones = None

try:
    import molde_kanto
except Exception:  # molde fora do ar = olho lê tudo, como sempre
    molde_kanto = None

try:
    import mapa_sites
except Exception:  # mapa fora do ar = cacada pela busca, como sempre
    mapa_sites = None

try:
    import dificeis
except Exception:  # sem o modulo, sem estacionar: a cacada segue
    dificeis = None  # no modo de sempre (a pilha e aditiva, nunca vital)

try:
    import quadro
except Exception:  # sem o modulo, sem limpeza: a cacada segue
    quadro = None  # no modo de sempre (a regua e aditiva, nunca vital)

try:
    from dados.nomes import nome_lixo as _nome_lixo
except Exception:  # sem a guarda, os nomes passam como sempre
    _nome_lixo = None  # B5: a guarda e aditiva, nunca vital

# Prefetch (pacote velocidade A, item 4b): enquanto o olho le a
# estacao N, uma thread busca a pagina inicial da estacao N+1 e
# guarda o HTML em memoria. Falha aqui nunca quebra a cacada —
# no pior caso, perde-se so o adiantamento.
import threading
_PREFETCH = {}
_PREFETCH_LOCK = threading.Lock()


def _prefetch_pegar(url):
    try:
        with _PREFETCH_LOCK:
            return _PREFETCH.pop(url, None)
    except Exception:
        return None


def _prefetch_disparar(want):
    """Dispara a busca da pagina inicial do QUERO de fato dado
    (site proprio do mapa de sites; sem mapa, a pagina do
    cadastro). Silencioso por desenho."""
    try:
        url = ""
        if mapa_sites is not None:
            m = re.match(r"道の駅\s*(.+?)\s*\((.+)\)\s*$",
                         want.get("what") or "")
            if m:
                url = mapa_sites.site_da_estacao(
                    m.group(1), m.group(2), base=str(BASE)) or ""
        if not url:
            url = _url_cadastro(want)
        if not url:
            return

        def _alvo(u=url):
            try:
                html = fetch(u)
                with _PREFETCH_LOCK:
                    if len(_PREFETCH) < 4:
                        _PREFETCH[u] = html
            except Exception:
                pass

        threading.Thread(target=_alvo, daemon=True).start()
    except Exception:
        pass

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
JST = timezone(timedelta(hours=9))
REQ_TIMEOUT = 25
SLEEP_BETWEEN = 1.2  # gentle rate


def log(msg):
    line = f"[{datetime.now(JST).isoformat(timespec='seconds')}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept-Language": "ja,en;q=0.8",
    })
    with urllib.request.urlopen(req, timeout=REQ_TIMEOUT) as r:
        raw = r.read()
    return raw.decode("utf-8", "replace")


JINA_KEY = os.environ.get("JINA_API_KEY", "")


def fetch_via_jina(url):
    """Jina Reader rescue: the page's clean text, rendered by Jina
    (JavaScript and all, PDFs too) via r.jina.ai. Keyless works
    (20 reads/min per IP); a JINA_API_KEY secret raises the ceiling
    whenever one exists — no code change needed."""
    headers = {"User-Agent": UA, "Accept": "text/plain"}
    if JINA_KEY:
        headers["Authorization"] = "Bearer " + JINA_KEY
    req = urllib.request.Request("https://r.jina.ai/" + url,
                                 headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def fetch_via_scrapling(url):
    """Final rescue: a real browser in disguise (Scrapling's
    StealthyFetcher, BSD-3, plugged 2026-11-28 on Fabricio's pick)
    for pages that defeated both the plain fetch and Jina. Slow
    and heavy - last rung only. Imported lazily: when the library
    is not installed this rescue does not exist and the ladder
    simply ends at Jina."""
    from scrapling.fetchers import StealthyFetcher
    page = StealthyFetcher.fetch(url, **_stealth_kwargs())
    html = getattr(page, "html_content", "") or ""
    if html:
        return html_to_text(html)
    return page.get_all_text() or ""


def _stealth_kwargs():
    """Os ajustes do navegador furtivo (Scrapling), compartilhados
    pela leitura de fatos e pela busca das lojas. Round-15: o
    chromium proprio do fetcher pode faltar no cache mesmo com o
    install dizendo sucesso — aponta pra qualquer chromium de
    verdade instalado (o do Playwright serve)."""
    kwargs = dict(headless=True, network_idle=True,
                  solve_cloudflare=True, timeout=60000)
    import glob as _glob
    import os as _os
    for pat in ("~/.cache/ms-playwright/chromium-*/"
                "chrome-linux*/chrome",
                "~/.cache/ms-playwright/"
                "chromium_headless_shell-*/chrome-linux*/"
                "headless_shell"):
        hits = sorted(_glob.glob(_os.path.expanduser(pat)))
        if hits:
            kwargs["executable_path"] = hits[-1]
            log(f"furtivo: usando o chromium {hits[-1]}")
            break
    return kwargs


def _scrapling_raw(url):
    """O navegador furtivo devolvendo o HTML CRU (a versao de
    leitura, fetch_via_scrapling, devolve texto limpo; as LOJAS
    precisam do HTML pra pescar os cartoes)."""
    from scrapling.fetchers import StealthyFetcher
    page = StealthyFetcher.fetch(url, **_stealth_kwargs())
    return getattr(page, "html_content", "") or ""


def fetch_via_curlcffi(url):
    """The light disguise (curl_cffi, MIT, plugged 2026-11-28):
    imitates a real Chrome's CONNECTION fingerprint - many 403s
    are the site recognizing a robot's connection, not its face.
    Fast, no browser. Lazy import: absent = the rung is missing."""
    from curl_cffi import requests as creq
    r = creq.get(url, impersonate="chrome",
                 headers={"User-Agent": UA}, timeout=30)
    if r.status_code >= 400:
        return ""
    return html_to_text(r.text or "")


def _cffi_raw(url):
    """O disfarce leve devolvendo o HTML CRU (a versao do fetch_
    via_curlcffi devolve texto limpo, que serve pra LEITURA de
    fatos; as LOJAS precisam do HTML pra pescar os cartoes)."""
    from curl_cffi import requests as creq
    r = creq.get(url, impersonate="chrome",
                 headers={"User-Agent": UA,
                          "Accept-Language": "ja,en;q=0.8"},
                 timeout=30)
    if r.status_code >= 400:
        raise RuntimeError(f"curl_cffi HTTP {r.status_code}")
    return r.text or ""


def fetch2(url, ok=None):
    """A busca das LOJAS com a escada de resgate — regra do
    Fabricio (2026-11-30): o que vale pra uma fonte vale pra
    todas. Degraus: busca comum -> conexao disfarçada de Chrome
    (curl_cffi) -> navegador furtivo (Scrapling). O validador
    `ok` (quando a fonte passa o seu) diz se a pagina serve de
    verdade: tem loja que devolve pagina VAZIA com cara de
    sucesso (200 sem nenhum cartao) — sem o validador, a escada
    nem era tentada. O furtivo e lento: no maximo UMA tentativa
    por site em cada turno (memoria em _FURTIVO_HOSTS)."""
    def _good(h):
        return bool(h) and (ok is None or ok(h))

    plain_err, best = None, ""
    try:
        html = fetch(url)
        if _good(html):
            return html
        best = html or ""
    except Exception as e:
        plain_err = e
    try:
        html = _cffi_raw(url)
        if _good(html):
            log(f"fetch2 via curl_cffi (disfarce): {url[:80]}")
            return html
        if html and not best:
            best = html
    except Exception as e:
        log(f"fetch2: disfarce falhou ({type(e).__name__}: "
            f"{str(e)[:80]})")
    host = urllib.parse.urlparse(url).netloc
    if ok is not None and host not in _FURTIVO_HOSTS:
        _FURTIVO_HOSTS.add(host)
        try:
            html = _scrapling_raw(url)
            if _good(html):
                log(f"fetch2 via scrapling (furtivo): {url[:80]}")
                return html
            if html and not best:
                best = html
        except Exception as e:
            log(f"fetch2: furtivo falhou ({type(e).__name__}: "
                f"{str(e)[:80]})")
    if best:
        return best
    if plain_err is not None:
        raise plain_err
    return fetch(url)


_FURTIVO_HOSTS = set()

# Cache de navegacao do PROCESSO (auditoria de velocidade
# 2026-11-30): as paginas seguidas pelos links de regra/
# operadora (follow_rule_links) se repetem entre estacoes da
# mesma provincia — o portal de Gunma aponta pras mesmas
# operadoras em toda estacao, e o cache por-QUERO baixava a
# mesma pagina (com escada de resgate e tudo) a cada estacao.
# Um cache so por processo: o conteudo e o mesmo dentro do
# turno; a releitura de verdade acontece entre turnos.
_NAV_CACHE = {}

def fetch_via_wayback(url):
    """The time machine (archive.org Wayback API, free, no key,
    plugged 2026-11-28): when a page is dead or gone, read its
    last archived photo instead of giving up."""
    api = ("https://archive.org/wayback/available?url="
           + urllib.parse.quote(url, safe=""))
    req = urllib.request.Request(api, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        d = json.loads(resp.read().decode("utf-8", "replace"))
    snap = (d.get("archived_snapshots") or {}).get("closest") or {}
    if not snap.get("available") or not snap.get("url"):
        return ""
    log(f"wayback: foto de {snap.get('timestamp', '?')} de {url}")
    return html_to_text(fetch(snap["url"]))


def rescue_text(url, direct_text, force_stealth=False,
                force_disguise=False):
    """The read ladder: direct (done by the caller) -> Jina ->
    light disguise (curl_cffi) -> Scrapling stealth -> Wayback
    photo. Keeps the longest text. force_stealth / force_disguise
    skip straight to that rung (known fortresses, tests)."""
    best = direct_text
    if force_disguise:
        try:
            st = fetch_via_curlcffi(url)
            if len(st) > len(best):
                log(f"fact read via curl_cffi (disfarce forcado): "
                    f"{url}")
                return st
        except Exception as e:
            log(f"curl_cffi falhou ({type(e).__name__}: "
                f"{str(e)[:200]}): {url}")
        return best
    if force_stealth:
        try:
            st = fetch_via_scrapling(url)
            if len(st) > len(best):
                log(f"fact read via scrapling (furtivo forcado): {url}")
                return st
        except Exception as e:
            log(f"scrapling falhou ({type(e).__name__}: "
                f"{str(e)[:200]}): {url}")
        return best
    if len(best) >= 200:
        return best
    try:
        jt = fetch_via_jina(url)
        if len(jt) > len(best):
            log(f"fact read via jina: {url}")
            best = jt
    except Exception:
        pass
    if len(best) >= 200:
        return best
    try:
        ct = fetch_via_curlcffi(url)
        if len(ct) > len(best):
            log(f"fact read via curl_cffi (disfarce leve): {url}")
            best = ct
    except Exception as e:
        log(f"curl_cffi indisponivel/falhou "
            f"({type(e).__name__}: {str(e)[:200]}): {url}")
    if len(best) >= 200:
        return best
    try:
        st = fetch_via_scrapling(url)
        if len(st) > len(best):
            log(f"fact read via scrapling (resgate final): {url}")
            best = st
    except Exception as e:
        log(f"scrapling indisponivel/falhou "
            f"({type(e).__name__}: {str(e)[:200]}): {url}")
    if len(best) >= 200:
        return best
    try:
        wt = fetch_via_wayback(url)
        if len(wt) > len(best):
            log(f"fact read via wayback (pagina morta): {url}")
            best = wt
    except Exception:
        pass
    return best


def norm(s):
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def tokens_of(text):
    parts = re.split(r"[\s　,、/・]+", norm(text))
    return [p for p in parts if len(p) >= 2]


# ---------------- B5: guarda de nome-lixo nos places ----------------
# Auditoria 2026-12-02 (B5): os nomes de places nasciam da extracao
# do olho/titulo SEM filtro — 58/846 places dos results-*.json
# casavam com a guarda dados.nomes.nome_lixo (ex.: name="nao_diz",
# titulo do Tabelog/Instagram + URL como nome). A guarda passa a
# valer NA GRAVACAO: nome-lixo e QUARENTENADO (contado + listado
# em places_quarentena), nunca "corrigido" por chute. Whitelist =
# o cadastro oficial (cadastro-michi.json): nomes legitimos de 1
# caractere (和 — Kyoto, 錦 — Kumamoto) que a guarda marca
# fragmento_curto PASSAM.
_NOMES_CADASTRO = None


def _nomes_cadastro():
    global _NOMES_CADASTRO
    if _NOMES_CADASTRO is None:
        _NOMES_CADASTRO = set()
        try:
            cad = json.loads((BASE / "cadastro-michi.json").read_text(
                encoding="utf-8"))
            for row in cad if isinstance(cad, list) else []:
                nome = (row.get("name") or "").strip()
                if nome:
                    _NOMES_CADASTRO.add(nome)
        except Exception:
            pass
    return _NOMES_CADASTRO


def _nome_lugar_lixo(nome):
    """Motivo de lixo do nome de um lugar, ou None se pode gravar.
    Nome que esta no cadastro oficial nunca e lixo."""
    if _nome_lixo is None:
        return None
    if (nome or "").strip() in _nomes_cadastro():
        return None
    return _nome_lixo(nome)


def _filtrar_places_lixo(places, base):
    """Separa os places de nome-lixo: eles NAO entram na entrega
    nem na biblioteca — ficam contados e listados em
    base['places_quarentena'] (nome + motivo + url)."""
    kept, quar = [], []
    for p in places or []:
        motivo = _nome_lugar_lixo(p.get("name"))
        if motivo:
            quar.append({"name": p.get("name"), "motivo": motivo,
                         "url": p.get("url")})
        else:
            kept.append(p)
    if quar:
        base["places_quarentena"] = (
            list(base.get("places_quarentena") or []) + quar)
        log(f"guarda de nomes (B5): {len(quar)} lugar(es) com "
            f"nome-lixo quarentenado(s): "
            + ", ".join(f"{q['name']!r} ({q['motivo']})"
                        for q in quar[:3]))
    return kept


# ---------------- sources ----------------

def sweep_yahoo(queries):
    """Yahoo! Auctions search — items embedded in __NEXT_DATA__ JSON."""
    items, seen = [], set()
    for q in queries[:3]:
        url = "https://auctions.yahoo.co.jp/search/search?p=" + urllib.parse.quote(q)
        html = fetch2(url)
        m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',
                      html, re.S)
        if not m:
            raise RuntimeError("NEXT_DATA not found")
        data = json.loads(m.group(1))
        found = []

        def walk(o):
            if isinstance(o, dict):
                if "auctionId" in o and "title" in o:
                    found.append(o)
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)

        walk(data)
        for it in found:
            aid = it.get("auctionId")
            if not aid or aid in seen:
                continue
            seen.add(aid)
            price = it.get("price")
            items.append({
                "title": unescape(it.get("title") or "").strip(),
                "price": int(price) if isinstance(price, (int, float)) else None,
                "url": f"https://auctions.yahoo.co.jp/jp/auction/{aid}",
                "image": it.get("imageUrl") or None,
                "source": "Yahoo! Auctions",
                "kind": "auction",
            })
        time.sleep(SLEEP_BETWEEN)
    return items


def raw_tokens(text):
    parts = re.split(r"[\s　,、/・]+", (text or "").strip())
    return [p for p in parts if len(p) >= 2]


def sweep_jimoty(queries):
    """Jimoty keyword pages — /all/sale-kw-<keyword> is a pre-built landing
    page that exists ONLY for keywords in Jimoty's index (Nintendo, キャリア,
    ルーフキャリア...). A non-indexed keyword (CX-5, iPhone, スキー...) returns
    HTTP 404 — that is normal, not an outage: skip it and try the next
    keyword. (The live /all/search endpoint answers 404/timeout to plain
    HTTP clients from this VM, so the indexed kw pages are the viable
    route.) The old version let the first keyword's 404 kill the source."""
    items, seen = [], set()
    kws = []
    for q in queries:
        for tok in raw_tokens(q):
            if tok not in kws:
                kws.append(tok)
    if not kws and queries:
        kws = [queries[0]]
    ok_pages, hard_errors = 0, []
    for kw in kws[:3]:
        url = "https://jmty.jp/all/sale-kw-" + urllib.parse.quote(kw)
        try:
            html = fetch2(url)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue  # keyword not indexed by Jimoty — skip, keep going
            hard_errors.append(f"{kw}: HTTP {e.code}")
            continue
        ok_pages += 1
        blocks = re.split(r"p-articles-list-item", html)[1:]
        for b in blocks:
            m = re.search(r'href="(https://jmty\.jp/[a-z]+/sale-[a-z-]+/article-[a-z0-9]+)"', b)
            if not m:
                continue
            link = m.group(1)
            if link in seen:
                continue
            seen.add(link)
            tm = re.search(r'p-item-title["\']>\s*<a[^>]*>(.*?)</a>', b, re.S)
            title = unescape(re.sub(r"<[^>]+>", "", tm.group(1))).strip() if tm else ""
            pm = re.search(r'p-item-most-important["\']>\s*<b>([\d,]+)円</b>', b)
            price = int(pm.group(1).replace(",", "")) if pm else None
            if pm is None and "無料" in b[:2000]:
                price = 0
            im = re.search(r'<img[^>]+src="(https://cdn\.jmty\.jp/[^"]+)"', b)
            items.append({
                "title": title,
                "price": price,
                "url": link,
                "image": im.group(1) if im else None,
                "source": "Jimoty",
                "kind": "classified",
            })
        time.sleep(SLEEP_BETWEEN)
    if not ok_pages and hard_errors:
        raise RuntimeError("no keyword page reachable: " + "; ".join(hard_errors))
    return items


def sweep_upgarage(queries):
    """Up Garage — the EC site is a Nuxt SPA (the /ec/search HTML is an
    empty shell), but the app is backed by a public JSON API:
    GET www.upgarage.com/service/api/v1/items?search_word=<q>
    (the keyword parameter is 'search_word'; 'keyword'/'name'/'q' are
    silently ignored and return the whole catalogue). Price uses
    tax_included_price — what the buyer actually pays."""
    items, seen = [], set()
    for q in queries[:3]:
        url = ("https://www.upgarage.com/service/api/v1/items?limit=40&search_word="
               + urllib.parse.quote(q))
        req = urllib.request.Request(url, headers={
            "User-Agent": UA,
            "Accept": "application/json",
            "Accept-Language": "ja,en;q=0.8",
        })
        try:
            with urllib.request.urlopen(req, timeout=REQ_TIMEOUT) as r:
                data = json.loads(r.read().decode("utf-8", "replace"))
        except Exception:
            # o disfarce de reserva (a mesma regra das outras fontes)
            data = json.loads(_cffi_raw(url))
        for it in data.get("resources", []):
            iid = str(it.get("id") or "")
            if not iid or iid in seen:
                continue
            seen.add(iid)
            price = it.get("tax_included_price")
            if price is None:
                price = it.get("price")
            item = {
                "title": unescape(it.get("name") or "").strip(),
                "price": int(price) if isinstance(price, (int, float)) else None,
                "url": f"https://www.upgarage.com/ec/item/{iid}",
                "image": it.get("image_url") or None,
                "source": "Up Garage",
                "kind": "shop",
                "item_id": iid,
            }
            if it.get("shop_name"):
                item["shop"] = it["shop_name"]
            apply_upgarage_auction(item, it)
            items.append(item)
        time.sleep(SLEEP_BETWEEN)
    return items


def apply_upgarage_auction(item, res):
    """Up Garage sells fixed-price AND runs auctions on the same shelf.
    A record with auction_details (detail endpoint) or auction fields
    (search payload) is an AUCTION — never a 'shop'. When a buyout price
    exists, the record's listed price IS that buyout (verified on item
    23335899: price ¥2,860 = tax_included_buyout_price, bid was ¥1).
    Records kind / buyout / end_time on the item, in place."""
    det = res.get("auction_details")
    if not isinstance(det, dict):
        det = None
    if det:
        buyout = det.get("tax_included_buyout_price")
        if buyout is None:
            buyout = det.get("buyout_price")
        end_time = det.get("end_time")
        is_auction = True
    else:
        buyout = res.get("tax_included_buyout_price")
        if buyout is None:
            buyout = res.get("buyout_price")
        end_time = res.get("auction_end_time")
        is_auction = (end_time is not None or buyout is not None
                      or res.get("bid_price") is not None)
    if not is_auction:
        return
    item["kind"] = "auction"
    if isinstance(buyout, (int, float)):
        item["buyout"] = int(buyout)
    if end_time:
        item["end_time"] = end_time


def enrich_upgarage(item):
    """Fetch the detail record for a SHOWN Up Garage item: authoritative
    shop name, auction details, and the seller's own description — the
    only place '本体のみ' (unit only: no keys/bolts) is ever stated.
    Failure leaves the item untouched; the verdict rules then simply
    know less about it and say less."""
    iid = item.get("item_id")
    if not iid:
        return
    url = f"https://www.upgarage.com/service/api/v1/items/{iid}"
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "application/json",
        "Accept-Language": "ja,en;q=0.8",
    })
    try:
        with urllib.request.urlopen(req, timeout=REQ_TIMEOUT) as r:
            res = json.loads(r.read().decode("utf-8", "replace")).get("resources", {})
    except Exception as e:  # enrichment is best-effort, never fatal
        log(f"Up Garage detail {iid}: FAILED {type(e).__name__}: {e}")
        return
    shop = (res.get("shop") or {}).get("name")
    if shop:
        item["shop"] = shop
    apply_upgarage_auction(item, res)
    desc = res.get("detailed_explanation") or ""
    if desc:
        item["unit_only"] = "本体のみ" in desc
        item["has_keys"] = "鍵" in desc
        item["has_bolts"] = ("ボルト" in desc) or ("ナット" in desc)
    time.sleep(SLEEP_BETWEEN)


def sweep_yahoo_furima(queries):
    """Yahoo!フリマ (ex-PayPayフリマ) — the search page is server-rendered;
    each item anchor's text carries 'price 円 いいね！ title' plus an img."""
    items, seen = [], set()
    for q in queries[:3]:
        url = ("https://paypayfleamarket.yahoo.co.jp/search/"
               + urllib.parse.quote(q, safe=""))
        html = fetch2(url, ok=lambda h: 'href="/item/' in h)
        anchors = re.findall(r'<a[^>]+href="/item/([a-z0-9]+)"[^>]*>(.*?)</a>',
                             html, re.S)
        if not anchors:
            raise RuntimeError("no item anchors in response (bot wall or layout change)")
        for iid, body in anchors:
            if iid in seen:
                continue
            text = unescape(re.sub(r"<[^>]+>", " ", body))
            text = re.sub(r"\s+", " ", text).strip()
            pm = re.search(r"([\d,]+)\s*円", text)
            price = int(pm.group(1).replace(",", "")) if pm else None
            title = text[pm.end():].strip() if pm else text
            title = re.sub(r"^いいね！\s*", "", title).strip()
            if not title:
                continue
            seen.add(iid)
            im = re.search(r'<img[^>]+src="([^"]+)"', body)
            items.append({
                "title": title,
                "price": price,
                "url": f"https://paypayfleamarket.yahoo.co.jp/item/{iid}",
                "image": unescape(im.group(1)) if im else None,
                "source": "Yahoo!フリマ",
                "kind": "classified",
            })
        time.sleep(SLEEP_BETWEEN)
    return items


def sweep_rakuten(queries):
    """Rakuten Ichiba search (often bot-walled; failure is tolerated)."""
    items, seen = [], set()
    for q in queries[:3]:
        url = "https://search.rakuten.co.jp/search/mall/" + urllib.parse.quote(q) + "/"
        html = fetch2(url, ok=lambda h: "item.rakuten.co.jp" in h)
        if "item.rakuten.co.jp" not in html:
            raise RuntimeError("no item links in response (bot wall or empty shell)")
        for m in re.finditer(
                r'href="(https://item\.rakuten\.co\.jp/[^"]+)"[^>]*>([^<]{4,120})</a>', html):
            link, title = m.group(1), unescape(m.group(2)).strip()
            if link in seen:
                continue
            seen.add(link)
            window = html[m.end(): m.end() + 1500]
            pm = re.search(r'([\d,]+)円', window)
            items.append({
                "title": title,
                "price": int(pm.group(1).replace(",", "")) if pm else None,
                "url": link,
                "image": None,
                "source": "Rakuten",
                "kind": "shop",
            })
        time.sleep(SLEEP_BETWEEN)
    return items


def sweep_mercari(queries):
    """Mercari — the search page is a JS app. Three harvest paths, in
    order of trust: (1) JSON responses intercepted in flight,
    (2) the page's embedded __NEXT_DATA__ JSON (prices in JPY),
    (3) the rendered DOM cards. A DOM price rendered in a foreign
    currency by the datacenter's locale is NEVER converted or
    guessed — the card is kept with price=None (title + URL still
    useful; the fit engine already tolerates None, as with Rakuten).
    Raises with diagnostics when nothing is captured — the run
    tolerates a failed source by design."""
    from playwright.sync_api import sync_playwright
    items, seen = [], set()
    diag = {"responses": 0, "next_data": 0, "anchors": 0}

    def harvest(o):
        if isinstance(o, dict):
            name = o.get("name")
            price = o.get("price")
            iid = o.get("id")
            if (isinstance(name, str) and name.strip()
                    and isinstance(price, (int, float))
                    and isinstance(iid, str) and iid.startswith("m")
                    and len(iid) >= 6):
                status = str(o.get("status") or "").lower()
                if "sold" not in status and iid not in seen:
                    seen.add(iid)
                    img = None
                    th = o.get("thumbnails")
                    if isinstance(th, list) and th and isinstance(th[0], str):
                        img = th[0]
                    items.append({
                        "title": unescape(name).strip(),
                        "price": int(price),
                        "url": f"https://jp.mercari.com/item/{iid}",
                        "image": img,
                        "source": "Mercari",
                        "kind": "classified",
                    })
            for v in o.values():
                harvest(v)
        elif isinstance(o, list):
            for v in o:
                harvest(v)

    captured = []

    with sync_playwright() as p:
        b = p.chromium.launch(headless=True,
                              args=["--no-sandbox", "--lang=ja-JP"])
        pg = b.new_page(locale="ja-JP", timezone_id="Asia/Tokyo",
                        user_agent=UA)

        def on_response(resp):
            try:
                if "mercari" not in resp.url or resp.status != 200:
                    return
                ct = (resp.headers or {}).get("content-type", "")
                if ("json" not in ct and "api" not in resp.url
                        and "_next/data" not in resp.url):
                    return
                captured.append(resp.json())
                diag["responses"] += 1
            except Exception:
                pass

        pg.on("response", on_response)
        for q in queries[:2]:
            url = ("https://jp.mercari.com/search?keyword="
                   + urllib.parse.quote(q))
            pg.goto(url, wait_until="domcontentloaded", timeout=60000)
            try:
                pg.wait_for_selector('a[href*="/item/"]', timeout=25000)
            except Exception:
                pass
            pg.wait_for_timeout(3000)
            for data in captured:
                harvest(data)
            captured.clear()
            if not items:
                try:
                    nd = pg.evaluate(
                        "() => { const el = document.getElementById("
                        "'__NEXT_DATA__'); "
                        "return el ? el.textContent : null; }")
                    if nd:
                        diag["next_data"] += 1
                        harvest(json.loads(nd))
                except Exception:
                    pass
            if not items:
                anchors = pg.query_selector_all('a[href*="/item/"]')
                diag["anchors"] += len(anchors)
                for a in anchors:
                    href = a.get_attribute("href") or ""
                    m = re.search(r"/item/(m\w+)", href)
                    if not m or m.group(1) in seen:
                        continue
                    txt = re.sub(r"\s+", " ",
                                 (a.inner_text() or "")).strip()
                    pm = re.search(r"¥\s*([\d,]+)", txt)
                    if pm:
                        title = (txt[pm.end():].strip(" 　")
                                 or txt[:pm.start()].strip())
                        price = int(pm.group(1).replace(",", ""))
                    elif re.search(r"\$\s*[\d,]+", txt):
                        title = re.sub(r"\$\s*[\d,]+\s*", "", txt).strip()
                        price = None
                    else:
                        continue
                    if not title:
                        continue
                    seen.add(m.group(1))
                    items.append({
                        "title": title,
                        "price": price,
                        "url": "https://jp.mercari.com/item/" + m.group(1),
                        "image": None,
                        "source": "Mercari",
                        "kind": "classified",
                    })
            time.sleep(SLEEP_BETWEEN)
        b.close()
    if not items:
        raise RuntimeError(
            "no Mercari items captured "
            f"(responses={diag['responses']}, "
            f"next_data={diag['next_data']}, anchors={diag['anchors']})")
    return items


def sweep_ebay(queries):
    """eBay Browse API (official): auctions with bids and end
    times. Sleeps until EBAY_CLIENT_ID/SECRET exist in the vault.
    Prices come in USD — converted at the day's public rate
    (frankfurter.app, ECB); no rate, no price (never invented)."""
    if not (EBAY_ID and EBAY_SECRET):
        return []
    import base64 as _b64
    cred = _b64.b64encode(
        f"{EBAY_ID}:{EBAY_SECRET}".encode()).decode()
    req = urllib.request.Request(
        "https://api.ebay.com/identity/v1/oauth2/token",
        data=("grant_type=client_credentials&scope="
              "https%3A%2F%2Fapi.ebay.com%2Foauth%2Fapi_scope"
              ).encode(),
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded",
                 "User-Agent": UA, "Authorization": "Basic " + cred})
    with urllib.request.urlopen(req, timeout=30) as r:
        token = json.loads(r.read().decode())["access_token"]
    rate = None
    try:
        fx = json.loads(fetch(
            "https://api.frankfurter.app/latest?from=USD&to=JPY"))
        rate = fx["rates"]["JPY"]
        log(f"eBay: USD->JPY rate {rate} (frankfurter/ECB)")
    except Exception:
        log("eBay: no FX rate - prices stay unknown")
    out = []
    for q in queries[:2]:
        req = urllib.request.Request(
            "https://api.ebay.com/buy/browse/v1/item_summary/search"
            f"?q={urllib.parse.quote(q)}&limit=20",
            headers={"User-Agent": UA,
                     "Authorization": "Bearer " + token,
                     "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        for it in data.get("itemSummaries", []):
            price = None
            p = it.get("price") or {}
            if rate and p.get("currency") == "USD" \
                    and p.get("value"):
                price = int(float(p["value"]) * rate)
            out.append({"title": it.get("title", ""),
                        "price": price,
                        "url": it.get("itemWebUrl", ""),
                        "source": "eBay"})
    return out


def rakuten_new_price_note(queries):
    """The new-price ruler, from Rakuten's official Ichiba API.
    Sleeps until RAKUTEN_APP_ID exists in the vault."""
    if not RAKUTEN_APP_ID or not queries:
        return ""
    try:
        url = ("https://app.rakuten.co.jp/services/api/IchibaItem/"
               "Search/20170706?applicationId=" + RAKUTEN_APP_ID
               + "&keyword=" + urllib.parse.quote(queries[0])
               + "&hits=10&sort=standard&format=json")
        data = json.loads(fetch(url))
        prices = [i["Item"]["itemPrice"]
                  for i in data.get("Items", [])]
        if not prices:
            return ""
        return (f"Régua de preço novo (Rakuten, API oficial): "
                f"de ¥{min(prices):,} a ¥{max(prices):,} - "
                "compare com os usados da entrega.")
    except Exception:
        return ""


def _offmall_jina_items(text):
    """Os cartoes do Off Mall no texto do leitor Jina (markdown):
    cada item vira UMA linha '[![Image: nome|MARCA](foto) MARCA
    nome * selos PRECO 円](.../product/<id>/)'. E o degrau que
    abriu a loja em 2026-11-30: o leitor busca a pagina a partir
    da infraestrutura DELE (outro endereco, fora do datacenter)."""
    items = []
    pat = re.compile(
        r"\[!\[Image \d+: [^\]]+\]\((https://[^)]+)\)\s*"
        r"(.*?)\s*([\d,]+)\s*円\]"
        r"\(https://netmall\.hardoff\.co\.jp/product/(\d+)/\)")
    for img, titulo, preco, iid in pat.findall(text or ""):
        titulo = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", titulo)
        titulo = unescape(re.sub(r"\s+", " ", titulo)).strip(" *")
        if not titulo:
            continue
        items.append({
            "title": titulo,
            "price": int(preco.replace(",", "")),
            "url": f"https://netmall.hardoff.co.jp/product/{iid}/",
            "image": img,
            "source": "Off Mall (Hard Off)",
            "kind": "shop",
            "item_id": iid,
        })
    return items


def sweep_offmall(queries):
    """Off Mall (netmall.hardoff.co.jp) — a vitrine oficial do grupo
    Hard Off: estoque das lojas fisicas de todo o Japao, 1 ponto por
    item. Busca server-rendered em /search/?q=<kw>; o cartao traz
    /product/<id>/, marca (.item-brand-name), nome (.item-name),
    codigo (.item-code) e preco (.item-price-en). Ensinado e provado
    ao vivo em 2026-11-30 (busca de botas de snow respondeu de
    primeira, com precos). Do datacenter a loja barra o endereco
    (403 ate disfarçado) — o degrau que abre e o leitor Jina."""
    items, seen = [], set()
    respondeu = False
    for q in queries[:3]:
        url = ("https://netmall.hardoff.co.jp/search/?q="
               + urllib.parse.quote(q))
        html = fetch2(url, ok=lambda h: "netmall.hardoff.co.jp/product/" in h)
        cards = re.findall(
            r'href="https://netmall\.hardoff\.co\.jp/product/(\d+)/"'
            r'(.*?)</a>', html, re.S)
        if not cards:
            # degrau Jina: outro endereco, pagina renderizada
            jina_items = []
            try:
                jina_items = _offmall_jina_items(fetch_via_jina(url))
            except Exception as e:
                cod = getattr(e, "code", "")
                log(f"offmall via jina falhou ({type(e).__name__} {cod})")
            if not jina_items:
                # busca vazia nesta query NAO e parede: estoque usado
                # e raro; tenta a proxima antes de desistir da fonte
                log(f"offmall: busca vazia ({q})")
                time.sleep(SLEEP_BETWEEN)
                continue
            respondeu = True
            for it in jina_items:
                if it["item_id"] in seen:
                    continue
                seen.add(it["item_id"])
                items.append(it)
            time.sleep(SLEEP_BETWEEN)
            continue
        respondeu = True
        for iid, body in cards:
            if iid in seen:
                continue
            seen.add(iid)

            def _div(cls):
                m = re.search(cls + r'">(.*?)</div>', body, re.S)
                if not m:
                    return ""
                return unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()

            title = " ".join(p for p in (_div("item-brand-name"),
                                         _div("item-name"),
                                         _div("item-code")) if p)
            if not title:
                continue
            pm = re.search(r'item-price-en">\s*([\d,]+)', body)
            img = re.search(r'<img[^>]+src="(https://[^"]+)"', body)
            items.append({
                "title": title,
                "price": int(pm.group(1).replace(",", "")) if pm else None,
                "url": f"https://netmall.hardoff.co.jp/product/{iid}/",
                "image": img.group(1) if img else None,
                "source": "Off Mall (Hard Off)",
                "kind": "shop",
                "item_id": iid,
            })
        time.sleep(SLEEP_BETWEEN)
    if not items and not respondeu:
        raise RuntimeError(
            "no Off Mall cards in response "
            "(bot wall or layout change)")
    return items

def sweep_trefak(queries):
    """Treasure Factory EC (ec.treasure-f.com) — a loja online da
    rede de brechos Treasure Factory. Busca em /search?word=<kw>
    &step=1; o cartao /item/<id> traz a descricao completa (marca,
    item, tamanho, estado) no alt da foto e o preco em
    .cm-itemlist_price (￥X,XXX). Ensinado e provado ao vivo em
    2026-11-30."""
    items, seen = [], set()
    respondeu = False
    for q in queries[:3]:
        url = ("https://ec.treasure-f.com/search?word="
               + urllib.parse.quote(q) + "&step=1")
        html = fetch2(url, ok=lambda h: 'href="/item/' in h)
        if html:
            respondeu = True
        cards = re.findall(r'href="/item/(\d+)"(.*?)</a>', html, re.S)
        if not cards:
            log(f"trefak: busca vazia ({q})")
            time.sleep(SLEEP_BETWEEN)
            continue
        for iid, body in cards:
            if iid in seen:
                continue
            seen.add(iid)
            alt = re.search(r'<img[^>]+alt="([^"]+)"', body)
            title = unescape(alt.group(1)).strip() if alt else ""
            if not title:
                continue
            pm = re.search(r'cm-itemlist_price[^>]*>\s*[￥¥]\s*([\d,]+)',
                           body)
            img = re.search(r'<img[^>]+src="([^"]+)"', body)
            image = None
            if img:
                image = img.group(1)
                if image.startswith("/"):
                    image = "https://ec.treasure-f.com" + image
            items.append({
                "title": title,
                "price": int(pm.group(1).replace(",", "")) if pm else None,
                "url": f"https://ec.treasure-f.com/item/{iid}",
                "image": image,
                "source": "Treasure Factory",
                "kind": "shop",
                "item_id": iid,
            })
        time.sleep(SLEEP_BETWEEN)
    if not items and not respondeu:
        raise RuntimeError(
            "no Treasure Factory cards in response "
            "(bot wall or layout change)")
    return items


SOURCES = [
    ("Yahoo! Auctions", sweep_yahoo),
    ("Yahoo!フリマ", sweep_yahoo_furima),
    ("Jimoty", sweep_jimoty),
    ("Up Garage", sweep_upgarage),
    ("Off Mall (Hard Off)", sweep_offmall),
    ("Treasure Factory", sweep_trefak),
    ("Mercari", sweep_mercari),
    ("Rakuten", sweep_rakuten),
    ("eBay", sweep_ebay),
]



# ---------------- fitment profiles (instructor-taught) ----------------
# Fabricio's correction (2026-11-22): the spec is FITMENT, not the literal
# string. A carrier that FITS his CX-5 (KE generation, 2015) is valid even
# if the title never says "CX-5" — and a title that never states fitment
# must NEVER be presented as a confirmed fit. Profiles are taught per
# want-key by the instructor; wants without a profile keep the plain
# token matching (classify_generic below).

FITMENT_PROFILES = {
    "cx-5": {
        # extra sweep queries, fitment-oriented (added to the want's own)
        "queries": ["KE系 キャリア", "CX-5 ルーフキャリア", "マツダ ベースキャリア"],
        # title states fitment for this car
        "fit_markers": ["cx-5", "cx5", "ke系", "ke2"],
        # title states the make but not the model
        "make_markers": ["マツダ", "mazda"],
        # title states fitment for a DIFFERENT model of the same make
        "other_models": ["デミオ", "demio", "アクセラ", "axela", "アテンザ", "atenza",
                         "フレア", "cx-3", "cx3", "cx-30", "cx-8", "cx8", "cx-7",
                         "cx7", "ロードスター", "プレマシー", "ビアンテ", "rx-8", "mpv"],
        # title mentions a base / full system (kills the "attachment only" read)
        "base_markers": ["ベースキャリア", "ルーフキャリア", "キャリアベース",
                         "ルーフラック", "ベース付", "フット付"],
        # title is about roof carrying at all (no bare "バー": it hides
        # inside カバー "cover" and ナンバー "number plate")
        "kind_markers": ["キャリア", "ルーフラック", "ベース", "フット"],
        # title is the snowboard/ski ATTACHMENT (mounts ON a base)
        "attach_markers": ["スキーキャリア", "スノーボードキャリア", "スノーキャリア",
                           "スキーアタッチメント", "スノーボードアタッチメント",
                           "アタッチメント", "スキーホルダー", "スノーボードホルダー"],
        # title is only the vehicle-specific HOOK kit (a part, not a system),
        # unless it also names the system/bars it belongs to
        "hook_markers": ["フック"],
        "hook_safe": ["システムキャリア", "ベースキャリア", "ルーフキャリア",
                      "キャリアセット", "フルセット", "バー"],
        "car_label": "CX-5 (KE)",
    },
}


def fitment_profile_for(want):
    hay = norm((want.get("what") or "") + " " + (want.get("details") or ""))
    for key, prof in FITMENT_PROFILES.items():
        if key in hay:
            return prof
    return None


def classify_with_profile(it, t, prof, ceiling):
    """Honesty tiers for a profiled want. Returns (tier, reason-PT-or-None,
    example_priority); tier in fit / near / unconfirmed / example / reject.
    Fitment stated is never enough on its own: the title must also be about
    a carrier (kind gate) — a brake pad that says CX-5 is not a near-miss."""
    price = it["price"]
    car = prof["car_label"]
    if "ヒッチ" in t:
        return "reject", None, 0  # rear-hitch carrier — wrong mounting entirely
    has_fit = any(m in t for m in prof["fit_markers"])
    has_make = any(m in t for m in prof["make_markers"])
    other = next((m for m in prof["other_models"] if m in t), None)
    attach_only = (any(m in t for m in prof["attach_markers"])
                   and not any(m in t for m in prof["base_markers"]))
    hook_only = (any(m in t for m in prof["hook_markers"])
                 and not any(m in t for m in prof["hook_safe"]))
    kind_ok = any(m in t for m in prof["kind_markers"])
    if attach_only:
        # e.g. a THULE snow carrier: it is the attachment only, no base —
        # useless to a buyer who owns no base yet, whatever the title says.
        return "example", ("parece ser só o acessório de prancha, sem a base — "
                           "e você ainda não tem a base"), 0
    if hook_only:
        return "example", ("parece ser só o kit de ganchos de fixação (フック), "
                           "sem as barras — não é o sistema completo"), 2
    if "フットセット" in t and not any(m in t for m in prof["hook_safe"]):
        return "example", ("parece ser só o conjunto de pés de fixação "
                           "(フットセット), sem as barras — não é o sistema "
                           "completo"), 2
    if "ネット" in t and not any(m in t for m in ("ベースキャリア", "システムキャリア",
                                                  "ルーフラック")):
        return "reject", None, 0  # a cargo net for a carrier — not a carrier
    if not kind_ok:
        return "reject", None, 0
    if other and not has_fit:
        return "example", f"o título indica outro modelo ({other}) — não é pra {car}", 1
    if has_fit:
        if ceiling is not None and price is not None and price > ceiling:
            return "near", f"passou do teto em ¥{price - ceiling:,}", 0
        return "fit", None, 0
    if has_make:
        reason = (f"o título diz Mazda, mas não diz o modelo — "
                  f"precisa conferir se é da {car}")
    else:
        reason = (f"o título não confirma se serve na {car} — "
                  "precisa conferir o encaixe")
    if ceiling is not None and price is not None and price > ceiling:
        reason += f"; também passou do teto em ¥{price - ceiling:,}"
    return "unconfirmed", reason, 0


# ---------------- B2: classificacao contra o plano JP ----------------
# Auditoria 2026-12-02 (B2, a classe do QUERO 116): hunt() fazia
# tokens_of(what) sobre o texto PT cru e classify_generic so dava
# fit se TODOS os tokens estivessem no titulo — titulo japones
# jamais contem 'bota'/'para'/'numero', entao fit era
# estruturalmente impossivel (116: 648 varridos, 648 rejeitados,
# 0 fits; o TERROR スノーボードブーツ 29cm perfeito foi descartado
# com "o título não menciona 'bota'"). A busca ja tinha sido
# corrigida (plano JP prod2); agora a CLASSIFICACAO tambem roda
# contra os termos do plano JP + sinonimos JP, sem stopwords PT
# obrigatorias, e tamanho casa com FRONTEIRA (regex): '29' puro
# por substring casava 129/290.

_PT_STOPWORDS = {
    "para", "pra", "pro", "com", "sem", "de", "do", "da", "dos",
    "das", "numero", "número", "num", "tamanho", "tam", "o", "a",
    "os", "as", "um", "uma", "uns", "umas", "e", "em", "no", "na",
    "nos", "nas", "por", "pelo", "pela", "que", "quero", "procuro",
    "meu", "minha", "ao", "aos", "ou", "se",
}

# PT -> como a loja japonesa escreve (titulo JP/romaji). So entra
# termo com traducao conhecida; token PT sem traducao e sem plano
# JP continua exigido como esta (marcas/modelos em romaji passam
# por esse caminho).
_PT_JP_SINONIMOS = {
    "bota": ["ブーツ", "boot", "boots"],
    "botas": ["ブーツ", "boot", "boots"],
    "snowboard": ["スノーボード", "snowboard"],
    "snow": ["スノーボード", "スノー", "snow"],
    "esqui": ["スキー", "ski"],
    "ski": ["スキー", "ski"],
    "prancha": ["ボード", "board"],
    "capacete": ["ヘルメット", "helmet"],
    "luva": ["グローブ", "glove", "手袋"],
    "luvas": ["グローブ", "glove", "手袋"],
    "oculos": ["ゴーグル", "goggle"],
    "óculos": ["ゴーグル", "goggle"],
    "jaqueta": ["ジャケット", "jacket"],
    "calca": ["パンツ", "pants"],
    "calça": ["パンツ", "pants"],
    "tenis": ["スニーカー", "sneaker"],
    "tênis": ["スニーカー", "sneaker"],
    "sapato": ["シューズ", "shoes"],
    "sapatos": ["シューズ", "shoes"],
    "mochila": ["リュック", "backpack"],
    "bicicleta": ["自転車", "bike"],
    "bike": ["自転車", "bike"],
}


def _sem_acento(s):
    return "".join(
        c for c in unicodedata.normalize("NFKD", s or "")
        if not unicodedata.combining(c))


def _tamanhos_de(text):
    """Numeros soltos do pedido (o '29' de 'numero 29') — viram
    grupo de tamanho com fronteira, nunca substring pura."""
    out = []
    for m in re.finditer(r"(?<![0-9])(\d+(?:[.,]\d+)?)(?![0-9])",
                         text or ""):
        n = m.group(1).replace(",", ".")
        if n not in out:
            out.append(n)
    return out


def _regex_tamanho(num):
    """Regex de tamanho com fronteira: 29 casa '29cm' e '29.0',
    NAO casa 129 nem 290."""
    if "." in num:
        inteiro, dec = num.split(".", 1)
        return (r"(?<![0-9])" + re.escape(inteiro) + r"[.,]"
                + re.escape(dec) + r"(?![0-9])")
    return (r"(?<![0-9])" + re.escape(num)
            + r"(?:[.,]0+)?(?![0-9])")


def _grupos_de_tokens_pt(what_toks, texto=""):
    """Grupos de termos a partir dos tokens PT crus (caminho sem
    plano JP): stopword fora, numero vira regex de tamanho,
    token com sinonimo JP ganha as alternativas JP."""
    groups, vistos = [], set()
    for tok in what_toks or []:
        chave = _sem_acento(tok.lower())
        if chave in _PT_STOPWORDS or tok.lower() in _PT_STOPWORDS:
            continue
        if re.fullmatch(r"\d+(?:[.,]\d+)?", tok):
            continue  # tamanho entra pelo grupo de regex abaixo
        alts = list(_PT_JP_SINONIMOS.get(tok.lower())
                    or _PT_JP_SINONIMOS.get(chave) or [])
        if tok.lower() not in alts:
            alts.append(tok.lower())
        rotulo = alts[0]
        if rotulo in vistos:
            continue
        vistos.add(rotulo)
        groups.append({"label": rotulo, "alts": alts, "regex": None})
    for num in _tamanhos_de(texto):
        groups.append({"label": num,
                       "alts": [], "regex": _regex_tamanho(num)})
    return groups


def _term_groups(want, jp_queries):
    """Os grupos que o titulo precisa satisfazer TODOS pra ser
    fit. Com plano JP, o nucleo e a PRIMEIRA query do plano (o
    substantivo exato do produto, sem tamanho) + o tamanho com
    fronteira; sem plano JP, cai pros tokens PT filtrados."""
    what = want.get("what") or ""
    texto = what + " " + (want.get("details") or "")
    tamanhos = _tamanhos_de(texto)
    groups = []
    core = ""
    if jp_queries:
        core = (jp_queries[0] or "").strip()
    if core:
        for tok in re.split(r"[\s　]+", core):
            tok = tok.strip().lower()
            if not tok or re.fullmatch(r"\d+(?:[.,]\d+)?", tok):
                continue  # tamanho do plano vira grupo de regex
            if any(num in tok for num in tamanhos) and \
                    re.search(r"[0-9]", tok):
                continue  # token com tamanho embutido: idem
            groups.append({"label": tok, "alts": [tok],
                           "regex": None})
        for num in tamanhos:
            groups.append({"label": num, "alts": [],
                           "regex": _regex_tamanho(num)})
        return groups
    return _grupos_de_tokens_pt(tokens_of(what), texto)


def _grupo_casa(grupo, t):
    if grupo.get("regex"):
        return re.search(grupo["regex"], t) is not None
    return any(a in t for a in grupo.get("alts") or [])


def classify_generic(it, t, what_toks, phrase, ceiling,
                     term_groups=None):
    """Plain matching for wants without a fitment profile.
    Returns (tier, reason-PT-or-None, example_priority);
    tier in fit / near / example / reject.
    B2: com term_groups (plano JP + sinonimos + tamanho com
    fronteira), fit = TODOS os grupos casam no titulo; sem eles,
    os grupos sao derivados dos tokens PT filtrados (stopwords
    fora, sinonimos JP dentro, tamanho por regex)."""
    price = it["price"]
    if term_groups is None:
        term_groups = _grupos_de_tokens_pt(what_toks, phrase)
    if term_groups:
        missing, matched = None, 0
        for g in term_groups:
            if _grupo_casa(g, t):
                matched += 1
            elif missing is None:
                missing = g["label"]
        if missing is None:
            if ceiling is not None and price is not None \
                    and price > ceiling:
                return "near", f"passou do teto em ¥{price - ceiling:,}", 0
            return "fit", None, 0
        if matched >= 1:
            return "example", f"o título não menciona '{missing}'", 0
        return "reject", None, 0
    # nenhum termo exigivel (pedido so de stopwords): frase crua
    if phrase in t:
        if ceiling is not None and price is not None and price > ceiling:
            return "near", f"passou do teto em ¥{price - ceiling:,}", 0
        return "fit", None, 0
    return "reject", None, 0



# ---------------- veiculo inteiro (QUERO 664, 2026-12-14) ----------------
# "Honda n-one" trouxe catalogo, Tomica e center cap como fit: a
# classificacao generica so exigia o nome do modelo no titulo, e
# peca/acessorio/miniatura cita o modelo justamente pra dizer em
# qual carro encaixa. Pedido que e so marca+modelo (ou diz carro
# inteiro) e procura de VEICULO: fit exige marcador de carro
# inteiro (shaken, km, ano, preco do corpo) e nenhum marcador de
# peca. Titulo com varios modelos listados e lista de encaixe de
# peca, nunca um carro.

_MARCAS_CARRO = ["honda", "toyota", "nissan", "mazda", "suzuki",
                 "daihatsu", "subaru", "mitsubishi", "ホンダ",
                 "トヨタ", "日産", "マツダ", "スズキ", "ダイハツ",
                 "スバル", "三菱"]
_MODELOS_CONHECIDOS = ["n-box", "n-one", "n-wgn", "n-van", "fit",
                       "フリード", "ステップワゴン", "ヴェゼル",
                       "シビック", "プリウス", "アクア", "ノート",
                       "セレナ", "cx-5", "ワゴンr", "タント",
                       "ムーヴ", "スペーシア", "ハスラー"]
_MARCADORES_PECA = [
    "カタログ", "トミカ", "ミニカー", "プラモデル", "模型",
    "部品", "パーツ", "センターキャップ", "フィルター",
    "バンパー", "キーケース", "タオル", "ブラケット",
    "スイッチ", "コネクター", "シフトノブ", "マット",
    "シートカバー", "ホイール", "タイヤ", "ヘッドライト",
    "テールランプ", "ミラー", "マフラー", "ブレーキ",
    "ラジエーター", "オルタネーター", "セルモーター",
    "取扱説明書", "パンフレット", "ステッカー", "エンブレム",
    "グリル", "フェンダー", "ボンネット", "ワイパー",
    "バッテリー", "プラグ", "ベルト", "ホース", "ポンプ",
    "センサー", "ハーネス", "配線", "ヒューズ", "リレー",
    "ペーパークラフト", "ノベルティ", "カバー", "鍵",
    "エンジン単体", "ミッション単体", "ドア単体",
]
_MARCADORES_CARRO_INTEIRO = [
    "車両本体", "本体価格", "諸費用", "車検", "走行距離",
    "走行", "年式", "自賠責", "リサイクル", "乗車定員",
    "名義変更", "現車確認", "試乗", "車体番号", "型式",
    "グレード", "中古車", "軽自動車", "at車", "mt車", "cvt",
    "4wd", "ターボ", "ワンオーナー", "禁煙車", "修復歴",
]
_PALAVRAS_PECA_PEDIDO = ["rack", "peça", "peca", "acessório",
                         "acessorio", "para o", "pro ", "pra "]


def veiculo_inteiro_want(want):
    """True quando a procura e o carro em si: so marca+modelo
    (<=3 tokens) ou texto diz carro/veiculo inteiro. Pedido de
    peca/acessorio pro carro nao entra."""
    what = norm(want.get("what") or "")
    texto = what + " " + norm(want.get("details") or "")
    if any(w in texto for w in _PALAVRAS_PECA_PEDIDO):
        return False
    if any(w in texto for w in ("carro inteiro", "veículo inteiro",
                                "veiculo inteiro", "o carro em si")):
        return True
    toks = tokens_of(want.get("what") or "")
    return (len(toks) <= 3
            and any(m in what for m in _MARCAS_CARRO)
            and len(toks) >= 2)


def classify_vehicle(it, t, ceiling):
    """Tiers pra procura de veiculo inteiro. Fit = modelo no
    titulo + marcador de carro inteiro + nenhum marcador de
    peca + preco plausivel. Peca vira example com motivo."""
    price = it["price"]
    peca = next((m for m in _MARCADORES_PECA if m in t), None)
    modelos = [m for m in _MODELOS_CONHECIDOS if m in t]
    inteiro = [m for m in _MARCADORES_CARRO_INTEIRO if m in t]
    if re.search(r"(19|20)\d{2}年", t):
        inteiro.append("ano")
    if re.search(r"[0-9,]+(\.[0-9]+)?\s*(万)?\s*(km|キロ)", t):
        inteiro.append("km")
    if peca or len(modelos) >= 3:
        motivo = (f"parece peça/acessório ({peca}), não o carro "
                  "inteiro" if peca else
                  "título lista vários modelos — é lista de "
                  "encaixe de peça, não um carro")
        return "example", motivo, 0
    forte = any(m in t for m in ("車両本体", "本体価格", "中古車"))
    if forte or len(inteiro) >= 2:
        if price is not None and price < 20000:
            return ("unconfirmed",
                    "marcador de carro inteiro, mas preço baixo "
                    "demais pra veículo — conferir se é o carro "
                    "ou só entrada/lance inicial", 0)
        if ceiling is not None and price is not None \
                and price > ceiling:
            return "near", f"passou do teto em ¥{price-ceiling:,}", 0
        return "fit", None, 0
    if len(inteiro) == 1:
        return ("unconfirmed",
                "pode ser o carro, mas o título só traz um sinal "
                "de veículo inteiro — conferir ano/km/shaken", 0)
    return ("example",
            "só cita o modelo, sem ano/km/shaken — não dá pra "
            "afirmar que é o carro inteiro", 1)


# ---------------- verdict (the resuminho) ----------------
# A short human-style briefing built ONLY by rules over fields the robot
# actually collected — no LLM, no invented numbers. A fact the robot
# does not have (exact shipping fee, a shop it cannot place) is left
# out, never guessed.

# Substrings found in Up Garage shop names → (PT label, in Kanto?).
# Kanto = the prefectures Fabricio can realistically drive to from Gyoda.
PLACES = [
    ("札幌", "Sapporo", False), ("仙台", "Sendai", False),
    ("横浜", "Yokohama", True), ("川崎", "Kawasaki", True),
    ("名古屋", "Nagoya", False), ("神戸", "Kobe", False),
    ("北海道", "Hokkaido", False), ("青森", "Aomori", False),
    ("岩手", "Iwate", False), ("宮城", "Miyagi", False),
    ("秋田", "Akita", False), ("山形", "Yamagata", False),
    ("福島", "Fukushima", False), ("茨城", "Ibaraki", True),
    ("栃木", "Tochigi", True), ("群馬", "Gunma", True),
    ("埼玉", "Saitama", True), ("千葉", "Chiba", True),
    ("東京", "Tóquio", True), ("神奈川", "Kanagawa", True),
    ("新潟", "Niigata", False), ("富山", "Toyama", False),
    ("石川", "Ishikawa", False), ("福井", "Fukui", False),
    ("山梨", "Yamanashi", False), ("長野", "Nagano", False),
    ("岐阜", "Gifu", False), ("静岡", "Shizuoka", False),
    ("愛知", "Aichi", False), ("三重", "Mie", False),
    ("滋賀", "Shiga", False), ("京都", "Kyoto", False),
    ("大阪", "Osaka", False), ("兵庫", "Hyogo", False),
    ("奈良", "Nara", False), ("和歌山", "Wakayama", False),
    ("鳥取", "Tottori", False), ("島根", "Shimane", False),
    ("岡山", "Okayama", False), ("広島", "Hiroshima", False),
    ("山口", "Yamaguchi", False), ("徳島", "Tokushima", False),
    ("香川", "Kagawa", False), ("愛媛", "Ehime", False),
    ("高知", "Kochi", False), ("福岡", "Fukuoka", False),
    ("佐賀", "Saga", False), ("長崎", "Nagasaki", False),
    ("熊本", "Kumamoto", False), ("大分", "Oita", False),
    ("宮崎", "Miyazaki", False), ("鹿児島", "Kagoshima", False),
    ("沖縄", "Okinawa", False),
]


def place_of(item):
    """(label, in_kanto) from the shop name — None when the robot cannot
    place the shop, in which case the verdict says nothing about distance."""
    shop = item.get("shop") or ""
    for jp, label, kanto in PLACES:
        if jp in shop:
            return label, kanto
    return None


def short_title(title, n=40):
    title = (title or "").strip()
    return title if len(title) <= n else title[:n] + "…"


def fmt_end(iso):
    """'2026-11-27T22:00:00+09:00' → '27/11 às 22:00' (None if unparsable)."""
    try:
        return datetime.fromisoformat(iso).strftime("%d/%m às %H:%M")
    except (TypeError, ValueError):
        return None


def yen_txt(price):
    return f"¥{price:,}" if price is not None else "preço no anúncio"


def is_complete_title(it):
    """Conservative title-only read: names a full system/base and does
    not admit to being the unit alone."""
    t = norm(it["title"])
    return (any(m in t for m in ("システムキャリア", "ベースキャリア"))
            and "本体のみ" not in t)


def is_complete_verified(it):
    """Verified from the seller's own description (Up Garage detail):
    NOT unit-only, and the kit enumerates keys AND mounting bolts."""
    return (it.get("unit_only") is False
            and bool(it.get("has_keys")) and bool(it.get("has_bolts")))


def build_verdict(want, profile, fits, near, examples):
    """The resuminho: 0–5 short PT lines. Every number comes from the
    items themselves. Lines whose facts are missing are omitted."""
    ceiling = want.get("ceiling")
    lines = []
    best = fits[0] if fits else None

    # ---- headline ----
    if best is not None:
        virtues = ["encaixe confirmado" if profile else "confere com a procura"]
        if (ceiling is not None and best["price"] is not None
                and best["price"] < ceiling):
            virtues.append(f"¥{ceiling - best['price']:,} abaixo do teto")
        place = place_of(best)
        if place:
            virtues.append(f"loja em {place[0]}")
        head = (f"O achado: {short_title(best['title'], 42)} por "
                f"{yen_txt(best['price'])} — " + ", ".join(virtues))
        caveats = []
        if best["kind"] == "auction":
            if best.get("buyout"):
                c = f"é leilão — compra imediata por ¥{best['buyout']:,}"
            else:
                c = "é leilão — o preço mostrado é o lance atual"
            end = fmt_end(best.get("end_time"))
            if end:
                c += f", termina {end}"
            caveats.append(c)
        if best.get("unit_only"):
            caveats.append("é só o corpo (本体のみ) — sem chaves/parafusos "
                           "listados no anúncio")
        head += ". Mas " + "; ".join(caveats) + "." if caveats else "."
        lines.append(head)
    elif near:
        top = near[0]
        line = (f"Nada fechado hoje: o mais perto é "
                f"{short_title(top['title'], 42)} por {yen_txt(top['price'])}")
        if top.get("over"):
            line += f" (+¥{top['over']:,} do teto)"
        lines.append(line + ".")
    else:
        lines.append("Nada fechado hoje — e nada nem perto do teto "
                     "nesta varredura.")

    # ---- attention: cheapest candidate carrying a catch ----
    def catches(it):
        out = []
        if it["kind"] == "auction":
            end = fmt_end(it.get("end_time"))
            out.append("é leilão" + (f" (termina {end})" if end else ""))
        if it.get("unit_only"):
            out.append("é só o corpo (本体のみ)")
        place = place_of(it)
        if place and not place[1]:
            out.append(f"loja longe, em {place[0]} — some o frete "
                       "antes de comparar")
        if (it.get("unit_only") is False and it.get("has_keys")
                and not it.get("has_bolts")):
            out.append("o anúncio lista corpo e chaves, mas não os "
                       "parafusos de fixação")
        return out

    cands = []
    for it in fits[1:] + near:
        if it["price"] is None:
            continue
        c = catches(it)
        if c:
            cands.append((it["price"], it, c))
    cands.sort(key=lambda x: x[0])
    if cands:
        _, trap, c = cands[0]
        lines.append(f"Cuidado: {short_title(trap['title'])} por "
                     f"¥{trap['price']:,} — " + "; ".join(c) + ".")

    # ---- price ruler: cheapest honestly-complete near-miss ----
    ruler = None
    if profile and near:
        priced = [it for it in near if it["price"] is not None]
        pool = ([it for it in priced if is_complete_verified(it)]
                or [it for it in priced if is_complete_title(it)])
        if pool:
            ruler = min(pool, key=lambda x: x["price"])
    if ruler is not None:
        line = (f"Conjunto completo de verdade começa em "
                f"¥{ruler['price']:,} ({ruler['source']})")
        if is_complete_verified(ruler):
            line += " — com chaves e parafusos listados no anúncio"
        place = place_of(ruler)
        if place and not place[1]:
            line += (f"; mas a loja é em {place[0]}, longe — some o "
                     "frete antes de comparar")
        lines.append(line + ".")

    # ---- missing piece: base bought, snowboard attachment still needed ----
    if profile and best is not None and examples:
        t = norm(best["title"])
        is_base = any(m in t for m in ("システムキャリア", "ベースキャリア",
                                       "ルーフキャリア"))
        has_attach = any(m in t for m in profile["attach_markers"])
        attach_ex = [e for e in examples
                     if "acessório de prancha" in (e.get("reason") or "")
                     and e["price"] is not None]
        if is_base and not has_attach and attach_ex:
            e = min(attach_ex, key=lambda x: x["price"])
            lines.append(f"Falta o acessório de prancha — ele aparece por "
                         f"~¥{e['price']:,} ({e['source']}); monta em "
                         "cima dessa base.")
    return lines[:5]


# ---------------- main ----------------

def _produto_fresco_anterior(want):
    """B26: guarda de frescor do produto (espelho da de 20h dos
    fatos, que so existia em hunt_fact): entrega de produto com
    fits, sem erro e sem carimbo de reclassificacao, com menos de
    20h, volta como esta — o turno completo nao recaça o mesmo
    QUERO pra sempre. Entrega VAZIA (fits_total 0), com eye_error
    ou com requer_reclassificacao NAO e fresca: e falha/rascunho,
    e falha se recaça."""
    prev_file = BASE / f"results-{want.get('number')}.json"
    if not prev_file.exists():
        return None
    try:
        prev = json.loads(prev_file.read_text(encoding="utf-8"))
        age_h = (datetime.now(JST) - datetime.fromisoformat(
            prev["swept_at"])).total_seconds() / 3600
    except Exception:
        return None
    if veiculo_inteiro_want(want) \
            and not prev.get("regra_veiculo_inteiro"):
        return None  # entrega antiga classificou peca como carro
    if age_h < 20 and not prev.get("eye_error") \
            and not prev.get("parcial") \
            and not prev.get("requer_reclassificacao") \
            and prev.get("fits_total"):
        log(f"product delivery still fresh ({age_h:.1f}h) — "
            "skipping the re-sweep")
        return prev
    return None


def hunt(want):
    fresco = _produto_fresco_anterior(want)
    if fresco is not None:
        return fresco
    what = want["what"]
    details = want.get("details") or ""
    ceiling = want.get("ceiling")
    jp_queries = _prod_queries_for(want)
    queries = (jp_queries + [what]
               + ([details] if details else []))
    what_toks = tokens_of(what)
    phrase = norm(what)
    # B2: a classificacao roda contra o plano JP + sinonimos,
    # nao contra os tokens PT crus.
    term_groups = _term_groups(want, jp_queries)
    profile = fitment_profile_for(want)
    veiculo = veiculo_inteiro_want(want) and not profile
    if veiculo:
        for q in (f"{what} 中古車", f"{what} 車両本体",
                  f"{what} 車検 走行距離"):
            if q not in queries:
                queries.insert(0, q)
        log("veiculo inteiro: buscas miram carro, nao peca")
    if profile:
        for q in profile["queries"]:
            if q not in queries:
                queries.append(q)
        log(f"fitment profile active: {profile['car_label']} "
            f"(sweep queries: {len(queries)})")

    all_items, source_status = [], []
    for name, fn in SOURCES:
        try:
            got = fn(queries)
            source_status.append({"name": name, "status": "ok", "found": len(got)})
            all_items.extend(got)
            log(f"{name}: {len(got)} listings swept")
        except Exception as e:  # one source failing never kills the run
            source_status.append({"name": name, "status": f"error: {type(e).__name__}",
                                  "found": 0})
            log(f"{name}: FAILED {type(e).__name__}: {e}")
        time.sleep(SLEEP_BETWEEN)

    rakuten_note = rakuten_new_price_note(queries)
    swept = len(all_items)
    fits, near, unconfirmed, examples = [], [], [], []
    rejected, seen_urls = 0, set()
    for it in all_items:
        if it["url"] in seen_urls:
            rejected += 1
            continue
        seen_urls.add(it["url"])
        t = norm(it["title"])
        if profile:
            tier, reason, prio = classify_with_profile(it, t, profile, ceiling)
        elif veiculo:
            tier, reason, prio = classify_vehicle(it, t, ceiling)
        else:
            tier, reason, prio = classify_generic(
                it, t, what_toks, phrase, ceiling,
                term_groups=term_groups)
        if tier == "fit":
            fits.append(it)
            continue
        rejected += 1  # everything not a confirmed fit counts as discarded
        if tier == "reject":
            continue
        entry = dict(it)
        entry["reason"] = reason
        if tier == "near":
            if ceiling is not None and it["price"] is not None:
                entry["over"] = it["price"] - ceiling
            near.append(entry)
        elif tier == "unconfirmed":
            unconfirmed.append(entry)
        else:
            entry["_prio"] = prio
            examples.append(entry)

    by_price = lambda x: (x["price"] is None,
                          x["price"] if x["price"] is not None else 0)
    fits.sort(key=by_price)
    near.sort(key=by_price)
    unconfirmed.sort(key=by_price)
    # examples: attachment-only first (the trap Fabricio named), then
    # other-model, then part-only — cheapest first inside each family
    examples.sort(key=lambda x: (x["_prio"], by_price(x)))
    near_total, unconfirmed_total = len(near), len(unconfirmed)
    near, unconfirmed, examples = near[:5], unconfirmed[:3], examples[:2]
    for e in examples:
        e.pop("_prio", None)

    # Enrich the SHOWN Up Garage items with their detail records (shop,
    # auction truth, 本体のみ, parts) — the verdict rules read these.
    for it in fits[:10] + near + unconfirmed + examples:
        if it["source"] == "Up Garage":
            enrich_upgarage(it)
    track_shouts = _track_update(want, fits)
    verdict = build_verdict(want, profile, fits, near, examples)

    notes = []
    ok_sources = [s["name"] for s in source_status if s["status"] == "ok"]
    bad_sources = [s["name"] for s in source_status if s["status"] != "ok"]
    if bad_sources:
        if rakuten_note:
            notes.append(rakuten_note)
        notes.append("Fontes que não responderam nesta varredura: " + ", ".join(bad_sources) +
                     ". O robô tenta de novo na próxima.")
    if any(f["kind"] == "auction" and f["source"] == "Yahoo! Auctions"
           for f in fits + near + unconfirmed):
        notes.append("Itens do Yahoo! Auctions mostram o lance atual — o preço pode subir "
                     "até o fim do leilão.")
    if any(f["kind"] == "auction" and f["source"] == "Up Garage"
           for f in fits + near + unconfirmed):
        notes.append("No Up Garage, item marcado como leilão tem a data de término no "
                     "anúncio — e o preço exibido é o da compra imediata, quando ela existe.")
    if ceiling is not None:
        cheap = [f for f in fits if f["price"] is not None and f["price"] <= ceiling * 0.4]
        if cheap:
            notes.append(f"{len(cheap)} achado(s) muito abaixo do teto (≤40%): confira estado, "
                         "fotos e vendedor antes de fechar — preço baixo demais também é sinal.")
    if not fits and near:
        top = near[0]
        title = top["title"]
        if len(title) > 48:
            title = title[:48] + "…"
        notes.append(f"O mais perto: {title} por ¥{top['price']:,} — "
                     f"¥{top['over']:,} acima do teto.")
    if unconfirmed:
        car = profile["car_label"] if profile else "carro"
        notes.append(f"{len(unconfirmed)} anúncio(s) do tipo certo, mas o título não "
                     f"confirma o encaixe na {car} — estão no QUASE pra você conferir.")
    if not fits and not near:
        notes.append("Nada dentro do teto e das especificações por enquanto — a procura "
                     "continua viva e o robô segue vigiando.")

    results = {
        "want_number": want.get("number"),
        "want_what": what,
        "swept_at": datetime.now(JST).isoformat(timespec="seconds"),
        "fits": fits[:30],
        "fits_total": len(fits),
        "near": near,
        "near_total": near_total,
        "unconfirmed": unconfirmed,
        "unconfirmed_total": unconfirmed_total,
        "examples": examples,
        "swept": swept,
        "rejected": rejected,
        "sources": source_status,
        "notes": notes,
        "shout": track_shouts,
        "verdict": verdict,
        "regra_veiculo_inteiro": bool(veiculo),
    }
    # B26: 0 fits por rejeicao de classificacao (token/termo
    # faltando) NAO e entrega definitiva — ganha o carimbo
    # requer_reclassificacao: a pista expressa pode recaçar depois
    # de uma correcao do classificador, e a guarda de frescor nao
    # congela o QUERO (foi o que congelou o 116 pra sempre).
    if not fits and profile is None and swept:
        results["requer_reclassificacao"] = True
    log(f"delivery ready: {len(fits)} fits / {near_total} near / "
        f"{unconfirmed_total} unconfirmed / {len(examples)} examples / "
        f"{swept} swept / {rejected} rejected "
        f"(sources ok: {', '.join(ok_sources)})")
    return results


# ---------------- the eye (fact hunts) ----------------
# The eye reads official pages and answers ONLY what the page says.
# The algorithm leashes it: a verdict without a verbatim quote found
# in the fetched page text is downgraded to "nao_diz". AI perceives,
# the algorithm decides — the eye never invents.

SOCIAL_HOSTS = ("instagram.com", "x.com", "twitter.com",
                "youtube.com", "facebook.com", "tiktok.com")

AGGREGATOR_HOSTS = (
    "jalan.net", "rakuten.co.jp", "tripadvisor", "jtb.co.jp",
    "booking.com", "expedia", "hotels.com", "ikyu.com", "agoda",
    "trivago", "relux.jp", "rurubu", "nifty.com", "yahoo.co.jp", "google.",
    "amazon.", "trip.com", "kkday", "klook", "iko-yo.net", "rtrp.jp",
)

# The mix, with hierarchy (Fabricio, 2026-11-28): a place's OWN page
# (or an official body speaking for it) carries the verdict; articles,
# blogs and roundups only add context WITHOUT the seal — they help
# find places and tell the mood, they never change a verdict.
ARTICLE_HOSTS = (
    "web-komachi.com", "nagano-webtown.net", "mamnavi.com",
    "oyakotabimap.com",
)
ARTICLE_TITLE_MARKS = ("まとめ", "ランキング", "おすすめ", "特集",
                       "厳選", "レポ", "体験談", "口コミ")


def candidate_layer(cand):
    host = urllib.parse.urlparse(cand["url"]).netloc.lower()
    if any(a in host for a in ARTICLE_HOSTS):
        return "artigo"
    if any(m in (cand.get("title") or "") for m in ARTICLE_TITLE_MARKS):
        return "artigo"
    return "oficial"


def extract_main_text(html):
    """The sieve (trafilatura, Apache-2.0, plugged 2026-11-28):
    strips menus/footers/ads and keeps the page's real body.
    Measured on the Tonbo page it kept both facts but threw away
    95% of the page - so it is used ONLY where losing side boxes
    costs nothing (article layer) or where the crude strip came
    back empty. Official pages keep the full crude text: rules
    live in tables and footers, and a fact hunter loses nothing.
    Lazy import: absent library = no sieve, nothing breaks."""
    try:
        import trafilatura
        t = trafilatura.extract(html or "", favor_precision=True)
        return (t or "").strip()
    except Exception:
        return ""


def html_to_text(html):
    h = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\\1>", " ", html or "")
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    return re.sub(r"\\s+", " ", unescape(h)).strip()


def gemini_json(prompt):
    if not GEMINI_KEY:
        raise RuntimeError("GEMINI_API_KEY missing — the eye is off")
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.1,
                             "responseMimeType": "application/json"},
    }
    last = None
    for model in GEMINI_MODELS:
        if model in _GEMINI_DEAD:
            continue
        url = ("https://generativelanguage.googleapis.com/v1beta/"
               "models/" + model + ":generateContent")
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), method="POST",
            headers={"Content-Type": "application/json",
                     "User-Agent": UA,
                     "x-goog-api-key": GEMINI_KEY})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read().decode("utf-8", "replace"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)
        except Exception as e:
            if getattr(e, "code", None) == 404:
                _GEMINI_DEAD.add(model)
                log(f"eye: modelo gemini {model} nao existe (404) "
                    "— fora da cadeia nesta rodada")
                last = e
                continue
            raise
    if last is not None:
        raise last
    raise RuntimeError("gemini: nenhum modelo da cadeia respondeu")


def groq_json(prompt, model=None):
    if not GROQ_KEY:
        raise RuntimeError("GROQ_API_KEY missing — the Groq lens is off")
    payload = {
        "model": model or GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "response_format": {"type": "json_object"},
    }
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json",
                 "User-Agent": UA,
                 "Authorization": "Bearer " + GROQ_KEY})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read().decode("utf-8", "replace"))
    text = (data["choices"][0]["message"]["content"] or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-z]*\s*|\s*```$", "", text).strip()
    return json.loads(text)


_EYE_DOWN = set()
_EYE_LAST = {"provider": "groq"}
_EYE_ROT = {"i": 0}
EYE_ERRORS = {}
# Contador de chamadas logicas ao olho (Pacote B, 2026-11-30):
# uma chamada = uma invocacao de eye_json, qualquer que seja a
# lente que atendeu. Serve pra MEDIR o custo de cada entrega
# (base["eye_calls"]) sem instrumentacao temporaria.
_EYE_CALLS = [0]
_EYE_REST_UNTIL = {}
_EYE_STRIKES = {}


class _EstacionaAbort(Exception):
    """Orcamento de olho DESTA estacao estourou (sistema
    estaciona-e-segue, 2026-12-01): a leitura para no meio, a
    estacao e ESTACIONADA na pilha das dificeis com motivo TEMPO
    e o turno segue pra proxima — em vez de moer numa estacao so.
    Diferente da EyeQuotaAbort: cota e problema da frota; orcamento
    e o preco desta estacao."""


def _orcamento_estacao():
    """Orcamento de chamadas de olho da estacao da vez: maior na
    passada de refazer (DIFICEIS_REFAZ=1)."""
    if dificeis is not None:
        return dificeis.orcamento(
            redo=bool(os.environ.get("DIFICEIS_REFAZ")))
    return 24 if os.environ.get("DIFICEIS_REFAZ") else 12


class EyeQuotaAbort(Exception):
    """Cota do olho fora de combate NESTE momento (proposta 3 da
    auditoria de velocidade, aprovada 2026-11-30): TODAS as lentes
    estao descansando ou fora do turno (3 strikes) e a espera
    minima passa de 120s. Em vez de queimar o turno dormindo
    (medido: esperas de ate 320s por chamada), quem le aborta a
    estacao como eye_error pelo caminho de sempre — a entrega
    parcial ja salva e o proximo turno/pista rele a estacao.
    code=429: a mensagem de entrega trata como cota, nao piscada."""
    code = 429


def _is_limit_error(e):
    if getattr(e, "code", None) == 429:
        return True
    s = str(e)
    return "429" in s or "rate_limit" in s or "RESOURCE_EXHAUSTED" in s


def _err_detail(e):
    """Short, safe description of a provider error for the delivery:
    type + HTTP code + a slice of the API's own message (never a key)."""
    code = getattr(e, "code", None)
    body = ""
    if code is not None:
        try:
            body = e.read().decode("utf-8", "replace")[:220]
        except Exception:
            body = ""
    if not body:
        body = str(e)[:220]
    return f"{type(e).__name__} code={code}: {body}".strip()


class _OrLimite(Exception):
    """Orcamento diario do OpenRouter esgotado: code=429 pro
    eye_json tratar como cota — a lente descansa/strikeia e o
    rodizio segue com as outras, igualzinho as demais."""
    code = 429


def _or_orcamento_consome():
    """Debita 1 pedido do orcamento do dia (UTC — e o dia que a
    conta gratis usa) e grava na hora no heartbeat.json. False
    = orcamento esgotado, nem tentar. Debita por TENTATIVA:
    pedido que a API recusa tambem conta no teto dela."""
    d = _saude_load()
    hoje = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if d.get("or_dia") != hoje:
        d["or_dia"] = hoje
        d["or_usados"] = 0
    try:
        usados = int(d.get("or_usados", 0))
    except Exception:
        usados = 0
    if usados >= OR_ORCAMENTO_DIA:
        return False
    d["or_usados"] = usados + 1
    _saude_save(d)
    return True


def openrouter_json(prompt):
    """OpenRouter lens (3a do rodizio, ACESA em 2026-11-30):
    cadeia de modelos ":free" APROVADOS no gabarito (OR_MODELS),
    espelhando ghmodels_json — modelo morto (404/indisponivel)
    sai de cena no turno, 429 tenta o proximo modelo da cadeia
    e, se todos responderem 429, o ultimo 429 sobe pro eye_json
    aplicar descanso/strike na lente inteira. Resposta ilegivel
    (JSON quebrado) tambem cai pro proximo modelo. TRAVAS:
    (1) so sai pedido pra modelo terminado em ":free" —
    conferido de novo aqui, um por um, na hora do envio (a
    conta nao tem creditos: pago nao roda nem por engano);
    (2) orcamento diario interno de 45 pedidos (a conta gratis
    corta em 50/dia UTC), debitado por tentativa no
    heartbeat.json — esgotou, levanta _OrLimite e o rodizio
    segue sem a lente. Overflow puro: nunca ponto de falha."""
    if not OR_KEY:
        raise RuntimeError("OPENROUTER_API_KEY missing — lens off")
    modelos = [m for m in OR_MODELS if _or_livre(m)]
    if not modelos:
        raise RuntimeError(
            "openrouter: nenhum modelo :free aprovado na lista")
    last = None
    for model in modelos:
        if model in _OR_DEAD:
            continue
        if not _or_orcamento_consome():
            log("eye: openrouter orcamento diario esgotado "
                f"({OR_ORCAMENTO_DIA} pedidos) — a lente fica "
                "fora ate amanha (UTC)")
            raise _OrLimite("openrouter: orcamento diario esgotado")
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1,
        }
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"), method="POST",
            headers={"Content-Type": "application/json",
                     "User-Agent": UA,
                     "Authorization": "Bearer " + OR_KEY})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read().decode("utf-8", "replace"))
            text = (data["choices"][0]["message"]["content"]
                    or "").strip()
            if text.startswith("```"):
                text = re.sub(r"^```[a-z]*\s*|\s*```$", "",
                              text).strip()
            out = json.loads(text)
            log(f"eye: openrouter respondeu com {model}")
            return out
        except urllib.error.HTTPError as e:
            code = getattr(e, "code", None)
            try:
                body = e.read().decode("utf-8", "replace")[:300]
            except Exception:
                body = ""
            if code == 404 or ("model" in body.lower()
                               and code in (400, 404, 422)):
                _OR_DEAD.add(model)
                log(f"eye: modelo openrouter {model} indisponivel "
                    f"({code}: {body[:120]}) — tentando o proximo")
                last = e
                continue
            if code == 429:
                log(f"eye: openrouter {model} respondeu 429 — "
                    "tentando o proximo modelo da lente")
                last = e
                continue
            raise
        except (ValueError, KeyError, IndexError, TypeError) as e:
            log(f"eye: openrouter {model} respondeu ilegivel "
                f"({type(e).__name__}) — tentando o proximo modelo")
            last = e
            continue
    if last is not None:
        raise last
    raise RuntimeError("openrouter: nenhum modelo da cadeia respondeu")


_GHM_DEAD = set()
GHM_LAST_HEADERS = {}


def ghmodels_json(prompt):
    """GitHub Models lens (Nivel 4): OpenAI-compatible chat
    completions em models.github.ai, autenticado com o
    GITHUB_TOKEN da rodada. Modelo primario openai/gpt-4o-mini;
    se ele nao existir/responder, cai pro
    meta/llama-3.3-70b-instruct (mesma conta, balde proprio).
    Mesmo contrato JSON dos outros plugs OpenAI-compatíveis
    (espelha openrouter_json: sem response_format, que nem todo
    modelo do catalogo aceita; o prompt ja manda JSON puro e a
    limpeza de cercas ``` e a mesma). Erros 429 sobem pro
    eye_json, que aplica descanso/strike na lente "ghmodels"
    como faz com as outras. Os cabecalhos x-ratelimit-* da
    ultima resposta ficam em GHM_LAST_HEADERS e vao pro log."""
    if not GHM_KEY:
        raise RuntimeError("GITHUB_TOKEN missing — lens off")
    last = None
    for model in GHM_MODELS:
        if model in _GHM_DEAD:
            continue
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1,
        }
        req = urllib.request.Request(
            "https://models.github.ai/inference/chat/completions",
            data=json.dumps(payload).encode("utf-8"), method="POST",
            headers={"Content-Type": "application/json",
                     "User-Agent": UA,
                     "Authorization": "Bearer " + GHM_KEY})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                for h in ("x-ratelimit-limit-requests",
                          "x-ratelimit-remaining-requests",
                          "x-ratelimit-limit-tokens",
                          "x-ratelimit-remaining-tokens",
                          "x-ratelimit-reset-requests"):
                    v = r.headers.get(h)
                    if v is not None:
                        GHM_LAST_HEADERS[h] = v
                data = json.loads(r.read().decode("utf-8", "replace"))
            if GHM_LAST_HEADERS:
                log("eye: ghmodels limites " + ", ".join(
                    f"{k}={v}" for k, v in
                    sorted(GHM_LAST_HEADERS.items())))
            text = (data["choices"][0]["message"]["content"]
                    or "").strip()
            if text.startswith("```"):
                text = re.sub(r"^```[a-z]*\s*|\s*```$", "",
                              text).strip()
            return json.loads(text)
        except urllib.error.HTTPError as e:
            code = getattr(e, "code", None)
            try:
                body = e.read().decode("utf-8", "replace")[:300]
            except Exception:
                body = ""
            if code == 404 or "model" in body.lower() and \
                    code in (400, 404, 422):
                _GHM_DEAD.add(model)
                log(f"eye: modelo ghmodels {model} indisponivel "
                    f"({code}: {body[:120]}) — tentando o proximo")
                last = e
                continue
            if code == 429:
                log(f"eye: ghmodels {model} respondeu 429 — "
                    "tentando o proximo modelo da lente")
                last = e
                continue
            raise
    if last is not None:
        raise last
    raise RuntimeError("ghmodels: nenhum modelo da cadeia respondeu")


class _CfLimite(Exception):
    """Orcamento diario da Cloudflare esgotado (ou a cota
    gratis de neurons do dia acabou): code=429 pro eye_json
    tratar como cota — a lente descansa/strikeia e o rodizio
    segue com as outras, igualzinho as demais."""
    code = 429


def _cf_orcamento_consome():
    """Debita 1 chamada do orcamento do dia (UTC — e o dia que
    a cota gratis da Cloudflare usa) e grava na hora no
    heartbeat.json. False = orcamento esgotado, nem tentar.
    Debita por TENTATIVA: chamada que a API recusou por cota
    tambem conta no teto dela."""
    d = _saude_load()
    hoje = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if d.get("cf_dia") != hoje:
        d["cf_dia"] = hoje
        d["cf_usados"] = 0
    try:
        usados = int(d.get("cf_usados", 0))
    except Exception:
        usados = 0
    if usados >= CF_ORCAMENTO_DIA:
        return False
    d["cf_usados"] = usados + 1
    _saude_save(d)
    return True


def cloudflare_json(prompt):
    """Cloudflare Workers AI lens (5a do rodizio, Nivel 5):
    cadeia de modelos APROVADOS no gabarito (CF_MODELS) no
    endpoint COMPATIVEL COM OPENAI da conta
    (/accounts/{id}/ai/v1/chat/completions) — o mesmo formato
    de pedido/resposta do openrouter_json e do ghmodels_json,
    por isso a cola e a minima possivel: o parse
    choices[0].message.content, a limpeza de cercas ``` e a
    disciplina de erros sao copias das lentes irmaes. O
    endpoint nativo /ai/run/{modelo} devolveria
    result.response — formato so dele, cola a mais pra nada.
    Modelo morto (404/indisponivel) sai de cena no turno; 429
    tenta o proximo modelo da cadeia; o estouro da cota gratis
    de neurons chega como erro com "neuron" (ou o codigo 8006)
    no corpo — vira _CfLimite (cota) em vez de erro comum, pra
    lente descansar em vez de strikeiar a toa. Resposta ilegivel
    (JSON quebrado) cai pro proximo modelo. Orcamento interno
    de CF_ORCAMENTO_DIA chamadas/dia, debitado por tentativa
    no heartbeat.json. Overflow puro: nunca ponto de falha —
    qualquer erro sobe pro eye_json, que descansa/strikeia a
    lente "cloudflare" como faz com as outras."""
    if not CF_TOKEN or not CF_ACCOUNT:
        raise RuntimeError(
            "CLOUDFLARE_API_TOKEN/ACCOUNT_ID missing — lens off")
    if not CF_MODELS:
        raise RuntimeError(
            "cloudflare: nenhum modelo aprovado na lista")
    url = ("https://api.cloudflare.com/client/v4/accounts/"
           + CF_ACCOUNT + "/ai/v1/chat/completions")
    last = None
    for model in CF_MODELS:
        if model in _CF_DEAD:
            continue
        if not _cf_orcamento_consome():
            log("eye: cloudflare orcamento diario esgotado "
                f"({CF_ORCAMENTO_DIA} chamadas) — a lente fica "
                "fora ate amanha (UTC)")
            raise _CfLimite("cloudflare: orcamento diario esgotado")
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1,
        }
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={"Content-Type": "application/json",
                     "User-Agent": UA,
                     "Authorization": "Bearer " + CF_TOKEN})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read().decode("utf-8", "replace"))
            text = (data["choices"][0]["message"]["content"]
                    or "").strip()
            if text.startswith("```"):
                text = re.sub(r"^```[a-z]*\s*|\s*```$", "",
                              text).strip()
            out = json.loads(text)
            log(f"eye: cloudflare respondeu com {model}")
            return out
        except urllib.error.HTTPError as e:
            code = getattr(e, "code", None)
            try:
                body = e.read().decode("utf-8", "replace")[:300]
            except Exception:
                body = ""
            baixo = body.lower()
            if "neuron" in baixo or "8006" in body:
                log(f"eye: cloudflare {model} bateu na cota "
                    f"gratis ({code}: {body[:120]}) — lente "
                    "tratada como cota")
                raise _CfLimite(
                    "cloudflare: cota gratis do dia esgotada")
            if code == 404 or ("model" in baixo
                               and code in (400, 404, 422)):
                _CF_DEAD.add(model)
                log(f"eye: modelo cloudflare {model} indisponivel "
                    f"({code}: {body[:120]}) — tentando o proximo")
                last = e
                continue
            if code == 429:
                log(f"eye: cloudflare {model} respondeu 429 — "
                    "tentando o proximo modelo da lente")
                last = e
                continue
            raise
        except (ValueError, KeyError, IndexError, TypeError) as e:
            log(f"eye: cloudflare {model} respondeu ilegivel "
                f"({type(e).__name__}) — tentando o proximo modelo")
            last = e
            continue
    if last is not None:
        raise last
    raise RuntimeError("cloudflare: nenhum modelo da cadeia respondeu")


def eye_json(prompt):
    """The eye (Fabricio's call, 2026-11-25; rodizio 2026-11-29):
    Groq reads first — as a ROTATION of models, because the free
    limit is per model: gpt-oss-120b, qwen3.8-27b and gpt-oss-20b
    are three separate buckets on the same account, each resting
    and sitting out on its own strikes. Gemini (Flash-Lite chain)
    is the second lens; OpenRouter, when keyed, the third; GitHub
    Models (Nivel 4) seria a quarta e ultima — overflow puro, com
    descanso/strike proprios no mesmo livro das outras — mas esta
    TRAVADA fora do rodizio (ver GHM_ENABLE: o host respondeu um
    stub "OK" ao token do Actions na prova de 2026-11-30; so
    entra com GHM_ENABLE=1 ou numa prova EYE_ONLY=ghmodels).
    Cloudflare Workers AI (Nivel 5) e a quinta lente: conta
    gratis propria do Fabricio (10 mil neurons/dia), overflow
    final, modelos aprovados no gabarito.
    EYE_ONLY=<lente> restringe o rodizio a uma lente so (prova
    do gabarito por lente). A lens
    that hits its PER-MINUTE free limit rests (65s, then 5 min)
    and comes back — the others keep working meanwhile. Only a
    lens that hits the limit 3 times sits out the rest of the run.
    The queue never stops."""
    _EYE_CALLS[0] += 1
    providers = []
    if GROQ_KEY and EYE_ONLY in ("", "groq"):
        rotulos = {"openai/gpt-oss-120b": "groq-120b",
                   "qwen/qwen3.8-27b": "groq-qwen",
                   "openai/gpt-oss-20b": "groq-20b"}
        for m in GROQ_MODELS:
            nome = rotulos.get(m, "groq-" + m.rsplit("/", 1)[-1])
            providers.append(
                (nome, lambda p, modelo=m: groq_json(p, modelo)))
    if GEMINI_KEY and EYE_ONLY in ("", "gemini"):
        providers.append(("gemini", gemini_json))
    if OR_KEY and EYE_ONLY in ("", "openrouter") and \
            (OR_MODELS or EYE_ONLY == "openrouter"):
        providers.append(("openrouter", openrouter_json))
    if GHM_KEY and EYE_ONLY in ("", "ghmodels") and \
            (GHM_ENABLE or EYE_ONLY == "ghmodels"):
        providers.append(("ghmodels", ghmodels_json))
    if CF_TOKEN and CF_ACCOUNT and \
            EYE_ONLY in ("", "cloudflare") and \
            (CF_MODELS or EYE_ONLY == "cloudflare"):
        providers.append(("cloudflare", cloudflare_json))
    if not providers:
        raise RuntimeError(
            "no eye key (GROQ_API_KEY/GEMINI_API_KEY/GITHUB_TOKEN)"
            + (f" or EYE_ONLY={EYE_ONLY} lens unavailable"
               if EYE_ONLY else "")
            + " — the eye is off")
    # Rodizio preventivo (2026-11-29): em vez de martelar um
    # modelo ate ele bater no limite (429, strike, descanso),
    # cada chamada COMECA pelo proximo modelo da fila — os
    # baldes drenam juntos e o 429 vira excecao, nao rotina.
    groq_lenses = [p for p in providers if p[0].startswith("groq")]
    other_lenses = [p for p in providers
                    if not p[0].startswith("groq")]
    if len(groq_lenses) > 1:
        k = _EYE_ROT["i"] % len(groq_lenses)
        _EYE_ROT["i"] += 1
        groq_lenses = groq_lenses[k:] + groq_lenses[:k]
    providers = groq_lenses + other_lenses
    last_err = None
    for _pass in range(2):
        for name, fn in providers:
            if name in _EYE_DOWN:
                continue
            if time.time() < _EYE_REST_UNTIL.get(name, 0):
                continue
            for attempt in (1, 2):
                try:
                    out = fn(prompt)
                    _EYE_LAST["provider"] = name
                    return out
                except Exception as e:
                    last_err = e
                    code = getattr(e, "code", None)
                    is_timeout = isinstance(e, TimeoutError)
                    if attempt == 1 and (code in (500, 502, 503, 504)
                                         or is_timeout):
                        wait = 10 if is_timeout else 20
                        why = ("timed out" if is_timeout
                               else f"answered {code}")
                        log(f"eye: {name} {why} (transient) — "
                            f"waiting {wait}s, retrying this lens")
                        time.sleep(wait)
                        continue
                    if _is_limit_error(e):
                        _EYE_STRIKES[name] = _EYE_STRIKES.get(name, 0) + 1
                        if _EYE_STRIKES[name] >= 3:
                            _EYE_DOWN.add(name)
                            log(f"eye: {name} hit its free limit 3x — "
                                "sitting out this run")
                        else:
                            rest = 65 if _EYE_STRIKES[name] == 1 else 300
                            _EYE_REST_UNTIL[name] = time.time() + rest
                            log(f"eye: {name} hit its free limit — "
                                f"resting {rest}s, other lens keeps going")
                    else:
                        EYE_ERRORS[name] = _err_detail(e)
                        log(f"eye: {name} failed ({type(e).__name__}) "
                            "— trying the other lens")
                    break
        if _pass == 0:
            agora = time.time()
            resting = [t for n, t in _EYE_REST_UNTIL.items()
                       if n not in _EYE_DOWN and t > agora]
            livres = [n for n, _f in providers
                      if n not in _EYE_DOWN
                      and _EYE_REST_UNTIL.get(n, 0) <= agora]
            if not livres:
                # Proposta 3 (auditoria, aprovada 2026-11-30):
                # nenhuma lente livre — ou todas descansando, ou
                # todas fora do turno. Espera de ate 120s ainda se
                # dorme (a lente volta e a estacao se completa);
                # alem disso, aborta a estacao como eye_error em
                # vez de dormir o turno fora.
                wait = (min(resting) - agora + 2) if resting else None
                if wait is None or wait > 120:
                    raise EyeQuotaAbort(
                        "todas as lentes do olho indisponiveis "
                        "(espera minima: "
                        + (f"{int(wait)}s" if wait is not None
                           else "sem fim — todas fora do turno"))
                log(f"eye: all lenses resting — waiting {int(wait)}s")
                time.sleep(wait)
                continue
            if resting:
                wait = min(resting) - agora + 2
                if wait <= 320:
                    log(f"eye: all lenses resting — waiting {int(wait)}s")
                    time.sleep(wait)
                    continue
        break
    if last_err is not None:
        raise last_err
    raise RuntimeError("both eye lenses are resting")


def eye_pace():
    """Free-tier pace between eye calls: Groq is fast (3s is gentle,
    e o rodizio espalha os modelos); Gemini Flash-Lite gratis e
    ~10 chamadas/minuto, entao 7s quando o Gemini serviu por ultimo
    (eram 13s, da era do Flash cheio a ~5/min)."""
    time.sleep(7 if _EYE_LAST["provider"] in ("gemini", "openrouter",
                                              "cloudflare")
               else 3)


def eye_plan(want):
    """One eye call: turn the PT want into JP searches + criteria."""
    prompt = (
        "Você é o planejador de buscas do Karutaro. O usuário procura um "
        "FATO ou LUGAR, não um produto.\n"
        f"Procura: \"{want.get('what')}\"\n"
        f"Detalhes/critérios: \"{want.get('details') or ''}\"\n"
        "Responda SOMENTE um JSON assim: "
        '{"queries": ["...","...","..."], "criteria": '
        '[{"id":"...","label":"...","ask_jp":"..."}]}\n'
        "- queries: 3 buscas em JAPONÊS para achar as páginas OFICIAIS dos "
        "lugares (inclua a palavra 公式 em pelo menos duas). Uma das "
        "buscas deve mirar a página de REGRAS do lugar — inclua nela "
        "よくある質問 ou 利用案内.\n"
        "- As buscas miram lugares INDIVIDUAIS (um banho, um parque), "
        "nunca matérias sobre o tema — artigos aparecem sozinhos nos "
        "resultados e viram contexto, sem selo.\n"
        "- Se os detalhes perguntarem onde DORMIR (車中泊・宿泊・"
        "pernoite), uma das buscas mira o OPERADOR da instalação "
        "(RVパーク・温泉・キャンプ場 + 公式): a página da estação "
        "costuma silenciar, e quem responde é o site de quem opera.\n"
        "- criteria: UMA pergunta por critério citado nos detalhes. "
        "id = palavra curta sem espaços; label = a pergunta em português, "
        "curta (ex.: \"Pode tatuagem?\"); ask_jp = a mesma pergunta em "
        "japonês; keywords = 2 a 4 palavras japonesas que a página usaria ao tratar do assunto (ex.: para tatuagem: タトゥー, 刺青, 入れ墨). Se os detalhes não citarem critério, crie um critério "
        "único a partir da procura."
    )
    plan = eye_json(prompt)
    queries = [q for q in plan.get("queries", []) if q][:3]
    criteria = []
    for c in plan.get("criteria", [])[:4]:
        if c.get("id") and c.get("ask_jp"):
            criteria.append({"id": str(c["id"]),
                             "label": str(c.get("label") or c["id"]),
                             "ask_jp": str(c["ask_jp"]),
                             "keywords": [str(k) for k in (c.get("keywords") or [])][:4]})
    if not queries:
        queries = [(want.get("what") or "") + " 公式"]
    if not criteria:
        criteria = [{"id": "geral", "label": want.get("details") or "Confere?",
                     "ask_jp": want.get("what") or ""}]
    return queries, criteria


def _parse_ddg(html, limit):
    out, seen = [], set()
    for m in re.finditer(r'href="([^"]+)"[^>]*>([^<]{2,120})</a>', html):
        href, title = m.group(1), unescape(m.group(2)).strip()
        um = re.search(r"[?&]uddg=([^&]+)", href)
        if um:
            href = urllib.parse.unquote(um.group(1))
        if not href.startswith("http") or href in seen:
            continue
        if "duckduckgo.com" in href:
            continue
        seen.add(href)
        out.append({"title": title, "url": href})
        if len(out) >= limit:
            break
    return out


def _parse_yahoo(html, limit):
    """Yahoo! Japan search: result titles are direct links
    (class sw-Card__titleInner) — no redirect wrapper."""
    out, seen = [], set()
    for m in re.finditer(
            r'<a href="([^"]+)" class="sw-Card__titleInner"[^>]*>(.*?)</a>',
            html, re.S):
        href = unescape(m.group(1))
        title = unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        if not href.startswith("http") or href in seen:
            continue
        seen.add(href)
        out.append({"title": title, "url": href})
        if len(out) >= limit:
            break
    return out


def _tavily_search(query, limit):
    payload = {"api_key": TAVILY_KEY, "query": query,
               "max_results": limit, "search_depth": "basic"}
    req = urllib.request.Request(
        "https://api.tavily.com/search",
        data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8", "replace"))
    return [{"title": x.get("title", ""), "url": x.get("url", "")}
            for x in data.get("results", []) if x.get("url")]


def web_search(query, limit=10):
    """Search for the fact hunt — no key needed. Yahoo! Japan
    first: from GitHub's runners DDG answers empty (IP
    reputation) — medido no hunter.log (auditoria 2026-11-30):
    o DDG html respondeu 0 vezes em 204 tentativas, e cada
    busca pagava essa pagina morta antes de chegar no Yahoo,
    que e quem responde de verdade. O DDG continua na fila
    (lite, depois html) pra quando o Yahoo falhar. Returns
    [{title, url}]."""
    if TAVILY_KEY:
        try:
            out = _tavily_search(query, limit)
            log(f"web search (tavily): {len(out)} results")
            if out:
                return out
        except Exception as e:
            log(f"web search failed (tavily): {type(e).__name__}")
    engines = (
        ("yahoo", "https://search.yahoo.co.jp/search?p=", _parse_yahoo),
        ("ddg-lite", "https://lite.duckduckgo.com/lite/?q=", _parse_ddg),
        ("ddg", "https://html.duckduckgo.com/html/?q=", _parse_ddg),
    )
    for name, base, parse in engines:
        try:
            page = fetch(base + urllib.parse.quote(query))
            out = parse(page, limit)
        except Exception as e:
            log(f"web search failed ({name}): {type(e).__name__}")
            continue
        log(f"web search ({name}): {len(out)} results")
        if out:
            return out
    return []


def _squash(s):
    import unicodedata
    s = unicodedata.normalize("NFKC", s or "")
    s = re.sub(r"\s+", "", s).lower()
    # Coleira v3 (2026-11-29): pontuacao nao e conteudo — a
    # pagina escreve 、e 。 onde o olho copia sem, ou com
    # virgula. Tirar a pontuacao dos DOIS lados recupera
    # citacoes verdadeiras sem afrouxar a prova: as palavras
    # continuam tendo de estar la, na ordem.
    return re.sub(r"[、。・,.:;!?:：；！？「」『』（）()【】\[\]\"'“”‘’]", "", s)


def _quote_ok(quote, squashed_text):
    """The leash, drift-tolerant (2026-11-28, round 12's lesson):
    the eye copies quotes the way a person copies by hand - a
    particle slips, a digit changes width. Exact containment
    called those true answers inventions and killed them. Now:
    exact match passes at once; otherwise a 12-char anchor of the
    quote must exist in the page and the page's own passage,
    aligned on that anchor, must be >=85% identical to the quote.
    An invented quote shares no long anchor with the page and
    still cannot pass. Short quotes stay strict (exact only)."""
    q = _squash(quote)
    if not q:
        return False
    if q in squashed_text:
        return True
    if len(q) < 16:
        return False
    import difflib
    for i in range(0, len(q) - 11, 4):
        j = squashed_text.find(q[i:i + 12])
        if j < 0:
            continue
        start = max(0, j - i)
        seg = squashed_text[start:start + len(q)]
        if len(seg) >= len(q) * 0.8 and \
                difflib.SequenceMatcher(None, q, seg).ratio() >= 0.85:
            return True
    return False


# Nivel 3 (2026-11-30): recorte por FRASES na primeira leitura.
# A janela de +-700 caracteres em volta de cada acerto carrega
# muito vizinho inutil (navegacao, rodape, listas de outras
# estacoes). A frase e a unidade natural da regra japonesa:
# quem mantem as frases com palavra do criterio ou preco
# mantem a evidencia e corta o resto. Teto ~3.500 caracteres.
# Rede de seguranca: rendeu menos de 600 caracteres, a leitura
# volta pras janelas de hoje — nenhuma pagina termina com
# menos evidencia do que tinha. A segunda leitura da duvida
# NAO usa frases (chama com sentences=False e o orcamento
# largo de sempre): so a primeira leitura fica mais barata.
_SENTENCE_WORDS = (
    # Lista fixa do Nivel 3 + as ancoras da varredura de preco
    # que o caminho das janelas ja usava (料金表・入浴料・
    # 入浴料金・利用料金) + o vocabulario de tatuagem dos
    # criterios de banho (タトゥー・刺青・入れ墨・カバーシール
    # ja sao keywords dos criterios; ficam aqui por garantia).
    "車中泊", "温泉", "入浴", "日帰り", "ドッグラン", "犬",
    "ペット", "RVパーク", "キャンプ", "円", "¥", "営業時間",
    "定休日", "休館", "閉鎖", "休業", "臨時", "再開", "料金",
    "無料", "大人", "小人", "料金表", "入浴料", "入浴料金",
    "利用料金", "タトゥー", "刺青", "入れ墨", "カバーシール",
    # Acrescimos medidos no harness de comparacao (2026-11-30):
    # リニューアル = vocabulario central do criterio de status
    # (irmao de 改装・改修, que os temas ja traziam); 開館時間・
    # 閉館時間 = a forma que os portais usam no lugar de 営業時間;
    # 設備・施設 = o titulo das listas de instalacoes, evidencia
    # primaria de banho/cachorro/estacionamento (施設 ja era
    # keyword do criterio de banho do plano-modelo michi).
    "リニューアル", "開館時間", "閉館時間", "設備", "施設",
)
_SENTENCE_PRICE = re.compile(
    r"[0-9０-９][0-9０-９,，]*\s*(?:円|¥|￥)")
# Faixa de horario (9：00～17：00): nas tabelas dos portais o
# horario vem sozinho, sem a palavra 営業時間 do lado — e e a
# evidencia padrao do criterio de status (lugar aberto).
_SENTENCE_TIME = re.compile(
    r"(?:[0-9０-９]{1,2}[:：][0-9０-９]{2}\s*[～~−\-]\s*"
    r"[0-9０-９]{1,2}[:：][0-9０-９]{2}"
    r"|(?:午前|午後)?[0-9０-９]{1,2}時(?:[0-9０-９]{1,2}分)?"
    r"\s*[～~−\-]\s*(?:午前|午後)?[0-9０-９]{1,2}時)")


def _sentence_excerpts(text, words, cap=3500):
    """Recorte por frases: divide o texto em frases
    (。！？ e quebras de linha), fica com as que tem palavra
    do criterio (a mesma lista `words` das janelas, temas
    incluidos) ou padrao de preco, sem repetir, na ordem
    original, ate o teto. Pedaco gigante sem pontuacao
    (tabela colada, lista corrida) entra como janela curta
    em volta do acerto, pra nao estourar o teto sozinho."""
    if not text:
        return ""
    keys = [w for w in dict.fromkeys(
        list(words) + list(_SENTENCE_WORDS)) if w]
    # Unidades: alem de 。！？ e quebras de linha, linha curta
    # (<15) sem pontuacao final gruda na seguinte — nas
    # tabelas dos portais rotulo e valor moram em linhas
    # separadas (開館時間 / 道の駅 / 9：00～17：00) e a
    # unidade util e a linha da tabela inteira.
    units, buf = [], ""
    for part in re.split(r"(?<=[。！？\n])", text):
        buf += part
        s = buf.strip()
        if len(s) < 15 and not s.endswith(("。", "！", "？")):
            continue
        units.append(buf)
        buf = ""
    if buf.strip():
        units.append(buf)
    # Fase 1: marca as unidades com evidencia (palavra do
    # criterio ou padrao de preco/horario).
    flags = []
    for part in units:
        s = part.strip()
        flags.append(len(s) >= 2 and (
            any(k in s for k in keys)
            or _SENTENCE_PRICE.search(s) is not None
            or _SENTENCE_TIME.search(s) is not None))
    # Fase 1b: o bloco de abertura do texto principal — a
    # primeira frase de verdade da pagina (40+ caracteres
    # terminada em 。) e as linhas curtas logo antes dela.
    # E onde a pagina diz o que o lugar E; veredito narrativo
    # (aberto, tem/não tem) costuma morar ai, sem nenhuma
    # palavra-chave. Medido no harness: sem isto, a frase de
    # abertura de paginas narrativas escapava do recorte.
    for i, part in enumerate(units):
        s = part.strip()
        if len(s) >= 40 and s.endswith("。"):
            flags[i] = True
            j = i - 1
            while j >= 0 and i - j <= 2 \
                    and len(units[j].strip()) < 60:
                flags[j] = True
                j -= 1
            break
    # Fase 2: completa a linha da tabela — unidade curta sem
    # pontuacao final colada numa unidade marcada entra junto
    # (o rotulo 休館日 mora numa linha, o valor 年末年始
    # noutra; o titulo da tabela mora na linha anterior aos
    # horarios). Fecha transitivamente, so atraves de
    # fragmentos curtos (<40): fragmento longo em cadeia
    # arrastava a tabela inteira e estourava o teto,
    # medido no harness.
    changed = True
    while changed:
        changed = False
        for i, f in enumerate(flags):
            if f:
                continue
            s = units[i].strip()
            if len(s) >= 40 or s.endswith(("。", "！", "？")):
                continue
            if (i > 0 and flags[i - 1]) or \
                    (i + 1 < len(flags) and flags[i + 1]):
                flags[i] = True
                changed = True
    # Fase 2b: a continuacao longa da linha — vizinho DIRETO
    # de unidade ja marcada entra mesmo com ate 200
    # caracteres, se for fragmento sem pontuacao final (a
    # linha da tabela que continua: …定休日 毎週日曜日 /
    # 年末年始… 住所…). Passo unico, sem cadeia — cadeia
    # longa saturou o teto, medido no harness.
    base_flags = list(flags)
    for i, f in enumerate(base_flags):
        if not f:
            continue
        for j in (i - 1, i + 1):
            if 0 <= j < len(flags) and not flags[j]:
                s = units[j].strip()
                if len(s) < 200 and not s.endswith(
                        ("。", "！", "？")):
                    flags[j] = True
    picked, seen, total = [], set(), 0
    for idx, part in enumerate(units):
        if not flags[idx]:
            continue
        s = part.strip()
        if len(s) < 2:
            continue
        hits = [k for k in keys if k in s]
        segs = [s]
        if len(s) > 600:
            spans = []
            for k in hits:
                start = 0
                for _ in range(3):
                    i = s.find(k, start)
                    if i < 0:
                        break
                    spans.append((max(0, i - 250),
                                  min(len(s), i + len(k) + 250)))
                    start = i + len(k)
            for pat in (_SENTENCE_PRICE, _SENTENCE_TIME):
                m = pat.search(s)
                if m:
                    spans.append((max(0, m.start() - 250),
                                  min(len(s), m.end() + 250)))
            if spans:
                spans.sort()
                merged = [list(spans[0])]
                for a, b in spans[1:]:
                    if a <= merged[-1][1]:
                        merged[-1][1] = max(merged[-1][1], b)
                    else:
                        merged.append([a, b])
                segs = [s[a:b].strip() for a, b in merged]
        for seg in segs:
            if len(seg) < 2:
                continue
            norm = _squash(seg)
            if norm in seen:
                continue
            seen.add(norm)
            if total + len(seg) + 1 > cap:
                continue
            picked.append(seg)
            total += len(seg) + 1
            if total >= cap:
                break
        if total >= cap:
            break
    return "\n".join(picked)


def _excerpts(text, criteria, budget=11000, sentences=True):
    """Ctrl+F reading: instead of the page's first N chars, cut
    windows around the criteria's keywords — the rules live deep
    in long pages (Tonbo no Yu's tattoo rule sits at char 29,690
    of 39,785; a head-only read never reaches it)."""
    words = []
    for c in criteria:
        for k in c.get("keywords") or []:
            if k and k not in words:
                words.append(k)
    # Expansao por tema (2026-11-29): o plano da 2-4 palavras
    # por criterio, mas a pagina usa o vocabulario DELA —
    # sinonimos fixos por tema dao mais ganchos pro Ctrl+F,
    # sem gastar nenhuma chamada do olho. Vale tambem pros
    # planos ja em cache (a expansao e do lado da leitura).
    THEMES = (
        (("温泉", "入浴", "風呂", "banho", "onsen", "bath"),
         ("料金表", "入浴料", "営業時間", "定休日", "浴場")),
        (("車中泊", "宿泊", "pernoit", "dormir", "shachuhaku"),
         ("RVパーク", "駐車場", "仮眠", "キャンプ場", "駐車")),
        (("ペット", "犬", "cachorro", "dog", "pet"),
         ("ドッグラン", "同伴", "リード", "ペット可", "愛犬")),
        (("休館", "閉館", "fechad", "reforma", "工事"),
         ("全館休業", "臨時休業", "改修", "部分工事", "休業")),
    )
    for c in criteria:
        hay = " ".join([c.get("id") or "", c.get("label") or "",
                        c.get("ask_jp") or ""]
                       + list(c.get("keywords") or [])).lower()
        for marks, extras in THEMES:
            if any(m in hay for m in marks):
                for w in extras:
                    if w not in words:
                        words.append(w)
    if not words or not text:
        return text[:6000]
    # Nivel 3: primeira leitura por frases (ver _sentence_
    # excerpts). Rendeu pouco (<600), cai pras janelas abaixo.
    if sentences:
        sent = _sentence_excerpts(text, words,
                                  cap=min(3500, budget))
        if len(sent) >= 600:
            return sent
    spans = []
    for w in words:
        start = 0
        for _ in range(3):
            i = text.find(w, start)
            if i < 0:
                break
            spans.append((max(0, i - 700),
                          min(len(text), i + len(w) + 700)))
            start = i + len(w)
    # Varredura de preco (QA Gunma 2026-11-29): quando um
    # criterio pede preco, a tabela escapa da janela comum —
    # ancoras proprias nas palavras de tabela, com janela
    # larga PRA FRENTE (a tabela vem depois do titulo dela).
    if any(w in ("料金", "価格", "値段") for w in words) or any(
            "preç" in (c.get("label") or "").lower()
            or "custa" in (c.get("label") or "").lower()
            for c in criteria):
        for w in ("料金表", "入浴料", "入浴料金", "利用料金", "料金"):
            start = 0
            for _ in range(4):
                i = text.find(w, start)
                if i < 0:
                    break
                spans.append((max(0, i - 200),
                              min(len(text), i + len(w) + 1500)))
                start = i + len(w)
    if not spans:
        return text[:6000]
    spans.sort()
    merged = [list(spans[0])]
    for a, b in spans[1:]:
        if a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    out, total = [], 0
    for a, b in merged:
        seg = text[a:b]
        if total + len(seg) > budget:
            seg = seg[:budget - total]
        if seg:
            out.append(seg)
            total += len(seg)
        if total >= budget:
            break
    return "\n…\n".join(out)


def _licoes_ativas_text():
    """Licoes de metodo do laco de licoes (2026-12-01): as
    promovidas moram em licoes/ativas.md (linhas "- ") e sao
    injetadas no prompt do olho como METODO de leitura — nunca
    como veredito sobre o lugar da vez. LICOES_EXTRAS (env) e o
    canal do portao: a candidata provisoria entra por ai pra
    rodar o gabarito em teste, sem tocar no arquivo. Arquivo
    ausente/erro = sem licoes, leitura como sempre."""
    partes = []
    try:
        f = BASE / "licoes" / "ativas.md"
        if f.exists():
            linhas = [l.rstrip() for l in
                      f.read_text(encoding="utf-8").splitlines()
                      if l.strip().startswith("- ")]
            if linhas:
                partes.append("\n".join(linhas))
    except Exception:
        pass
    extra = os.environ.get("LICOES_EXTRAS", "").strip()
    if extra:
        partes.append(extra)
    return "\n".join(partes)


def eye_read_page(url, page_text, criteria):
    qs = "\n".join(f"- id \"{c['id']}\": {c['ask_jp']}" for c in criteria)
    prompt = (
        "Você é o OLHO do Karutaro. Leia o texto da página abaixo e "
        "responda às perguntas SOMENTE com o que a página diz. Nunca "
        "invente: se a página não disser, verdict = \"nao_diz\" e "
        "quote = \"\".\n"
        "REGRAS DE ESCOPO: (1) fechamento/reforma \"sim\" SOMENTE "
        "se o lugar INTEIRO estiver fechado (全館休業・休館・"
        "閉館・リニューアル休業). Obra parcial numa instalação "
        "só (一部工事・部分工事・改修中 de um mirante, um bloco, "
        "um banho) NÃO é fechamento: verdict \"nao\" e quote "
        "com o trecho da obra. Horário de funcionamento (営業"
        "時間), dias de folga (定休日) e 'aberto o ano todo' "
        "(年中無休) provam que o lugar está ABERTO: num "
        "critério de fechamento, a resposta é \"nao\" com essa "
        "quote — NUNCA \"sim\". (2) Havendo tabela de preços, a "
        "quote do critério de preço leva o valor principal "
        "(ex.: 一般 500円); se o preço for faixa ou 'a partir "
        "de' (〜・時期によって異なる), a quote leva a faixa "
        "inteira. (3) LUGAR CERTO: responda SOMENTE sobre o "
        "lugar perguntado; se a página for de OUTRO lugar ou "
        "loja (mesmo da mesma marca/rede), TODOS os verdicts "
        "= \"nao_diz\". (4) LEGENDA não prova nada: listas que "
        "explicam ícones/símbolos do site (ピクトグラムの説明 "
        "etc.) só dizem o que o símbolo significa — facilidade "
        "só conta se atribuída a ESTE lugar.\n"
        f"Perguntas:\n{qs}\n"
        "Responda SOMENTE um JSON: {\"place_name\": \"nome do lugar "
        "dono desta página\", \"answers\": [{\"id\": \"...\", "
        "\"verdict\": \"sim|nao|nao_diz\", \"quote\": \"trecho EXATO "
        "copiado da página que justifica a resposta (vazio se nao_diz)\"}]}\n"
        f"TEXTO DA PÁGINA:\n{page_text[:12000]}"
    )
    _lic = _licoes_ativas_text()
    if _lic:
        prompt += ("\nLIÇÕES DE MÉTODO (aprendidas de erros "
                   "passados; valem como MÉTODO de leitura, nunca "
                   "como veredito sobre este lugar):\n"
                   + _lic + "\n")
    got = eye_json(prompt)
    answers = {}
    for a in got.get("answers", []):
        v = a.get("verdict")
        if v not in ("sim", "nao", "nao_diz"):
            v = "nao_diz"
        answers[a.get("id")] = {"verdict": v, "quote": (a.get("quote") or "").strip()}
    # THE LEASH: no verbatim quote in the page, no verdict.
    squashed = _squash(page_text)
    out = []
    for c in criteria:
        a = answers.get(c["id"], {"verdict": "nao_diz", "quote": ""})
        if a["verdict"] != "nao_diz":
            if not _quote_ok(a["quote"], squashed):
                log(f"eye leash: criterion {c['id']} downgraded to "
                    "nao_diz - quote not found in the page: "
                    f"{(a['quote'] or '')[:120]}")
                a = {"verdict": "nao_diz", "quote": ""}
        a = _fechamento_guard(c, a, (got.get("place_name") or ""))
        out.append({"criterion": c["id"], "label": c["label"],
                    "verdict": a["verdict"], "quote": a["quote"]})
    return (got.get("place_name") or "").strip(), out


# --- Regua de fechamento deterministica (QA 2026-11-29/30) -----------
# O olho (lente fraca da rotacao) respondeu "sim" pra "esta fechada?"
# citando o HORARIO DE FUNCIONAMENTO em 3 das 4 releituras de Gunma —
# estacao aberta marcada como fechada, o pior erro da casa. Regra de
# prompt nao segurou; esta guarda e codigo: "sim" em criterio de
# fechamento so sobrevive com a frase do fechamento TOTAL na citacao.
FECHAMENTO_TOTAL = ("全館休業", "全館休館", "休館", "閉館", "閉店",
                    "営業終了", "廃業", "臨時休業", "長期休業",
                    "リニューアル休業", "休業のお知らせ", "休業します",
                    "休業中", "閉鎖")
FECHAMENTO_PARCIAL = ("一部", "部分")
ABERTO_MARCAS = ("営業時間", "営業中", "営業日", "営業情報", "定休日",
                 "年中無休", "無休", "オープン", "OPEN", "通常営業")

# --- Escopo de instalacao na regua de fechamento (QA 2026-11-30) -----
# Caso 129 (ほろかない): a camada oficial respondeu "sim" pra
# fechamento citando "せいわ温泉ルオント　全館臨時休業のお知らせ" —
# o 全館臨時休業 e do ONSEN ANEXO, nao da estacao (tres outras
# camadas confirmavam a estacao aberta). A guarda antiga nao
# distinguia "o predio todo DO ONSEN" de "a estacao toda": 全館 e
# marcador de total e nao havia marcador parcial no trecho. Regra
# nova: "sim" so se sustenta se o SUJEITO do fechamento for a
# propria estacao (ou o texto nao nomear outra instalacao). Nome
# proprio de instalacao como sujeito do fechamento que nao bate
# com o nome do lugar = fechamento de ANEXO: segue a conduta do
# parcial (rebaixa; a citacao fica como contexto — o fato "o anexo
# esta fechado" se registra, nunca como "estacao fechada").
FECHAMENTO_INSTALACAO = ("温泉", "レストラン", "食堂", "売店",
                         "ホテル", "旅館", "センター", "パーク",
                         "プラザ", "ターミナル", "ドッグラン",
                         "キャンプ場")
# "館" sozinho fica fora da lista forte: nome de estacao tambem
# termina em 館 (水紀行館・情報館). Com o nome do lugar pra
# comparar, ele entra como sufixo fraco; sem nome, e indecidivel.
FECHAMENTO_INSTALACAO_FRACA = ("館",)
_FECHAMENTO_CORTE = ("全館", "臨時", "休業", "休館", "閉館", "閉店",
                     "お知らせ", "のため", "します", "です", "ます")
_FECHAMENTO_SEP = "　 ・「」【】（）()｜|/／：:、。"
_FECHAMENTO_PART = "はがをにのへとやも"


def _candidato_fechamento(seg, sufixos):
    """Extrai o nome da instalacao em volta do sufixo mais perto do
    fim do segmento (o sujeito gramatical do fechamento). Devolve
    None se for so a palavra generica, sem nome proprio junto."""
    achou = None
    for s in sufixos:
        i = seg.rfind(s)
        if i >= 0 and (achou is None or i > achou[0]):
            achou = (i, i + len(s), s)
    if not achou:
        return None
    ini, fim, suf = achou
    i = ini
    while (i > 0 and seg[i - 1] not in _FECHAMENTO_SEP
           and seg[i - 1] not in _FECHAMENTO_PART
           and not seg[i - 1].isspace() and ini - i < 24):
        i -= 1
    j = fim
    if j < len(seg) and seg[j] in "「【『":
        j += 1
    while (j < len(seg) and seg[j] not in _FECHAMENTO_SEP
           and seg[j] not in _FECHAMENTO_PART
           and not seg[j].isspace() and j - fim < 14):
        if any(seg.startswith(s, j) for s in _FECHAMENTO_CORTE):
            break
        j += 1
    cand = seg[i:j].strip(" 　")
    for corte in ("隣接", "併設"):
        if corte in cand:
            cand = cand.split(corte)[-1].lstrip("する")
    # nome de verdade = sobra algo alem do sufixo generico; e o
    # pedaco da propria frase de fechamento ("全館") nao e nome
    resto = _norm_nome(cand).replace(_norm_nome(suf), "", 1)
    if not cand or not resto or _norm_nome(cand) == "全館":
        return None
    return cand


def _fechamento_sujeito(q, nome=None):
    """O nome da instalacao que a citacao poe como sujeito do
    fechamento total, ou None (ninguem nomeado = a propria
    estacao, que e o lugar da pagina sendo lida)."""
    idxs = [q.find(m) for m in FECHAMENTO_TOTAL if q.find(m) >= 0]
    if not idxs:
        return None
    idx = min(idxs)
    # a frase do fechamento pode comecar antes do marcador achado
    # ("全館" + 臨時休業/休館/休業): o sujeito e o que vem antes DELA
    while idx >= 2 and q[idx - 2:idx] == "全館":
        idx -= 2
    sufixos = FECHAMENTO_INSTALACAO + (
        FECHAMENTO_INSTALACAO_FRACA if nome else ())
    # 1) sujeito ANTES do marcador, no mesmo segmento da frase
    seg = re.split(r"[。\n！!？?]", q[:idx])[-1]
    cand = _candidato_fechamento(seg, sufixos)
    if cand:
        return cand
    # 2) formato "...のお知らせ（対象：NOME）": o nome vem depois,
    #    entre parenteses, no mesmo segmento
    tail = re.split(r"[。\n]", q[idx:])[0]
    m = re.search(r"[（(]([^（）()]{2,40})[）)]", tail)
    if m:
        return _candidato_fechamento(m.group(1), sufixos)
    return None


def _sujeito_e_estacao(cand, nome):
    """O sujeito nomeado e a propria estacao? Compara normalizado
    (NFKC, sem 道の駅/espacos) com o nome do lugar — cortando os
    anexos entre colchetes do nome (ex.: "道の駅ほろかない
    【せいわ温泉ルオント・…】" nao faz o onsen virar "a estacao").
    Autorreferencia (当館・当施設) e a propria casa: conta como
    estacao."""
    if cand.startswith("当"):
        return True
    c = _norm_nome(cand)
    if not c:
        return True
    if not nome:
        # sem nome pra comparar: nome de estacao carrega 道の駅;
        # nome de instalacao, nao
        return "道の駅" in cand
    base = re.split(r"[【（(]", nome)[0]
    n = _norm_nome(base)
    if not n:
        return False
    return c in n or n in c


def _criterio_fechamento(c):
    alvo = (str(c.get("id", "")) + " " + str(c.get("label", "")) + " " +
            str(c.get("ask_jp", "")) + " " +
            str(c.get("criterion", ""))).lower()
    return any(k in alvo for k in ("fechad", "closed", "status",
                                   "休業", "閉館", "休館", "encerr"))


def _fechamento_guard(c, a, nome=None):
    if a.get("verdict") != "sim" or not _criterio_fechamento(c):
        return a
    q = a.get("quote") or ""
    total = any(m in q for m in FECHAMENTO_TOTAL)
    parcial = any(m in q for m in FECHAMENTO_PARCIAL)
    escopo = False
    if total and not parcial:
        # Fechamento total sustenta o "sim" — mas so se o sujeito
        # for a ESTACAO. Sujeito nomeado que e outra instalacao
        # (caso 129: o onsen anexo) = parcial de anexo, nao
        # fechamento da estacao.
        cand = _fechamento_sujeito(q, nome)
        if not cand or _sujeito_e_estacao(cand, nome):
            return a
        escopo = True
        log(f"regua de fechamento (escopo): o fechamento citado e "
            f"da instalacao '{cand}', nao da estacao — trata como "
            f"parcial: {q[:100]}")
    aberto = any(m in q for m in ABERTO_MARCAS)
    novo = "nao" if (parcial or escopo or aberto) else "nao_diz"
    log(f"regua de fechamento: 'sim' corrigido para '{novo}' — "
        f"citacao sem fechamento total: {q[:100]}")
    return {"verdict": novo, "quote": q if novo == "nao" else ""}


# --- Armadilha da contradicao (QA 2026-11-30, aprovada pelo Fabricio) --
# O QA a mao achou o pior padrao de erro da casa: a citacao certa ja
# estava no arquivo e o veredito dizia o CONTRARIO dela (107: banho
# "sim" citando "足湯 11月29日 クローズ"; 125: pernoite "sim" citando
# "ご遠慮いただいております" e banho "nao" citando o anexo com onsen).
# Esta passada roda no fim de TODA entrega de fato, so na camada
# oficial (artigo e contexto, sem selo): procura briga entre o
# veredito e a PROPRIA citacao. Suspeito ganha UM segundo olhar
# barato (so o par pergunta+citacao, nada de reler a web); quem
# discorda e corrigido, ambiguo rebaixa pra nao_diz, e olho fora do
# ar NUNCA deixa o veredito contraditorio passar. Cada caso fica
# registrado em base["armadilha"] — e a lista que o Jarbas amostra.
NEGACAO_FORTE = ("クローズ", "閉鎖", "休業", "冬季休業", "ご遠慮",
                 "禁止", "できません", "入れません", "不可",
                 "休止中", "提供終了")
AFIRMACAO_ANEXO = ("温泉に入ることができます", "入浴することができます",
                   "温泉に入れます", "入浴できます",
                   "温泉をご利用いただけます", "入浴いただけます")
ARMADILHA_TETO = 12  # segundos olhares por entrega, no maximo


def _suspeita_contradicao(a):
    """Regras baratas: o veredito briga com a propria citacao?
    'negacao' = sim x frase de negacao forte; 'afirmacao' = nao x
    frase afirmando a coisa no local ou em predio anexo. Senao, None."""
    v = a.get("verdict")
    q = a.get("quote") or ""
    if not q or v not in ("sim", "nao"):
        return None
    if v == "sim":
        return "negacao" if any(m in q for m in NEGACAO_FORTE) else None
    if (("隣接" in q or "併設" in q) and ("温泉" in q or "入浴" in q)):
        return "afirmacao"
    if any(m in q for m in AFIRMACAO_ANEXO):
        return "afirmacao"
    return None


def _segundo_olhar(pergunta, quote, veredito):
    """Um chamado ao olho, SO com o par (pergunta, citacao): qual
    veredito o trecho sustenta? Devolve sim|nao|nao_diz, ou None
    se o olho falhar/responder fora do formato."""
    prompt = (
        "Você é o CONFERENTE do Karutaro. Abaixo há UMA pergunta, "
        "o veredito que foi dado e o trecho EXATO da página oficial "
        "usado como prova. Sua única tarefa: dizer qual veredito o "
        "TRECHO sustenta — julgue SÓ pelo trecho, sem conhecimento "
        "de fora.\n"
        f"Pergunta: {pergunta}\n"
        f"Veredito dado: {veredito}\n"
        f"Trecho da página: 「{quote}」\n"
        "Regras: \"sim\" = o trecho AFIRMA que a coisa existe ou é "
        "permitida neste lugar (vale prédio anexo do mesmo lugar: "
        "隣接・併設). \"nao\" = o trecho NEGA (fechado, encerrado, "
        "proibido, pede pra não fazer, não aceita). \"nao_diz\" = o "
        "trecho não decide a pergunta: fala de outra instalação, de "
        "outro assunto, ou é ambíguo.\n"
        "Responda SOMENTE um JSON: "
        "{\"veredito_correto\": \"sim|nao|nao_diz\"}"
    )
    try:
        got = eye_json(prompt)
    except Exception as e:
        log(f"armadilha: segundo olhar falhou ({type(e).__name__})")
        return None
    v = (got or {}).get("veredito_correto")
    return v if v in ("sim", "nao", "nao_diz") else None


def _armadilha_contradicao(want, places, criteria, base):
    """A passada da armadilha sobre as respostas da camada oficial.
    Corrige/rebaixa no lugar (places e alterado) e registra os
    casos em base['armadilha']. Criterio de fechamento fica fora:
    ele ja tem a guarda propria (_fechamento_guard)."""
    crit = {c["id"]: c for c in criteria}
    casos = []
    olhares = 0
    for p in places:
        if p.get("layer") != "oficial":
            continue
        for a in p["answers"]:
            c = crit.get(a.get("criterion"), {})
            if _criterio_fechamento(c):
                continue
            tipo = _suspeita_contradicao(a)
            if not tipo:
                continue
            antigo = a["verdict"]
            citacao = a.get("quote") or ""
            caso = {"lugar": p.get("name"),
                    "criterio": a.get("criterion"),
                    "pergunta": c.get("ask_jp") or a.get("label") or "",
                    "veredito_antigo": antigo,
                    "veredito_novo": antigo,
                    "citacao": citacao,
                    "tipo": tipo,
                    "acao": "confirmado"}
            if olhares >= ARMADILHA_TETO:
                a["verdict"] = "nao_diz"
                a["quote"] = ""
                a["armadilha"] = "rebaixado_sem_olho"
                caso.update(veredito_novo="nao_diz",
                            acao="rebaixado_sem_olho",
                            motivo="teto de segundos olhares")
                casos.append(caso)
                log(f"armadilha: '{p.get('name')}' "
                    f"{a.get('criterion')}: {antigo} -> nao_diz "
                    "(teto de olhares)")
                continue
            olhares += 1
            novo = _segundo_olhar(caso["pergunta"], citacao, antigo)
            if olhares > 1:
                eye_pace()
            if novo is None:
                a["verdict"] = "nao_diz"
                a["quote"] = ""
                a["armadilha"] = "rebaixado_sem_olho"
                caso.update(veredito_novo="nao_diz",
                            acao="rebaixado_sem_olho",
                            motivo="olho indisponivel")
            elif novo == antigo:
                caso["acao"] = "confirmado"
            elif novo == "nao_diz":
                a["verdict"] = "nao_diz"
                a["quote"] = ""
                a["armadilha"] = "rebaixado"
                caso.update(veredito_novo="nao_diz", acao="rebaixado")
            else:
                a["verdict"] = novo
                a["armadilha"] = "corrigido"
                caso.update(veredito_novo=novo, acao="corrigido")
            casos.append(caso)
            log(f"armadilha: '{p.get('name')}' "
                f"{a.get('criterion')}: {antigo} -> "
                f"{caso['veredito_novo']} ({caso['acao']}, "
                f"suspeita de {tipo})")
    if casos:
        base["armadilha"] = casos
        mexidos = [c for c in casos if c["acao"] != "confirmado"]
        if mexidos:
            base["notes"].append(
                f"Armadilha da contradição: {len(mexidos)} "
                "veredito(s) não combinavam com a própria citação "
                "e foram corrigidos/rebaixados antes da entrega "
                "(casos no campo 'armadilha').")
    return casos


# --- Filtro de assunto (QA 2026-11-29/30) ------------------------------
# Paginas de OUTRO lugar (a vizinha Yoshioka nas 4 entregas; ate a
# Dogo Onsen, de Ehime, na 109) responderam na camada oficial como
# se fossem o alvo. Na montagem: pagina oficial cujo nome nao bate
# com o alvo sai da camada oficial (vira registro, sem veredito).
def _norm_nome(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    for lixo in ("道の駅", " ", "　", "・", "「", "」", "（", "）",
                 "(", ")", "【", "】"):
        s = s.replace(lixo, "")
    return s


def _alvo_core(want):
    """Nome-nucleo do alvo quando o QUERO e uma estacao (道の駅 …);
    None pros outros fatos (Harry Potter, onsen) — sem filtro."""
    m = re.search(r"道の駅\s*([^（(]+)", want.get("what") or "")
    if not m:
        return None
    return _norm_nome(m.group(1)) or None


def _bate_assunto(nome_lugar, core):
    n = _norm_nome(nome_lugar)
    if not n or not core:
        return True
    if n in core or core in n:
        return True
    return any(core[i:i + 2] in n for i in range(len(core) - 1))


# --- Pacote preventivo de armadilhas (2026-11-30) ---------------------
# Pedido do Fabricio: "preveja as coisas que ele pode errar e crie
# armadilhas e solucoes ANTES de acontecer". Cada armadilha abaixo
# nasceu de um erro REAL ja visto (ou do buraco exato por onde ele
# passaria) e roda sozinha, sem olho quando da — determinismo
# primeiro. O mapa completo esta em ARMADILHAS.md.
#
# (1) entrega vazia nunca se grava + gravacao incremental: em
#     hunt_fact (_grava_parcial) e em _grava_entrega (main/corrida).
# (2) numero do veredito tem que estar na citacao — _violacao_numero.
# (3) selo oficial so com endereco certo — _selo_endereco_ok (no ato
#     da leitura) e _site_oficial_caido (trava a entrega inteira).
# (4) bandeira de sazonalidade — _sazonal_trecho.
# (5) citacao-fragmento vai pro segundo olhar — _eh_fragmento.
# (6) fila de releitura por idade (90 dias) — _releitura_idade.
# (7) dedupe canonico da biblioteca — _fatos_mesclar.
# (8) espelho no povo — _espelho_de (dentro de _rodada_povo).
# (9) alarme de doenca — _turno_falhou/_turno_ok (estado no
#     heartbeat.json, que o workflow ja grava).

# (2) Numero fora da citacao ------------------------------------------
# O preco/horario E a entrega: um "sim" de preco cuja citacao nao
# carrega numero nenhum e chute com selo — a ficha mostraria um
# valor que a prova nao mostra. E se a resposta um dia ganhar campo
# de valor (valor/value/price), cada numero dele tem que estar
# LITERAL na citacao. Deterministico, sem olho.
VALOR_PRECO_MARCAS = ("料金", "価格", "いくら", "円", "quanto custa",
                      "preço", "preco")
VALOR_HORA_MARCAS = ("何時", "営業時間", "horário", "horario")
VALOR_CAMPOS = ("valor", "value", "price", "preco")
_NUM_RE = re.compile(r"\d+(?:\.\d+)?")


def _nums(s):
    """Numeros de um texto, canonizados: full-width vira half-width
    (７００ -> 700), milhar perde a virgula (1,000 -> 1000), zero a
    esquerda cai (007 -> 7), decimal perde o rabo (9.50 -> 9.5)."""
    s = unicodedata.normalize("NFKC", str(s or "")).replace(",", "")
    out = []
    for m in _NUM_RE.findall(s):
        if "." in m:
            m = m.rstrip("0").rstrip(".")
        else:
            m = m.lstrip("0") or "0"
        out.append(m)
    return out


def _criterio_valor(c):
    alvo = (str(c.get("id", "")) + " " + str(c.get("label", "")) + " " +
            str(c.get("ask_jp", ""))).lower()
    if any(k in alvo for k in VALOR_PRECO_MARCAS):
        return "preco"
    if any(k in alvo for k in VALOR_HORA_MARCAS):
        return "hora"
    return None


def _violacao_numero(a, c):
    """True = o veredito carrega numero que a citacao nao tem (ou
    devia ter numero e nao tem nenhum)."""
    if a.get("verdict") != "sim":
        # Campo de valor mentindo vale pra qualquer veredito com ele.
        qnums = set(_nums(a.get("quote")))
        for campo in VALOR_CAMPOS:
            if a.get(campo) not in (None, ""):
                if any(n not in qnums for n in _nums(a.get(campo))):
                    return True
        return False
    q = a.get("quote") or ""
    qnums = set(_nums(q))
    for campo in VALOR_CAMPOS:
        if a.get(campo) not in (None, ""):
            if any(n not in qnums for n in _nums(a.get(campo))):
                return True
    tipo = _criterio_valor(c)
    if tipo and not qnums:
        if "無料" in q:  # gratis e preco (zero) dito por extenso
            return False
        if tipo == "hora" and "年中無休" in q:
            return False
        return True
    return False


# (4) Sazonalidade ------------------------------------------------------
# A estacao existe, mas nao o ano todo: o veredito continua "sim" e
# ganha a etiqueta — a ficha precisa mostrar a estacao do ano junto.
SAZONAL_MARCAS = ("冬季のみ", "夏季のみ", "期間限定", "シーズン中のみ",
                  "シーズンのみ", "冬季限定", "夏季限定", "冬季営業",
                  "夏季営業", "冬季期間", "夏季期間")
_SAZONAL_RE = re.compile(r"\d{1,2}月(?:のみ|限定)")
_SAZONAL_FAIXA_RE = re.compile(r"\d{1,2}(?:月)?\s*[〜～~]\s*\d{1,2}月")


def _sazonal_trecho(q):
    """Trecho curto em volta do marcador de sazonalidade, ou None."""
    q = q or ""
    qn = unicodedata.normalize("NFKC", q)
    for m in SAZONAL_MARCAS:
        i = qn.find(m)
        if i >= 0:
            return qn[max(0, i - 10):i + len(m) + 10].strip()
    m = _SAZONAL_RE.search(qn) or _SAZONAL_FAIXA_RE.search(qn)
    if m:
        return qn[max(0, m.start() - 10):m.end() + 10].strip()
    return None


# (5) Citacao-fragmento ---------------------------------------------------
# Citacao curta demais, sem fim de frase e sem cara de celula de
# tabela e LEGENDA em potencial (o "温泉施設" solto da 123): sozinha
# ela nao afirma nada sobre ESTE lugar. Vai pro segundo olhar da
# armadilha da contradicao, com a mesma conduta de la.
FIM_FRASE = ("。", "．", ".", "！", "？", "!", "?", "」", ")", "）", "…")
FRAGMENTO_TETO = 8  # segundos olhares de fragmento por entrega


def _eh_celula(q):
    """Celula completa de tabela/lista: 'rotulo: valor', preco em
    yen ou faixa de horario — curta, mas completa no seu formato."""
    qn = unicodedata.normalize("NFKC", q or "")
    if "：" in qn or ":" in qn:
        return True
    if re.search(r"\d\s*円", qn):
        return True
    if re.search(r"\d{1,2}:\d{2}\s*[〜～~\-]\s*\d{1,2}:\d{2}", qn):
        return True
    return False


def _eh_fragmento(q):
    q = (q or "").strip()
    if not q or len(q) >= 40:
        return False
    if q.endswith(FIM_FRASE):
        return False
    if _eh_celula(q):
        return False
    return True


# (3) Selo oficial so com endereco certo --------------------------------
def _local_do_want(want):
    """(provincia, municipio) do parenteses final do QUERO —
    '(北海道有珠郡壮瞥町)' -> ('北海道', '有珠郡壮瞥町').
    Sem parenteses de lugar, ('', ''): a armadilha dorme."""
    m = re.search(r"[（(]([^（）()]+)[）)]\s*$",
                  (want.get("what") or "").strip())
    if not m:
        return "", ""
    loc = m.group(1).strip()
    pm = re.match(r"(北海道|東京都|京都府|大阪府|.+?県)", loc)
    if pm:
        return pm.group(1), loc[len(pm.group(1)):].strip()
    return "", loc


# A captura para no proximo marcador de endereco: portal
# regional lista enderecos um atras do outro, e a janela cega
# de 50 chars engolia o marcador seguinte (o endereco do lugar
# sumia dentro da captura do vizinho).
_END_RE = (r"(?:住所|所在地)\s*[:：]?\s*"
           r"((?:(?!(?:住所|所在地)\s*[:：])[^\n]){4,50})")


def _endereco_de(texto):
    m = re.search(_END_RE, texto or "")
    return m.group(1).strip() if m else ""


def _enderecos_de(texto):
    """TODOS os enderecos (住所/所在地) do texto, na ordem — o
    primeiro continua sendo o que _endereco_de devolve pro
    registro; a lista inteira e pro selo (abaixo)."""
    return [m.group(1).strip() for m in re.finditer(
        _END_RE, texto or "")][:12]


def _muni_do_endereco(end, pref):
    """O municipio de um endereco japones: 北海道有珠郡壮瞥町字…
    -> 有珠郡壮瞥町; 新潟県長岡市… -> 長岡市."""
    e = end or ""
    if pref and e.startswith(pref):
        e = e[len(pref):]
    m = re.match(r"(.+?(?:市|区|町|村))", e)
    return m.group(1) if m else ""


def _selo_endereco_ok(want, texto):
    """A camada oficial exige o lugar CERTO tambem no endereco:
    havendo 住所/所在地 no texto lido, o endereco DO LUGAR tem
    que estar entre eles (outro municipio — mesmo na mesma
    provincia — nao veste o selo); sem endereco extraido, o
    municipio ou a provincia tem que aparecer no texto lido.
    False = pagina de outro municipio vestindo o selo.

    Correcao da auditoria de velocidade (2026-11-30): o texto
    lido e pagina + links seguidos (operadoras, vizinhas), e os
    portais regionais citam VARIOS enderecos — o da estacao e o
    das vizinhas/operadoras. Julgar so pelo PRIMEIRO endereco
    rebaixava a camada do portal em 10/10 entregas da onda 3
    (medido): o primeiro endereco era o de OUTRA estacao, vindo
    de um link seguido, e os vereditos do portal se perdiam.
    Agora cada endereco encontrado e julgado com a MESMA regua
    de antes; basta UM ser o do lugar. Pagina de outro lugar
    continua rebaixada: os enderecos dela sao todos de la, e o
    filtro de assunto (nome do lugar) segue de retaguarda."""
    pref, muni = _local_do_want(want)
    if not muni and not pref:
        return True
    # O nucleo do municipio (sem o 郡: 有珠郡壮瞥町 -> 壮瞥町)
    # tambem identifica — pagina costuma escrever so a cidade.
    nucleo = re.sub(r"^.+郡", "", muni) if "郡" in muni else muni
    nomes = [n for n in (muni, nucleo) if n]
    ends = _enderecos_de(texto)
    if ends:
        for end in ends:
            am = _muni_do_endereco(end, pref)
            if am and muni:
                if am == muni or muni.endswith(am) \
                        or am.endswith(muni):
                    return True
                continue  # endereco de outro municipio; o
                # proximo pode ser o do lugar (portal/links)
            if any(n in end for n in nomes) \
                    or (pref and pref in end):
                return True
        return False
    texto = texto or ""
    return bool(any(n in texto for n in nomes)
                or (pref and pref in texto))


def _url_cadastro(want):
    """A URL oficial do cadastro (a 'pagina oficial' de onde a onda
    comeca). So vale com a etiqueta no details, ou em QUERO de onda
    — link solto de visitante nao trava entrega de ninguem."""
    det = want.get("details") or ""
    m = re.search(r"página oficial[^:]*:\s*(https?://[^\s\"'）)]+)",
                  det)
    if m:
        return m.group(1)
    if "onda" in (want.get("note") or ""):
        m = re.search(r"https?://[^\s\"'）)]+", det)
        if m:
            return m.group(0)
    # Conserto 2026-12-25 (15 falhas seguidas): wants reconstruidos
    # na opcao A vieram sem a URL no details (244 de 339 da fila
    # leve) e o mapa-sites.json ficou no cofre — a passada leve
    # tinha 0 candidatos por construcao e o turno inteiro morria
    # vazio. O cadastro-michi.json mora no repo (1.234 estacoes
    # com URL do portal): casamento nome+municipio, mesma regra
    # do montador, sem olho e sem rede.
    return _url_cadastro_arquivo(want)


_CADASTRO_CACHE = [None]


def _url_cadastro_arquivo(want):
    """URL do portal no cadastro-michi.json pelo nome+municipio
    do QUERO de estacao. Ambiguo ou ausente = "" (NAO DIZ)."""
    m = re.match(r"道の駅\s*(.+?)\s*\((.+)\)\s*$",
                 want.get("what") or "")
    if not m:
        return ""
    if _CADASTRO_CACHE[0] is None:
        try:
            _CADASTRO_CACHE[0] = json.loads(
                (BASE / "cadastro-michi.json").read_text(
                    encoding="utf-8"))
        except Exception:
            _CADASTRO_CACHE[0] = []
    nome, muni = m.group(1), m.group(2)
    if mapa_sites is not None:
        norm, bate = mapa_sites.norm_nome, mapa_sites.muni_bate
    else:
        norm = lambda t: re.sub(r"[\s　・･\-]", "",
                                unicodedata.normalize(
                                    "NFKC", t or "")).lower()
        bate = lambda a, b: (norm(a) in norm(b)
                             or norm(b) in norm(a)) or None
    hits = [c for c in _CADASTRO_CACHE[0]
            if norm(c.get("name")) == norm(nome) and c.get("url")]
    if len(hits) > 1:
        hits = [c for c in hits
                if bate(c.get("loc"), muni) is True]
    return hits[0]["url"] if len(hits) == 1 else ""


def _reg_domain(host):
    host = (host or "").lower().split(":")[0]
    parts = [p for p in host.split(".") if p]
    if len(parts) >= 3 and ".".join(parts[-2:]) in (
            "co.jp", "or.jp", "ne.jp", "ac.jp", "go.jp", "lg.jp",
            "gr.jp", "ed.jp"):
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def _site_oficial_caido(url):
    """True = a pagina oficial do cadastro morreu de verdade:
    404/410, ou redirect pra dominio ESTRANHO (dominio de registro
    diferente — site tomado/vendido). 403/5xx/rede = inconclusivo,
    nao pune: devolve False."""
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": UA,
                          "Accept-Language": "ja,en;q=0.8"})
        with urllib.request.urlopen(req, timeout=REQ_TIMEOUT) as r:
            final = r.geturl()
    except urllib.error.HTTPError as e:
        return e.code in (404, 410)
    except Exception:
        return False
    h0 = urllib.parse.urlparse(url).netloc
    h1 = urllib.parse.urlparse(final).netloc
    return _reg_domain(h0) != _reg_domain(h1)


# (7) Dedupe canonico da biblioteca --------------------------------------
def _fatos_mesclar(existentes, novos):
    """Funde registros da biblioteca sem empilhar duplicata: o
    mesmo lugar lido por URLs diferentes (portal + site proprio +
    prefeitura) vira UM registro — chave = nome normalizado
    (NFKC, sem 道の駅/pontuacao, igual-ou-prefixo) + municipio;
    URL igual tambem funde. Quem fica e a leitura mais recente."""
    def compativel(e, n):
        if e.get("url") and e.get("url") == n.get("url"):
            return True
        en = _norm_nome(e.get("name"))
        nn = _norm_nome(n.get("name"))
        if not en or not nn or min(len(en), len(nn)) < 3:
            return False
        if not (en == nn or en.startswith(nn) or nn.startswith(en)):
            return False
        em, nm = e.get("muni") or "", n.get("muni") or ""
        return em == nm or not em or not nm

    out = []
    for novo in list(existentes) + list(novos):
        idx = None
        for i, e in enumerate(out):
            if compativel(e, novo):
                idx = i
                break
        if idx is None:
            out.append(novo)
            continue
        atual = out[idx]
        if (novo.get("read_at") or "") >= (atual.get("read_at") or ""):
            fundido = dict(novo)
            if not fundido.get("muni"):
                fundido["muni"] = atual.get("muni") or ""
            if not fundido.get("criteria"):
                fundido["criteria"] = atual.get("criteria")
            out[idx] = fundido
        elif not atual.get("muni") and novo.get("muni"):
            atual["muni"] = novo["muni"]
    return out


# (8) Espelho no povo ------------------------------------------------------
def _espelho_de(impressao, impressoes, limiar=0.9):
    """Relato ja visto com o MESMO comeco (200 caracteres
    normalizados, similaridade >= 0,9)? Devolve a URL original —
    consenso fabricado (o mesmo texto copiado em N dominios)
    conta como UM relato."""
    import difflib
    for imp, url in impressoes:
        if difflib.SequenceMatcher(None, impressao, imp).ratio() \
                >= limiar:
            return url
    return None


# Passada das armadilhas 2, 3b, 4 e 5 sobre a entrega montada.
# Roda DEPOIS da armadilha da contradicao, so na camada oficial
# (artigo e contexto, sem selo), antes do veredito e da biblioteca.
def _armadilhas_entrega(want, places, criteria, base, site_caido=False):
    crit = {c["id"]: c for c in criteria}
    casos = []

    def registra(p, a, tipo, antigo, novo, acao):
        casos.append({
            "lugar": p.get("name"), "criterio": a.get("criterion"),
            "pergunta": (crit.get(a.get("criterion"), {}).get("ask_jp")
                         or a.get("label") or ""),
            "veredito_antigo": antigo, "veredito_novo": novo,
            "citacao": a.get("quote") or "", "tipo": tipo,
            "acao": acao})

    # (3b) Site oficial do cadastro caido: sem a ancora do selo,
    # NENHUM veredito desta entrega se sustenta.
    if site_caido:
        travados = 0
        for p in places:
            for a in p["answers"]:
                if a["verdict"] != "nao_diz":
                    antigo = a["verdict"]
                    a["verdict"] = "nao_diz"
                    a["quote"] = ""
                    a["armadilha"] = "site_oficial_caido"
                    registra(p, a, "site_oficial_caido", antigo,
                             "nao_diz", "travado")
                    travados += 1
        if travados:
            log(f"armadilha (site caido): {travados} veredito(s) "
                f"travados em NAO DIZ — QUERO Nº {want.get('number')}")
        if casos:
            base.setdefault("armadilha", []).extend(casos)
        return casos

    olhares = 0
    for p in places:
        if p.get("layer") != "oficial":
            continue
        for a in p["answers"]:
            c = crit.get(a.get("criterion"), {})
            # (2) numero fora da citacao
            if _violacao_numero(a, c):
                antigo = a["verdict"]
                cit = a.get("quote") or ""
                a["verdict"] = "nao_diz"
                a["quote"] = ""
                a["armadilha"] = "numero_fora_da_citacao"
                casos.append({
                    "lugar": p.get("name"),
                    "criterio": a.get("criterion"),
                    "pergunta": c.get("ask_jp") or a.get("label")
                    or "",
                    "veredito_antigo": antigo,
                    "veredito_novo": "nao_diz", "citacao": cit,
                    "tipo": "numero_fora_da_citacao",
                    "acao": "rebaixado"})
                log(f"armadilha (numero): '{p.get('name')}' "
                    f"{a.get('criterion')}: {antigo} -> nao_diz — "
                    f"o numero nao esta na citacao: {cit[:80]}")
                continue
            # (4) bandeira de sazonalidade (nao muda o veredito)
            if a["verdict"] == "sim":
                trecho = _sazonal_trecho(a.get("quote"))
                if trecho:
                    a["sazonal"] = trecho
                    log(f"armadilha (sazonal): '{p.get('name')}' "
                        f"{a.get('criterion')}: {trecho}")
            # (5) citacao-fragmento -> segundo olhar
            if a["verdict"] in ("sim", "nao") \
                    and not _criterio_fechamento(c) \
                    and _eh_fragmento(a.get("quote")):
                antigo = a["verdict"]
                cit = a.get("quote") or ""
                pergunta = c.get("ask_jp") or a.get("label") or ""
                if olhares >= FRAGMENTO_TETO:
                    a["armadilha"] = "fragmento"
                    casos.append({
                        "lugar": p.get("name"),
                        "criterio": a.get("criterion"),
                        "pergunta": pergunta,
                        "veredito_antigo": antigo,
                        "veredito_novo": antigo, "citacao": cit,
                        "tipo": "fragmento", "acao": "sem_olhar"})
                    continue
                olhares += 1
                novo = _segundo_olhar(pergunta, cit, antigo)
                if olhares > 1:
                    eye_pace()
                if novo is None:
                    a["verdict"] = "nao_diz"
                    a["quote"] = ""
                    a["armadilha"] = "rebaixado_sem_olho"
                    registra(p, a, "fragmento", antigo, "nao_diz",
                             "rebaixado_sem_olho")
                elif novo == antigo:
                    registra(p, a, "fragmento", antigo, antigo,
                             "confirmado")
                elif novo == "nao_diz":
                    a["verdict"] = "nao_diz"
                    a["quote"] = ""
                    a["armadilha"] = "rebaixado"
                    registra(p, a, "fragmento", antigo, "nao_diz",
                             "rebaixado")
                else:
                    a["verdict"] = novo
                    a["armadilha"] = "corrigido"
                    registra(p, a, "fragmento", antigo, novo,
                             "corrigido")
                log(f"armadilha (fragmento): '{p.get('name')}' "
                    f"{a.get('criterion')}: {antigo} -> "
                    f"{a['verdict']} — citacao curta demais: "
                    f"{cit[:60]}")
    if casos:
        base.setdefault("armadilha", []).extend(casos)
        mexidos = [c for c in casos
                   if c["acao"] not in ("confirmado", "sem_olhar")]
        if mexidos:
            base["notes"].append(
                f"Armadilhas preventivas: {len(mexidos)} "
                "veredito(s) corrigidos/rebaixados/travados antes "
                "da entrega (casos no campo 'armadilha').")
    return casos


# (6) Fila de releitura por idade ---------------------------------------
RELEITURA_IDADE_DIAS = 90
RELEITURA_IDADE_TETO = 3


def _releitura_idade(wants, ja_feitos, shouts):
    """Fato envelhece mesmo sem a pagina mudar: QUERO cuja leitura
    mais recente (na biblioteca) passou de 90 dias volta pra fila —
    os mais velhos primeiro, no maximo 3 por turno, DEPOIS dos
    QUEROs novos. Registrado no diario como 'releitura por idade'.
    (A memoria viva ja revisita PAGINAS mudadas; isto cobre o que
    nao mudou de pagina, mas envelheceu.)"""
    if not FACTS_FILE.exists() or not (GROQ_KEY or GEMINI_KEY):
        return 0
    try:
        facts = json.loads(FACTS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return 0
    recentes = {}
    for x in facts:
        n = x.get("want_number")
        if n is None:
            continue
        ra = x.get("read_at") or ""
        if ra > recentes.get(n, ""):
            recentes[n] = ra
    now_dt = datetime.now(JST)
    fila = []
    for n, ra in recentes.items():
        try:
            age_d = (now_dt - datetime.fromisoformat(
                ra)).total_seconds() / 86400
        except Exception:
            continue
        if age_d >= RELEITURA_IDADE_DIAS:
            fila.append((ra, n, age_d))
    fila.sort()
    by_n = {w.get("number"): w for w in wants}
    feitos = 0
    for ra, n, age_d in fila:
        if feitos >= RELEITURA_IDADE_TETO:
            break
        if n in ja_feitos:
            continue
        w = by_n.get(n)
        if not w or w.get("kind") != "fato" or not w.get("active"):
            continue
        _ETAPA["nome"] = f"releitura por idade Nº{n}"
        log(f"releitura por idade: QUERO Nº {n} — a leitura mais "
            f"recente tem {age_d:.0f} dias ({ra[:10]}); relendo")
        try:
            results = hunt_fact(w)
        except Exception as e:
            log(f"releitura por idade: QUERO Nº {n} FALHOU "
                f"({type(e).__name__}) — fica pra proxima")
            continue
        if results.get("shout"):
            shouts.extend(results["shout"])
        _grava_entrega(w, results)
        feitos += 1
    if feitos:
        log(f"releitura por idade: {feitos} QUERO(s) relidos")
    return feitos


# (1b) A gravacao da entrega ---------------------------------------------
def _grava_entrega(want, results):
    """Escreve o results-N.json — MENOS entrega de fato VAZIA:
    arquivo com zero lugares lidos finge 'entregue' (foi o que os
    QUEROs 129-132 ganharam quando o turno cortou no fim). Fato sem
    nenhum lugar lido NAO se grava: a ausencia do arquivo e o sinal
    honesto de 'ainda nao lido', e a fila ja trata ausencia como
    prioridade maxima. O que foi lido no meio do caminho se salva
    pela gravacao incremental de hunt_fact (_grava_parcial)."""
    out = BASE / f"results-{want.get('number')}.json"
    if results.get("kind") == "fato" and not results.get("places"):
        log(f"QUERO Nº {want.get('number')}: entrega de fato sem "
            "nenhum lugar lido — arquivo NAO gravado (ficou pra "
            "proxima; ausencia = ainda nao lido)")
        return False
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    return True


# --- Pacote B (2026-11-30, aprovado pelo Fabricio): passada LEVE -------
# Primeira passada barata pras estacoes NUNCA lidas: no maximo 2
# lugares (o site proprio do mapa de sites + a pagina do portal
# regional do cadastro), SEM busca, com TODAS as guardas e
# armadilhas de sempre — leve = menos lugares, nunca regra frouxa.
# O que os 2 lugares nao responderem fica NAO DIZ, igual a hoje.
# A entrega leve carimba "passada": "leve" (results + facts) e NAO
# conta como leitura completa: quando o montador enfileira a
# segunda passada (profundos.json), a guarda de frescor nao pula a
# estacao e a leitura completa SUBSTITUI a leve (merge canonico).
LEVE_FILE = BASE / "leve.json"
PROFUNDOS_FILE = BASE / "profundos.json"


def _fila_numeros(path):
    """Numeros de uma fila JSON (leve.json/profundos.json): lista
    simples de numeros de QUERO, na ordem. Tolera arquivo ausente
    ou ilegivel (fila vazia) e o formato {"fila": [...]}."""
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    if isinstance(d, dict):
        d = d.get("fila", [])
    out = []
    for n in d if isinstance(d, list) else []:
        try:
            n = int(n)
        except Exception:
            continue
        if n not in out:
            out.append(n)
    return out


def _leve_numeros():
    return _fila_numeros(LEVE_FILE)


def _profundos_numeros():
    return _fila_numeros(PROFUNDOS_FILE)


def _fila_baixa(path, numero):
    """Tira o numero da fila e grava — so se ele estava la."""
    fila = _fila_numeros(path)
    if numero in fila:
        fila.remove(numero)
        try:
            path.write_text(json.dumps(fila, ensure_ascii=False),
                            encoding="utf-8")
        except Exception:
            pass


def _baixa_filas_apos_entrega(want, results):
    """Pacote B: entrega BOA de fato paga a divida das filas leve
    e profunda — o numero sai de leve.json e/ou profundos.json.
    'Boa' = os criterios da guarda de frescor e da pista rapida:
    lugares lidos, sem eye_error, nao parcial. Entrega vazia ou
    com erro NAO paga: o numero fica na fila pra proxima passada
    (a mesma regra da divida do releituras.json)."""
    if results.get("kind") != "fato":
        return
    if results.get("eye_error") or results.get("parcial"):
        return
    if not results.get("places"):
        return
    n = want.get("number")
    _fila_baixa(LEVE_FILE, n)
    _fila_baixa(PROFUNDOS_FILE, n)


# --- Estaciona-e-segue (2026-12-01): sincronizacao com a pilha --------
def _dificeis_sync(want, results):
    """Um ponto so de sincronizacao entre a entrega de fato e a
    pilha das dificeis (dificeis.json), chamado pelo main pra
    TODA entrega de fato (inclusive as que voltaram da guarda de
    frescor e as que quebraram):

    - entrega COMPLETA (a regua de sempre: lugares lidos, sem
      eye_error, nao parcial) -> a estacao SAI da pilha. Vale
      qualquer veredito, inclusive a leitura completa em que a
      pagina oficial nao diz nada: NAO DIZ e veredito, NUNCA
      motivo de estacionar.
    - aborto por COTA do olho -> problema da frota, nao da
      estacao: nao estaciona (o proximo turno tenta de novo).
    - o resto -> ESTACIONA com o motivo classificado dos sinais
      da leitura (orcamento/site fora/PDF/divergencia/anexo).
    Falha aqui nunca quebra a cacada (a pilha e aditiva)."""
    if dificeis is None or not isinstance(results, dict):
        return
    if results.get("kind") != "fato":
        return
    n = want.get("number")
    if n is None:
        return
    try:
        if dificeis.entrega_completa(results):
            if dificeis.desestacionar(BASE, n):
                log(f"QUERO Nº {n}: leitura completou — saiu da "
                    "pilha das dificeis")
            return
        if results.get("quota_abort"):
            return
        est = results.get("estacionada") or {}
        sinais = dict(results.get("sinais_dificeis") or {})
        sinais.update({
            "quota_abort": False,
            "orcamento": bool(est),
            "site_caido": bool(results.get("site_oficial_caido")),
            "lugares": len(results.get("places") or []),
            "divergencias": (
                len(results.get("parser_divergencias") or [])
                + len(results.get("molde_divergencias") or [])
                + len(results.get("armadilha") or [])),
            "eye_error": results.get("error")
                         or results.get("eye_error") or "",
        })
        motivo, nota = dificeis.classificar(sinais)
        if motivo is None:
            return
        if est.get("motivo"):
            motivo = est["motivo"]
            nota = est.get("nota") or nota
        it = dificeis.estacionar(BASE, n, want.get("what") or "",
                                 motivo, nota)
        log(f"QUERO Nº {n}: ESTACIONADA na pilha das dificeis "
            f"({motivo}: {nota}) — tentativa {it.get('tentativas')}; "
            "o turno segue pra proxima")
        results["estacionada"] = {"motivo": motivo, "nota": nota}
    except Exception as e:
        log(f"dificeis: sincronizacao falhou ({type(e).__name__}) "
            "— a cacada segue sem a pilha")


# (9) Alarme de doenca ------------------------------------------------------
# O estado mora no heartbeat.json — o workflow ja o grava todo
# turno, nenhum arquivo novo pra lembrar. "Turno falhou" = excecao
# que escapou do main (a etapa fica em _ETAPA) OU toda entrega de
# fato da rodada vazia/com erro (olho morto, cota, rede). 2 seguidos
# = grito de DOENTE na issue de sempre.
_ETAPA = {"nome": "arranque"}


def _saude_load():
    try:
        d = json.loads(HEART_FILE.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _saude_save(d):
    try:
        HEART_FILE.write_text(json.dumps(d, ensure_ascii=False,
                                         indent=1),
                              encoding="utf-8")
    except Exception:
        pass


def _turno_falhou(etapa, erro):
    d = _saude_load()
    d["falhas_seguidas"] = int(d.get("falhas_seguidas") or 0) + 1
    d["ultima_falha"] = {
        "etapa": etapa, "erro": str(erro)[:200],
        "at": datetime.now(JST).isoformat(timespec="seconds")}
    _saude_save(d)
    log(f"saude: turno FALHOU na etapa '{etapa}' — "
        f"{d['falhas_seguidas']} falha(s) seguida(s)")
    if d["falhas_seguidas"] == 2:
        _shout([f"🩺 DOENTE: 2 turnos seguidos de caça falharam — "
                f"última etapa: {etapa} ({str(erro)[:120]}). "
                "O robô precisa do Jarbas."])
    return d["falhas_seguidas"]


def _turno_ok():
    d = _saude_load()
    if d.get("falhas_seguidas"):
        log(f"saude: turno bom — contador de falhas zerado "
            f"(estava em {d['falhas_seguidas']})")
    d["falhas_seguidas"] = 0
    d["ultimo_turno_ok"] = datetime.now(JST).isoformat(
        timespec="seconds")
    _saude_save(d)



RULE_LINK_WORDS = ("よくある質問", "faq", "ご利用案内", "利用案内",
                   "ご利用について", "入浴", "注意事項", "お願い",
                   "ルール", "規則", "施設案内", "営業案内",
                   "チケット", "料金", "アクセス", "交通", "駐車場",
                   "annai", "guide", "rules", "tickets", "access")

# Rotulos de link de OPERADOR: a instalacao (onsen, RV park,
# camping) costuma ter site proprio, noutro dominio — e ele
# quem responde o que a pagina da estacao silencia.
OPERATOR_WORDS = ("rvパーク", "rv park", "温泉", "日帰り",
                  "キャンプ場", "オートキャンプ")


def follow_rule_links(page_url, page_html, cache):
    """Teach the feet: from a site's front page, follow up to 2
    same-host links that smell like rules (FAQ / usage guide) and
    bring their text back — that is where tattoo/children rules
    live, never on the front page. PLUS one cross-host OPERATOR
    link (onsen / RV park / camping run by someone else): the
    operator answers what the station page keeps silent about
    (QA Gunma 2026-11-29). Returns (text, [urls])."""
    host = urllib.parse.urlparse(page_url).netloc.lower()
    found = []
    same = 0
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',
                         page_html, re.S | re.I):
        href = unescape(m.group(1)).strip()
        label = unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip().lower()
        if not href or href.startswith(("#", "javascript:", "mailto:",
                                         "tel:")):
            continue
        full = urllib.parse.urljoin(page_url, href)
        p = urllib.parse.urlparse(full)
        clean = full.split("#")[0]
        if p.netloc.lower() != host:
            if len(found) < 4 and clean not in found \
                    and clean != page_url.split("#")[0] \
                    and any(w in label for w in OPERATOR_WORDS):
                found.append(clean)
            continue
        hay = label + " " + p.path.lower()
        if same < 3 and any(w in hay for w in RULE_LINK_WORDS):
            if clean != page_url.split("#")[0] and clean not in found:
                found.append(clean)
                same += 1
        if len(found) >= 4:
            break
    def _score(u):
        p = urllib.parse.urlparse(u).path.lower()
        s = 0
        if "faq" in p:
            s += 3
        if "day-use" in p or "%e6%97%a5%e5%b8%b0" in p:
            s += 3
        if "annai" in p:
            s += 2
        return s
    found.sort(key=_score, reverse=True)
    texts = []
    for u in found:
        if u not in cache:
            t = ""
            try:
                t = html_to_text(fetch(u))
            except Exception as e:
                log(f"fact nav failed {u}: {type(e).__name__}")
            cache[u] = rescue_text(u, t)
        if cache[u]:
            texts.append(cache[u][:4500])
    return "\n\n".join(texts), found


def _rep_load():
    try:
        return json.loads(REP_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _rep_bump(host, kind):
    if not host:
        return
    rep = _rep_load()
    e = rep.setdefault(host, {"ok": 0, "blocked": 0})
    e[kind] = e.get(kind, 0) + 1
    try:
        REP_FILE.write_text(json.dumps(rep, ensure_ascii=False,
                                       indent=1), encoding="utf-8")
    except Exception:
        pass


def _read_url_text(url, force_stealth=False, force_disguise=False):
    """Read one page for the revisit/watch arms: reputation-aware
    (a host that blocked us twice and never answered goes straight
    to the Jina rescue), the ladder as the net, bumps the
    reputation. force_stealth goes straight to the disguised
    browser (Scrapling) - for known fortresses and for tests."""
    host = urllib.parse.urlparse(url).netloc.lower()
    if force_stealth or force_disguise:
        text = rescue_text(url, "", force_stealth=force_stealth,
                           force_disguise=force_disguise)
        _rep_bump(host, "ok" if len(text) >= 200 else "blocked")
        return text
    e = _rep_load().get(host, {})
    jina_first = e.get("blocked", 0) >= 2 and e.get("ok", 0) == 0
    text = ""
    if not jina_first:
        try:
            text = html_to_text(fetch(url))
            if len(text) >= 200:
                _rep_bump(host, "ok")
        except Exception:
            _rep_bump(host, "blocked")
    if len(text) < 200:
        text = rescue_text(url, text)
    return text


def _changes_load():
    try:
        return json.loads(CHANGES_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def _changes_save(changes):
    try:
        CHANGES_FILE.write_text(json.dumps(changes[-50:],
                                ensure_ascii=False, indent=1),
                                encoding="utf-8")
    except Exception:
        pass


def _diff_answers(old_answers, new_answers):
    old = {a["criterion"]: a["verdict"] for a in old_answers}
    diffs = []
    for a in new_answers:
        cid = a["criterion"]
        if cid in old and old[cid] != a["verdict"]:
            diffs.append({"criterion": cid, "label": a["label"],
                          "from": old[cid], "to": a["verdict"],
                          "quote": a["quote"]})
    return diffs


REVISIT_MIN_AGE_H = 48


def revisit_facts():
    """Living memory: re-read the stalest known places (max 2 per
    run), compare verdicts, record what CHANGED. Facts with no
    stored criteria borrow the plan from their want, once."""
    if not FACTS_FILE.exists() or not (GROQ_KEY or GEMINI_KEY):
        return []
    try:
        facts = json.loads(FACTS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []
    now_dt = datetime.now(JST)
    stale = []
    for x in facts:
        if x.get("layer") == "artigo":
            continue
        try:
            age = (now_dt - datetime.fromisoformat(
                x["read_at"])).total_seconds() / 3600
        except Exception:
            continue
        if age >= REVISIT_MIN_AGE_H:
            stale.append((age, x))
    stale.sort(key=lambda t: -t[0])
    if not stale:
        return []
    wants_by_n = {}
    if WANTS_FILE.exists():
        try:
            wants_by_n = {w.get("number"): w for w in
                          json.loads(WANTS_FILE.read_text(
                              encoding="utf-8"))}
        except Exception:
            pass
    changes = _changes_load()
    found, done = [], 0
    for age, x in stale[:2]:
        criteria = x.get("criteria")
        if not criteria:
            w = wants_by_n.get(x.get("want_number"))
            if not w:
                continue
            try:
                _, criteria = eye_plan(w)
            except Exception:
                continue
            x["criteria"] = criteria
        text = _read_url_text(x["url"])
        if len(text) < 200:
            log(f"revisit: could not re-read {x['url']}")
            continue
        name, answers = eye_read_page(
            x["url"], _excerpts(text, criteria), criteria)
        log(f"revisit read: {x['name']} -> "
            f"{[(a['criterion'], a['verdict']) for a in answers]}")
        diffs = _diff_answers(x["answers"], answers)
        x["answers"] = answers
        x["read_at"] = now_dt.isoformat(timespec="seconds")
        if diffs:
            rec = {"name": x["name"], "url": x["url"],
                   "at": x["read_at"], "diffs": diffs}
            changes.append(rec)
            found.append(rec)
            x["last_change"] = rec
            log(f"revisit MUDOU: {x['name']} - " + ", ".join(
                f"{d['label']}: {d['from']}->{d['to']}" for d in diffs))
        else:
            log(f"revisit ok (sem mudanca): {x['name']}")
        done += 1
        eye_pace()
    if done:
        try:
            FACTS_FILE.write_text(json.dumps(_fatos_mesclar(facts, []), ensure_ascii=False,
                                  indent=1), encoding="utf-8")
        except Exception:
            pass
        _changes_save(changes)
    return found


def _fact_skeleton(want, kind):
    return {
        "kind": kind, "want_number": want.get("number"),
        "want_what": want.get("what"),
        "swept_at": datetime.now(JST).isoformat(timespec="seconds"),
        "fits": [], "fits_total": 0, "near": [], "near_total": 0,
        "unconfirmed": [], "unconfirmed_total": 0, "examples": [],
        "swept": 0, "rejected": 0, "notes": [], "sources": [],
        "criteria": [], "places": [], "answered": 0,
    }


def hunt_deadline(want):
    """kind=prazo: a date that matters. Pure calendar math, no web,
    no eye — the robot counts the days and shouts when it nears."""
    base = _fact_skeleton(want, "prazo")
    try:
        target = datetime.strptime(want["date"], "%Y-%m-%d").date()
    except Exception:
        base["verdict"] = ["QUERO de prazo sem data válida "
                           "(use AAAA-MM-DD)."]
        return base
    days = (target - datetime.now(JST).date()).days
    base["days_left"] = days
    when = target.strftime("%d/%m/%Y")
    if days < 0:
        base["verdict"] = [f"⏰ 【{want['what']}】 já passou "
                           f"({when}, há {-days} dias)."]
    elif days == 0:
        base["verdict"] = [f"🚨 【{want['what']}】 é HOJE ({when})."]
        base["shout"] = [f"PRAZO HOJE: {want['what']} ({when})"]
    elif days == 1:
        base["verdict"] = [f"🚨 【{want['what']}】 é AMANHÃ ({when})."]
        base["shout"] = [f"PRAZO AMANHÃ: {want['what']} ({when})"]
    elif days <= 7:
        base["verdict"] = [f"⚠️ 【{want['what']}】 faltam {days} dias "
                           f"({when})."]
        base["shout"] = [f"PRAZO em {days} dias: {want['what']} "
                         f"({when})"]
    else:
        base["verdict"] = [f"⏳ 【{want['what']}】 faltam {days} dias "
                           f"({when})."]
    log(f"deadline: {want['what']} -> {days} days left")
    return base


def hunt_watch(want):
    """kind=vigia: watch ONE page. The eye answers the want's
    questions on every run; the answers go into a history and any
    change from the last watch is a MUDOU (and a shout)."""
    base = _fact_skeleton(want, "vigia")
    url = want.get("url") or ""
    if not url:
        base["verdict"] = ["QUERO de vigia sem URL pra vigiar."]
        return base
    if not (GROQ_KEY or GEMINI_KEY):
        base["eye"] = "off"
        base["verdict"] = ["O olho está desligado — sem vigia."]
        return base
    base["eye"] = "on"
    try:
        _, criteria = _plan_for(want)
    except Exception as e:
        base["verdict"] = ["O olho piscou ao planejar a vigia."]
        base["eye_error"] = _err_detail(e)
        return base
    base["criteria"] = [{"id": c["id"], "label": c["label"]}
                        for c in criteria]
    text = _read_url_text(url,
                          force_stealth=bool(want.get("furtivo")),
                          force_disguise=bool(want.get("disfarce")))
    if len(text) < 200:
        base["verdict"] = [f"Não consegui ler a página vigiada "
                           f"({url})."]
        return base
    name, answers = eye_read_page(url, _excerpts(text, criteria),
                                  criteria)
    now = base["swept_at"]
    try:
        hist = json.loads(WATCH_FILE.read_text(encoding="utf-8"))
    except Exception:
        hist = {}
    entries = hist.get(url, [])
    diffs = _diff_answers(entries[-1]["answers"], answers) \
        if entries else []
    entries.append({"at": now, "answers": answers})
    hist[url] = entries[-30:]
    try:
        WATCH_FILE.write_text(json.dumps(hist, ensure_ascii=False,
                              indent=1), encoding="utf-8")
    except Exception:
        pass
    base["places"] = _filtrar_places_lixo(
        [{"name": name or want["what"], "url": url,
          "domain": urllib.parse.urlparse(url).netloc,
          "answers": answers, "read_at": now,
          "read_pages": [url], "layer": "oficial"}], base)
    base["answered"] = sum(1 for a in answers
                           if a["verdict"] != "nao_diz")
    base["swept"] = 1
    vlabel = {"sim": "PODE", "nao": "NÃO PODE", "nao_diz": "NÃO DIZ"}
    parts = " · ".join(
        f"{a['label'].replace('?', '')}: {vlabel[a['verdict']]}"
        for a in answers)
    verdict = [f"Vigiando 【{name or want['what']}】 {parts}"]
    if diffs:
        changes = _changes_load()
        changes.append({"name": name or want["what"], "url": url,
                        "at": now, "diffs": diffs})
        _changes_save(changes)
        verdict.append("MUDOU desde a última vigia: " + " · ".join(
            f"{d['label']}: {vlabel[d['from']]} → {vlabel[d['to']]}"
            for d in diffs))
        base["shout"] = [f"MUDOU na página vigiada "
                         f"【{name or want['what']}】: " + " · ".join(
                             f"{d['label']}: {d['from']}->{d['to']}"
                             for d in diffs)]
    base["verdict"] = verdict
    base["eye_errors"] = dict(EYE_ERRORS)
    log(f"watch: {url} -> {base['answered']} answered, "
        f"{len(diffs)} changes")
    return base


def _shout(items):
    """Speak louder: ONE GitHub issue per new shout, deduped by
    shout-log.json. Uses the workflow's built-in GH_TOKEN; without
    a token the shout stays in the log and on the board."""
    items = [i for i in items if i]
    if not items:
        return
    key = "||".join(items)[:220]
    try:
        seen = json.loads(SHOUTLOG_FILE.read_text(encoding="utf-8"))
    except Exception:
        seen = []
    if key in seen:
        return
    token = os.environ.get("GH_TOKEN", "")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if token and repo:
        # Fecha a novidade anterior antes de abrir a nova
        # (2026-12-16: 228 acumuladas escondiam alerta real).
        # Titulo exato apenas; alerta de outra familia nunca tocado.
        try:
            pagina = 1
            while True:
                req_lista = urllib.request.Request(
                    f"https://api.github.com/repos/{repo}/issues"
                    f"?state=open&per_page=100&page={pagina}",
                    headers={"User-Agent": UA,
                             "Authorization": "Bearer " + token,
                             "Accept": "application/vnd.github+json"})
                with urllib.request.urlopen(req_lista, timeout=30) as r:
                    lote = json.loads(r.read().decode("utf-8"))
                if not lote:
                    break
                for antiga in lote:
                    if antiga.get("title") != "🐾 Karutaro: novidade na caça":
                        continue
                    req_fecha = urllib.request.Request(
                        f"https://api.github.com/repos/{repo}/issues/"
                        f"{antiga['number']}",
                        data=json.dumps({"state": "closed",
                                         "state_reason": "not_planned"}
                                        ).encode("utf-8"),
                        method="PATCH",
                        headers={"Content-Type": "application/json",
                                 "User-Agent": UA,
                                 "Authorization": "Bearer " + token,
                                 "Accept": "application/vnd.github+json"})
                    with urllib.request.urlopen(req_fecha, timeout=30):
                        pass
                pagina += 1
        except Exception as e:
            log(f"shout: fechar anterior falhou ({type(e).__name__})")
        body = ("O Karutaro achou algo que merece seus olhos:\n\n"
                + "\n".join(f"- {i}" for i in items)
                + "\n\nQuadro: https://wrongandugly.github.io/Karutaro/")
        req = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/issues",
            data=json.dumps({"title": "🐾 Karutaro: novidade na caça",
                             "body": body}).encode("utf-8"),
            method="POST",
            headers={"Content-Type": "application/json",
                     "User-Agent": UA,
                     "Authorization": "Bearer " + token,
                     "Accept": "application/vnd.github+json"})
        try:
            with urllib.request.urlopen(req, timeout=30):
                pass
            log("shout: issue aberta no GitHub")
        except Exception as e:
            log(f"shout: issue falhou ({type(e).__name__}) - "
                "fica no quadro")
    else:
        log("shout (sem token aqui): " + " | ".join(items))
    seen.append(key)
    try:
        SHOUTLOG_FILE.write_text(json.dumps(seen[-100:],
                                 ensure_ascii=False, indent=1),
                                 encoding="utf-8")
    except Exception:
        pass


def _heartbeat():
    try:
        d = _saude_load()
        d["last_run"] = datetime.now(JST).isoformat(timespec="seconds")
        HEART_FILE.write_text(json.dumps(d, ensure_ascii=False),
                              encoding="utf-8")
    except Exception:
        pass


VISION_HINTS = ("料金", "案内", "利用", "施設", "営業", "時間",
                "マップ", "price", "guide", "info", "menu", "map")

# Dieta da visao (2026-11-29): a cacada nº 2 de Gunma morreu porque a
# visao gastou a cota lendo enfeite (logo, botao de menu, placeholder).
# Nome de arquivo com cara de enfeite NUNCA vira candidato a visao.
VISION_JUNK = ("logo", "hnav", "gnav", "nav_", "_nav", "-nav", "btn",
               "button", "placeholder", "spacer", "icon", "loading",
               "loding", "banner", "header", "footer", "facebook",
               "instagram", "twitter", "share", "sns_", "_sns")
# Disjuntor da visao: uma falha (429/timeout/503) desliga a visao pelo
# resto da rodada — visao e bonus; o texto continua sem ela.
_vision_state = {"broken": False}


def _page_images(html, base_url):
    """Images of an official page that might carry the facts:
    Japanese sites love fee tables and guides as IMAGES. Scored
    by hint words in the tag (src/alt); at most 2, deduped."""
    scored = []
    for m in re.finditer(r"<img[^>]+>", html or "", re.I):
        tag = m.group(0)
        sm = re.search(r"src=[\"']([^\"']+)[\"']", tag, re.I)
        if not sm:
            continue
        src = sm.group(1)
        if src.startswith("data:") or src.lower().endswith(
                (".svg", ".gif", ".ico")):
            continue
        nome = src.rsplit("/", 1)[-1].lower()
        if any(j in nome for j in VISION_JUNK):
            continue
        score = sum(1 for h in VISION_HINTS if h in tag)
        if score < 1:
            # sem nenhuma pista de conteudo na tag, e enfeite:
            # NAO entra (antes as 2 primeiras da pagina entravam
            # por padrao — foi assim que logo/menu viraram leitura)
            continue
        scored.append((score, urllib.parse.urljoin(base_url, src)))
    scored.sort(key=lambda x: -x[0])
    seen, urls = set(), []
    for _, u in scored:
        if u not in seen:
            seen.add(u)
            urls.append(u)
    return urls[:2]


def _fetch_bytes(url, cap=2500000):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        ctype = r.headers.get_content_type()
        data = r.read(cap + 1)
    if len(data) > cap or not ctype.startswith("image/"):
        return None, ""
    return data, ctype


def gemini_vision_read(img_bytes, mime, criteria):
    """The eye LOOKS (Gemini is multimodal; the Groq lens is
    text-only). Same honesty contract, adapted to images: the
    model first TRANSCRIBES the image, then quotes from its own
    transcription - and the leash checks the quote against that
    transcription. Weaker than a page quote, and flagged so."""
    import base64 as _b64
    crit = "\n".join(f"- id={c['id']}: {c['ask_jp']}"
                      for c in criteria)
    prompt = (
        "You are the eye of a fact-checking robot. Look at this "
        "image from an official Japanese page and answer ONLY "
        "from text visible IN THE IMAGE.\n"
        "First transcribe ALL readable Japanese text in the image "
        "(field image_text). Then for each question answer "
        "sim/nao/nao_diz with a quote copied EXACTLY from your "
        "transcription (empty quote when nao_diz).\n"
        f"Questions:\n{crit}\n"
        "Return ONLY JSON: {\"image_text\": \"...\", \"answers\": "
        "[{\"criterion\": \"<id>\", \"verdict\": "
        "\"sim|nao|nao_diz\", \"quote\": \"...\"}]}")
    payload = {
        "contents": [{"parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": mime,
                             "data": _b64.b64encode(
                                 img_bytes).decode()}}]}],
        "generationConfig": {"temperature": 0.1,
                             "responseMimeType": "application/json"},
    }
    last = None
    for model in GEMINI_MODELS:
        if model in _GEMINI_DEAD:
            continue
        url = ("https://generativelanguage.googleapis.com/v1beta/"
               "models/" + model + ":generateContent")
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), method="POST",
            headers={"Content-Type": "application/json",
                     "User-Agent": UA, "x-goog-api-key": GEMINI_KEY})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read().decode("utf-8", "replace"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)
        except Exception as e:
            if getattr(e, "code", None) == 404:
                _GEMINI_DEAD.add(model)
                last = e
                continue
            raise
    if last is not None:
        raise last
    raise RuntimeError("gemini vision: nenhum modelo da cadeia")


def eye_read_image(page_url, html, criteria):
    """Vision pass over an official page's images. Returns extra
    answers flagged via='imagem' (the caller only lets them
    upgrade a nao_diz). No Gemini key = no vision, silently."""
    if not GEMINI_KEY:
        return []
    if _vision_state["broken"]:
        return []
    labels = {c["id"]: c["label"] for c in criteria}
    out = []
    for img_url in _page_images(html, page_url):
        try:
            data, mime = _fetch_bytes(img_url)
            if not data:
                continue
            got = gemini_vision_read(data, mime, criteria)
            transcript = _squash(got.get("image_text", ""))
            for a in got.get("answers", []):
                v = a.get("verdict")
                q = a.get("quote", "")
                if v in ("sim", "nao") and q \
                        and not _quote_ok(q, transcript):
                    log(f"vision leash: {a.get('criterion')} "
                        "downgraded - quote fora da transcricao")
                    v, q = "nao_diz", ""
                out.append({"criterion": a.get("criterion"),
                            "label": labels.get(a.get("criterion"),
                                                ""),
                            "verdict": v, "quote": q,
                            "via": "imagem"})
            log(f"vision: li imagem {img_url} "
                f"({len(got.get('image_text', ''))} chars "
                "transcritos)")
        except Exception as e:
            log(f"vision failed {img_url}: {type(e).__name__}: "
                f"{str(e)[:120]}")
            _vision_state["broken"] = True
            log("vision: disjuntor aberto — visao desligada pelo "
                "resto desta rodada (a leitura de texto continua)")
            break
    return out


def eye_plan_product(want):
    """One eye call: turn the PT product want into JP shop searches.
    As lojinhas japonesas (Off Mall, Treasure Factory) casam a palavra
    EXATA em japones; o texto cru em portugues volta vazio delas --
    nao e parede, e idioma. Yahoo/Rakuten aguentam o portugues, mas
    a regra da frota manda: toda fonte recebe as buscas em japones
    primeiro, o texto cru vai junto no fim da fila."""
    prompt = (
        "Você é o planejador de buscas do Karutaro. O usuário procura "
        "um PRODUTO usado no Japão.\n"
        f"Procura: \"{want.get('what')}\"\n"
        f"Detalhes: \"{want.get('details') or ''}\"\n"
        "Responda SOMENTE um JSON assim: "
        '{"queries": ["...","...","..."]}\n'
        "- queries: 3 buscas em JAPONÊS, do jeito que as lojas de "
        "usados do Japão escrevem. A PRIMEIRA é só o substantivo "
        "exato do produto, sem tamanho e sem marca (estoque usado é "
        "raro: busca estreita volta vazia). Mantenha o TIPO exato: "
        "snowboard é スノーボードブーツ — não troque por スノーブーツ "
        "nem スキーブーツ. As outras duas podem juntar tamanho "
        "(29 vira 29cm) e marca como a loja escreve. Nada de "
        "português, nada de frase completa: palavras de busca de loja."
    )
    plan = eye_json(prompt)
    return [q for q in plan.get("queries", []) if q][:3]


def _prod_queries_for(want):
    """JP sweep queries for a product want, planned ONCE and cached
    in plans.json (same doctrine as _plan_for). Eye failure = empty
    list and the hunt falls back to the raw queries, as before."""
    key = (f"prod2:{want.get('number')}|{want.get('what')}|"
           f"{want.get('details') or ''}")
    try:
        plans = json.loads(PLANS_FILE.read_text(encoding="utf-8"))
    except Exception:
        plans = {}
    if key in plans:
        return plans[key].get("queries", [])
    try:
        queries = eye_plan_product(want)
    except Exception as e:
        log(f"product plan failed ({type(e).__name__}) - raw queries")
        return []
    if queries:
        plans[key] = {"queries": queries}
        try:
            PLANS_FILE.write_text(json.dumps(plans, ensure_ascii=False,
                                  indent=1), encoding="utf-8")
        except Exception:
            pass
        log(f"product queries (JP): {queries}")
    return queries


# Plano-modelo fixo das ondas de michi-no-eki (pacote velocidade A,
# item 3): os ids/labels/ask_jp/keywords sao os MESMOS que o olho
# convergiu nas ondas 1-2 (onsen / car_sleep / dog / closed) — a
# biblioteca de fatos e os diffs dependem de ids estaveis.
_CRITERIOS_MICHI = [
    {"id": "onsen", "label": "Tem banho ou onsen?",
     "ask_jp": "この道の駅または併設施設に入浴施設（温泉・浴場）はありますか？料金はいくらですか？",
     "keywords": ["温泉", "入浴", "料金", "施設"]},
    {"id": "car_sleep", "label": "Pode dormir no carro?",
     "ask_jp": "車中泊は可能ですか？規則や制限はありますか？",
     "keywords": ["車中泊", "規則", "宿泊", "駐車"]},
    {"id": "dog", "label": "Cachorro pode entrar?",
     "ask_jp": "犬の入場は可能ですか？ドッグランはありますか？",
     "keywords": ["犬", "入場", "ドッグラン", "ペット"]},
    {"id": "closed", "label": "Estação está fechada?",
     "ask_jp": "現在、この道の駅は営業していますか？リフォーム中ですか？",
     "keywords": ["営業", "休業", "リフォーム", "閉鎖"]},
]


def _plano_modelo_michi(want):
    """Plano SEM olho pra QUERO de fato de onda michi (details
    comeca com 'Onda do robô' = o roteiro padrao de 4 criterios).
    As buscas imitam as que o olho gerava pras ondas. Qualquer
    outro QUERO devolve None e segue o caminho do olho."""
    if want.get("kind") != "fato":
        return None
    if not (want.get("details") or "").startswith("Onda do robô"):
        return None
    m = re.match(r"道の駅\s*(.+?)\s*\(", want.get("what") or "")
    nome = m.group(1) if m else (want.get("what") or "")
    queries = [f"道の駅 {nome} 公式サイト",
               f"道の駅 {nome} 利用案内 公式",
               f"道の駅 {nome} よくある質問"]
    criteria = [dict(c, keywords=list(c["keywords"]))
                for c in _CRITERIOS_MICHI]
    return queries, criteria


def _plan_for(want):
    """The eye plans ONCE per want (same what+details = same plan,
    forever): stable criterion ids across runs - the facts library
    and the diffs depend on them - and no quota burned re-planning
    what is already planned."""
    key = (f"{want.get('number')}|{want.get('what')}|"
           f"{want.get('details') or ''}|{want.get('url') or ''}")
    try:
        plans = json.loads(PLANS_FILE.read_text(encoding="utf-8"))
    except Exception:
        plans = {}
    if key in plans:
        p = plans[key]
        log("eye plan: cached (planned once, reused)")
        return p["queries"], p["criteria"]
    tpl = _plano_modelo_michi(want)
    if tpl is not None:
        # Roteiro padrao de onda michi: plano fixo, ZERO chamadas
        # de olho. Grava no plans.json como qualquer plano — o
        # cache continua sendo a primeira consulta.
        plans[key] = {"queries": tpl[0], "criteria": tpl[1]}
        try:
            PLANS_FILE.write_text(json.dumps(plans, ensure_ascii=False,
                                  indent=1), encoding="utf-8")
        except Exception:
            pass
        log("eye plan: MODELO michi (0 eye calls — roteiro padrao "
            "de onda, plano fixo)")
        return tpl
    queries, criteria = eye_plan(want)
    plans[key] = {"queries": queries, "criteria": criteria}
    try:
        PLANS_FILE.write_text(json.dumps(plans, ensure_ascii=False,
                              indent=1), encoding="utf-8")
    except Exception:
        pass
    return queries, criteria


def _track_update(want, fits):
    """Living memory for products: remember every fit by URL and
    diff each sweep - a NEW fit, a price DROP and a disappearance
    (probably sold) are shouts. The first sweep of a want only
    records (no shout spam). Returns shout strings."""
    try:
        track = json.loads(TRACK_FILE.read_text(encoding="utf-8"))
    except Exception:
        track = {}
    key = str(want.get("number"))
    old = track.get(key, {})
    first_time = not old
    now = datetime.now(JST).isoformat(timespec="seconds")
    cur, shouts = {}, []
    for it in fits:
        u = it.get("url")
        if not u:
            continue
        price = it.get("price")
        cur[u] = {"title": it.get("title", ""), "price": price,
                  "first": old.get(u, {}).get("first", now),
                  "last": now, "gone": False}
        o = old.get(u)
        if first_time:
            continue
        label = (it.get("title") or "")[:55]
        if o is None or o.get("gone"):
            shouts.append(f"QUERO Nº {key}: fit NOVO - {label}"
                          + (f" (¥{price:,})" if price else ""))
        elif o.get("price") and price and price < o["price"]:
            shouts.append(f"QUERO Nº {key}: preço CAIU - {label}: "
                          f"¥{o['price']:,} → ¥{price:,}")
    if not first_time:
        for u, o in old.items():
            if u not in cur and not o.get("gone"):
                o["gone"] = True
                o["gone_at"] = now
                cur[u] = o
                shouts.append(
                    f"QUERO Nº {key}: um fit sumiu (pode ter "
                    f"vendido) - {(o.get('title') or '')[:50]}")
    track[key] = cur
    try:
        TRACK_FILE.write_text(json.dumps(track, ensure_ascii=False,
                              indent=1), encoding="utf-8")
    except Exception:
        pass
    if shouts:
        log(f"track: {len(shouts)} novidade(s) no QUERO Nº {key}")
    return shouts


def selftest():
    """The robot grades itself against the answer key (gabarito):
    hand-verified pages whose verdicts were confirmed by reading
    them. A failure means the eye/leash regressed - shout it."""
    if not GABARITO_FILE.exists():
        log("selftest: no gabarito.json - nothing to grade")
        return 0
    cases = json.loads(GABARITO_FILE.read_text(encoding="utf-8"))
    results, fails = [], 0
    for case in cases:
        text = _read_url_text(case["url"])
        if len(text) < 200:
            results.append({"name": case["name"], "ok": False,
                            "why": "pagina nao leu"})
            fails += 1
            continue
        _, answers = eye_read_page(
            case["url"], _excerpts(text, case["criteria"]),
            case["criteria"])
        got = {a["criterion"]: a["verdict"] for a in answers}
        bad = {k: [v, got.get(k)] for k, v in
               case["expect"].items() if got.get(k) != v}
        results.append({"name": case["name"], "ok": not bad,
                        "diff": bad})
        if bad:
            fails += 1
        log(f"selftest: {case['name']} -> "
            f"{'OK' if not bad else 'ERROU ' + str(bad)}")
        eye_pace()
    out = {"at": datetime.now(JST).isoformat(timespec="seconds"),
           "passed": len(cases) - fails, "total": len(cases),
           "results": results}
    try:
        SELFTEST_FILE.write_text(json.dumps(out, ensure_ascii=False,
                                 indent=1), encoding="utf-8")
    except Exception:
        pass
    _heartbeat()
    if fails:
        _shout([f"AUTO-TESTE: o olho errou {fails} de {len(cases)} "
                "casos do gabarito - a leitura regrediu, investigar"])
    log(f"selftest: {len(cases) - fails}/{len(cases)} certos")
    return 0


POVO_CRITERIA = [{"id": "povo", "label": "Relato de visita",
                  "ask_jp": "訪問者の体験談・口コミ",
                  "keywords": ["混雑", "空いて", "所要時間", "おすすめ",
                               "朝一", "注意", "予約", "チケット"]}]
POVO_MARKS = ("口コミ", "体験談", "レビュー", "行ってきた", "レポ",
              "ブログ", "感想", "混雑", "blog", "note.com", "ameblo")


def _rodada_povo(want, places):
    """A rodada do povo (2026-11-29, pedido do Fabricio): depois
    das paginas oficiais, ler relatos de quem FOI (口コミ・
    体験談) e formar a OPINIAO DO POVO — sempre rotulada
    (sem selo), nunca toca no veredito oficial. Ate 10 relatos
    de dominios diferentes, com parada por saturacao: 3 relatos
    seguidos sem nada novo encerram a rodada. So roda quando o
    QUERO pede (campo "povo": true, ou os detalhes pedem
    opiniao/melhor horario) e a cacada nao e uma onda grande
    (lugares ja lidos < 25)."""
    detalhes = (want.get("details") or "").lower()
    pede = want.get("povo") or any(
        w in detalhes for w in ("melhor", "opini", "povo",
                                "口コミ", "experiên", "experien",
                                "vale a pena", "lotação", "lotacao"))
    if not pede or len(places) >= 25:
        return [], None
    nome = ""
    for p in places:
        if p.get("layer") == "oficial" and p.get("name"):
            nome = p["name"]
            break
    if not nome:
        nome = (want.get("what") or "")[:60]
    if not nome:
        return [], None
    vistos = {urllib.parse.urlparse(p["url"]).netloc.lower()
              for p in places}
    candidatos = []
    for q in (f"{nome} 口コミ 体験談", f"{nome} 混雑 何時 おすすめ"):
        try:
            for hit in web_search(q, limit=8):
                host = urllib.parse.urlparse(
                    hit["url"]).netloc.lower()
                if host in vistos \
                        or any(a in host for a in AGGREGATOR_HOSTS) \
                        or any(s in host for s in SOCIAL_HOSTS):
                    continue
                cheiro = ((hit.get("title") or "") + " "
                          + hit["url"]).lower()
                if not any(m in cheiro for m in POVO_MARKS):
                    continue
                vistos.add(host)
                candidatos.append(hit)
        except Exception as e:
            log(f"povo: busca falhou ({type(e).__name__})")
    extratos, fontes = [], []
    vistos_txt, seca = set(), 0
    impressoes, espelhos = [], 0
    for hit in candidatos:
        if len(extratos) >= 10 or seca >= 3:
            break
        try:
            texto = _read_url_text(hit["url"])
            if len(texto) < 400:
                continue
            # Armadilha preventiva (8): espelho — o mesmo relato
            # copiado em outro dominio NAO vira segundo relato.
            impressao = _squash(texto)[:200]
            original = _espelho_de(impressao, impressoes)
            if original is not None:
                espelhos += 1
                log(f"povo: ESPELHO — {hit['url'][:60]} repete o "
                    f"relato de {original[:60]}; consenso "
                    "fabricado conta como UM relato")
                continue
            impressoes.append((impressao, hit["url"]))
            prompt = (
                "Você é o leitor de relatos do Karutaro. O texto "
                "abaixo é um relato/blog de quem visitou "
                f"【{nome}】. Extraia SOMENTE o que o autor afirma "
                "por experiência própria (não copie propaganda). "
                "Responda SOMENTE JSON: {\"foi\": true/false — é "
                "relato de visita real?, \"melhor_horario\": \"o "
                "que ele diz de horário/lotação ('' se nada)\", "
                "\"tempo_real\": \"quanto tempo a visita levou "
                "('' se nada)\", \"dicas\": [\"dica prática\", "
                "máx. 3], \"clima\": \"impressão geral, 1 frase\"}\n"
                f"TEXTO:\n{_excerpts(texto, POVO_CRITERIA, sentences=False)[:9000]}")
            r = eye_json(prompt)
            eye_pace()
        except Exception as e:
            log(f"povo: leitura falhou {hit['url'][:60]}: "
                f"{type(e).__name__}")
            continue
        if not r or not r.get("foi"):
            continue
        novo = 0
        for campo in ("melhor_horario", "tempo_real"):
            v = (r.get(campo) or "").strip()
            if v and _squash(v)[:24] not in vistos_txt:
                vistos_txt.add(_squash(v)[:24])
                novo += 1
        for d in (r.get("dicas") or [])[:3]:
            chave = _squash(str(d))[:24]
            if chave and chave not in vistos_txt:
                vistos_txt.add(chave)
                novo += 1
        extratos.append({
            "melhor_horario": r.get("melhor_horario") or "",
            "tempo_real": r.get("tempo_real") or "",
            "dicas": [str(d) for d in (r.get("dicas") or [])[:3]],
            "clima": r.get("clima") or ""})
        fontes.append(hit["url"])
        seca = seca + 1 if novo == 0 else 0
        log(f"povo: relato {len(extratos)} lido "
            f"({novo} novidade(s)) — {hit['url'][:60]}")
    if len(extratos) < 3:
        if extratos:
            log(f"povo: so {len(extratos)} relato(s) — pouco pra "
                "formar opiniao; rodada sem conclusao")
        return [], None
    try:
        sintese = eye_json(
            "Você sintetiza relatos de visitantes para o Karutaro. "
            "Abaixo, extratos de relatos REAIS sobre "
            f"【{nome}】. Forme a opinião do povo: só afirmações "
            "apoiadas por 2+ relatos (ou 1, se for fato muito "
            "específico e prático). Responda SOMENTE JSON: "
            "{\"consenso\": [\"afirmação (N relatos)\", máx. 4], "
            "\"dicas\": [\"dica mais repetida\", máx. 3]}\n"
            + json.dumps(extratos, ensure_ascii=False))
    except Exception as e:
        log(f"povo: sintese falhou ({type(e).__name__})")
        return [], None
    consenso = [str(x) for x in (sintese.get("consenso") or [])][:4]
    dicas = [str(x) for x in (sintese.get("dicas") or [])][:3]
    if not consenso and not dicas:
        return [], None
    linhas = [f"O QUE O POVO DIZ (sem selo — {len(extratos)} "
              "relatos de visitantes; o oficial é quem manda no "
              "veredito): " + " · ".join(consenso + dicas)]
    povo = {"relatos": len(extratos), "fontes": fontes,
            "consenso": consenso, "dicas": dicas}
    if espelhos:
        povo["espelhos"] = espelhos
    return linhas, povo


# --- Parser de icones dos portais (2026-11-30) -------------------
# Portal oficial com pictograma + legenda publicada responde
# criterio de PRESENCA sem gastar o olho (parser_icones.py —
# portao de confianca em parser_portais.json). As respostas
# passam pela MESMA coleira das do olho (cada fatia da citacao
# tem que existir verbatim no HTML da pagina) e por todas as
# guardas da entrega; preco e fechamento nunca sao do parser.
# Divergencia parser x olho entre camadas NAO se resolve em
# silencio: vai pra base['parser_divergencias'], e 2+ do mesmo
# portal na mesma entrega desligam o portal (auto-desconfianca
# em parser_icones.desativa_portal) — a duvida escala pro
# Jarbas em vez de acumular.
_PARSER_TEMAS = (
    ("onsen", ("温泉", "入浴", "風呂", "onsen", "banho")),
    ("dog", ("ペット", "ドッグラン", "dog", "cachorro", "pet")),
    ("shachuhaku", ("車中泊", "shachuhaku", "car_sleep",
                    "pernoit", "pernoite")),
)


def _tema_do_criterio(c):
    alvo = " ".join([str(c.get("id") or ""),
                     str(c.get("label") or ""),
                     str(c.get("ask_jp") or "")]
                    + [str(k) for k in (c.get("keywords") or [])]
                    ).lower()
    for tema, marcas in _PARSER_TEMAS:
        if any(m in alvo for m in marcas):
            return tema
    return None


def _parser_respostas(url, page_html, criteria):
    """Respostas do parser pra ESTA pagina, na forma da entrega
    e com a coleira aplicada. {} = parser calado nesta pagina."""
    if parser_icones is None or not page_html:
        return {}
    brutas = parser_icones.parse_pagina(url, page_html)
    if not brutas:
        return {}
    squashed = _squash(page_html)
    out = {}
    for r in brutas:
        alvos = [c for c in criteria
                 if _tema_do_criterio(c) == r["tema"]]
        if len(alvos) != 1:
            continue  # tema sem criterio unico neste QUERO: cala
        c = alvos[0]
        if _criterio_fechamento(c) or c["id"] in out:
            continue  # fechamento nunca e do parser (defesa extra)
        partes = [p.strip() for p in r["quote"].split("／")
                  if p.strip()]
        if not partes or not all(_quote_ok(p, squashed)
                                 for p in partes):
            log(f"parser de icones: citacao reprovada na coleira "
                f"({r['portal']}, tema {r['tema']}) — o criterio "
                "volta pro olho")
            continue
        out[c["id"]] = {"criterion": c["id"], "label": c["label"],
                        "verdict": r["verdict"],
                        "quote": r["quote"], "via": "parser-icone",
                        "portal": r["portal"]}
    return out


def _funde_respostas(eye_answers, parser_resp, criteria):
    by_id = {a["criterion"]: a for a in eye_answers}
    return [parser_resp[c["id"]] if c["id"] in parser_resp
            else by_id[c["id"]] for c in criteria
            if c["id"] in parser_resp or c["id"] in by_id]


def _parser_divergencias(want, places, base):
    """Briga parser x olho entre camadas oficiais da mesma
    entrega: registra em base['parser_divergencias'], nunca
    troca veredito. 2+ divergencias do mesmo portal na entrega
    desligam o portal no parser_portais.json."""
    divs = []
    for p in places:
        if p.get("layer") != "oficial":
            continue
        for pa in p["answers"]:
            if pa.get("via") != "parser-icone":
                continue
            for q in places:
                if q is p or q.get("layer") != "oficial":
                    continue
                for a in q["answers"]:
                    if a.get("criterion") != pa["criterion"] \
                            or a.get("via") in ("parser-icone",
                                                "molde-kanto"):
                        continue
                    if a["verdict"] in ("sim", "nao") \
                            and pa["verdict"] in ("sim", "nao") \
                            and a["verdict"] != pa["verdict"]:
                        divs.append({
                            "portal": pa.get("portal"),
                            "criterio": pa["criterion"],
                            "parser_verdict": pa["verdict"],
                            "parser_url": p["url"],
                            "olho_verdict": a["verdict"],
                            "olho_url": q["url"],
                            "olho_quote": a.get("quote") or "",
                        })
    if not divs:
        return
    base["parser_divergencias"] = divs
    base["notes"].append(
        f"Parser de ícones × olho: {len(divs)} divergência(s) "
        "entre camadas nesta entrega — registradas em "
        "'parser_divergencias' pro Jarbas decidir; nenhum "
        "veredito foi trocado por causa delas.")
    if parser_icones is not None:
        from collections import Counter
        for host, n in Counter(d["portal"] for d in divs).items():
            if n >= 2 and parser_icones.desativa_portal(
                    host, f"{n} divergências parser×olho na "
                          f"entrega do QUERO Nº {want.get('number')}"):
                base["notes"].append(
                    f"Auto-desconfiança: o portal {host} foi "
                    "DESLIGADO do parser de ícones por acumular "
                    "divergências — volta só com o portão de "
                    "confiança refeito.")
                log(f"parser de icones: portal {host} DESLIGADO "
                    f"por {n} divergencias nesta entrega")


# --- Molde do portal Kanto (2026-11-30) --------------------------
# Nivel 2 da aceleracao: o molde (molde_kanto.py) generaliza o
# parser de icones — le a FICHA INTEIRA da estacao no portal
# Kanto (todos os pictogramas + tabela de informacoes) e responde
# os criterios cujo significado e IDENTICO ao do olho: presenca
# de onsen (facility5) e pernoite SO com campo RV-park explicito.
# Portao e arquivo PROPRIOS (molde_portais.json / teste_molde.py)
# — o portao do parser nao muda. No Kanto, o molde roda PRIMEIRO
# e subsome o parser de icones; nos outros portais, o parser
# segue sendo o caminho. Preco e fechamento nunca sao do molde.
# Divergencia molde x olho entre camadas vai pra
# base['molde_divergencias'] sem trocar veredito, e 2+ do mesmo
# criterio na entrega desligam SO aquele criterio no molde
# (molde_kanto.desativa_criterio).


def _eh_kanto(url):
    return bool(molde_kanto is not None and url and
                urllib.parse.urlparse(url).netloc.lower()
                == molde_kanto.KANTO_HOST)


def _molde_respostas(url, page_html, criteria):
    """Respostas do molde pra ESTA pagina, na forma da entrega e
    com a MESMA coleira das do parser/olho. {} = molde calado."""
    if molde_kanto is None or not page_html:
        return {}
    brutas = molde_kanto.respostas(url, page_html)
    if not brutas:
        return {}
    squashed = _squash(page_html)
    out = {}
    for r in brutas:
        alvos = [c for c in criteria
                 if _tema_do_criterio(c) == r["tema"]]
        if len(alvos) != 1:
            continue  # tema sem criterio unico neste QUERO: cala
        c = alvos[0]
        if _criterio_fechamento(c) or c["id"] in out:
            continue  # fechamento nunca e do molde (defesa extra)
        partes = [p.strip() for p in r["quote"].split("／")
                  if p.strip()]
        if not partes or not all(_quote_ok(p, squashed)
                                 for p in partes):
            log(f"molde kanto: citacao reprovada na coleira "
                f"({r['portal']}, tema {r['tema']}) — o criterio "
                "volta pro olho")
            continue
        out[c["id"]] = {"criterion": c["id"], "label": c["label"],
                        "verdict": r["verdict"],
                        "quote": r["quote"], "via": "molde-kanto",
                        "portal": r["portal"], "tema": r["tema"]}
    return out


def _molde_divergencias(want, places, base):
    """Briga molde x olho entre camadas oficiais da mesma
    entrega: registra em base['molde_divergencias'], nunca troca
    veredito. 2+ divergencias do mesmo criterio na entrega
    desligam SO aquele criterio em molde_portais.json."""
    divs = []
    for p in places:
        if p.get("layer") != "oficial":
            continue
        for pa in p["answers"]:
            if pa.get("via") != "molde-kanto":
                continue
            for q in places:
                if q is p or q.get("layer") != "oficial":
                    continue
                for a in q["answers"]:
                    if a.get("criterion") != pa["criterion"] \
                            or a.get("via") in ("parser-icone",
                                                "molde-kanto"):
                        continue
                    if a["verdict"] in ("sim", "nao") \
                            and pa["verdict"] in ("sim", "nao") \
                            and a["verdict"] != pa["verdict"]:
                        divs.append({
                            "portal": pa.get("portal"),
                            "criterio": pa["criterion"],
                            "tema": pa.get("tema"),
                            "molde_verdict": pa["verdict"],
                            "molde_url": p["url"],
                            "olho_verdict": a["verdict"],
                            "olho_url": q["url"],
                            "olho_quote": a.get("quote") or "",
                        })
    if not divs:
        return
    base["molde_divergencias"] = divs
    base["notes"].append(
        f"Molde Kanto × olho: {len(divs)} divergência(s) entre "
        "camadas nesta entrega — registradas em "
        "'molde_divergencias' pro Jarbas decidir; nenhum "
        "veredito foi trocado por causa delas.")
    if molde_kanto is not None:
        from collections import Counter
        for (host, tema), n in Counter(
                (d["portal"], d["tema"]) for d in divs).items():
            if n >= 2 and tema and molde_kanto.desativa_criterio(
                    host, tema,
                    f"{n} divergências molde×olho no critério "
                    f"{tema} na entrega do QUERO Nº "
                    f"{want.get('number')}"):
                base["notes"].append(
                    f"Auto-desconfiança: o critério {tema} do "
                    f"molde do portal {host} foi DESLIGADO por "
                    "acumular divergências — volta só com o "
                    "portão de confiança refeito.")
                log(f"molde kanto: criterio {tema} do portal "
                    f"{host} DESLIGADO por {n} divergencias "
                    "nesta entrega")


def _criterios_cobertos(places, criteria):
    """Saida antecipada ENTRE LUGARES (proposta 1 da auditoria,
    aprovada pelo Fabricio 2026-11-30): True quando TODO criterio
    do QUERO ja tem, em algum lugar da camada OFICIAL ja lido,
    resposta com veredito != nao_diz E citacao nao-vazia. So
    entao a cacada para de ler candidatos — antes disso, morte
    no meio continua sendo a entrega parcial de sempre."""
    ids = [c["id"] for c in criteria]
    if not ids:
        return False
    cobertos = set()
    for p in places:
        if p.get("layer") != "oficial":
            continue
        for a in p.get("answers", []):
            if a.get("verdict") != "nao_diz" \
                    and (a.get("quote") or "").strip():
                cobertos.add(a.get("criterion"))
    return all(i in cobertos for i in ids)


def hunt_fact(want):
    """Fact/place hunt: search official pages, read them with the eye,
    verify every quote, deliver per-place verdicts + the library."""
    now = datetime.now(JST).isoformat(timespec="seconds")
    # Pacote B: o numero esta na fila leve? Entao esta cacada e a
    # passada LEVE (max. 2 lugares, sem busca, guardas iguais).
    # Esta na fila profunda com ficha leve anterior? Entao e a
    # SEGUNDA passada: leitura completa, que substitui a leve.
    _numero = want.get("number")
    leve_mode = _numero in _leve_numeros()
    _profundos = _profundos_numeros()
    _eye_ini = _EYE_CALLS[0]
    # Estaciona-e-segue (2026-12-01): orcamento de olho DESTA
    # estacao e os sinais de dificuldade que a classificacao da
    # pilha usa no fim (fetch que falhou, PDF, anexo perseguido).
    _orc = _orcamento_estacao()
    _fetch_falhas = 0
    _pdf_falhas = 0
    _nav_seguida = False
    base = {
        "kind": "fato", "want_number": want.get("number"),
        "want_what": want.get("what"), "swept_at": now,
        "fits": [], "fits_total": 0, "near": [], "near_total": 0,
        "unconfirmed": [], "unconfirmed_total": 0, "examples": [],
        "swept": 0, "rejected": 0, "notes": [], "sources": [],
        "passada": "leve" if leve_mode else "completa",
    }
    if leve_mode:
        log("passada LEVE (Pacote B): so o site proprio + a pagina "
            "do portal, sem busca — guardas e armadilhas iguais")
    prev_file = BASE / f"results-{want.get('number')}.json"
    if prev_file.exists():
        try:
            prev = json.loads(prev_file.read_text(encoding="utf-8"))
            age_h = (datetime.now(JST) - datetime.fromisoformat(
                prev["swept_at"])).total_seconds() / 3600
            # Frescor so vale pra leitura de verdade: entrega com
            # eye_error ou sem nenhum lugar lido NAO e fresca — e
            # falha, e falha se rele (armadilha de 2026-11-29: a
            # cacada nº 2 carimbou as 12 de Gunma como "lidas" sem
            # ler nenhuma, e a nº 3 pularia todas por "frescor").
            if prev.get("kind") == "fato" and prev.get("eye") == "on" \
                    and age_h < 20 and not prev.get("eye_error") \
                    and prev.get("places"):
                # Pacote B: ficha LEVE nao segura a vaga da
                # leitura completa. Se a segunda passada ja foi
                # enfileirada (profundos.json), a guarda NAO pula:
                # cai pra leitura completa, que substitui a leve.
                # Sem o enfileiramento, a leve e a entrega em
                # vigor e volta como esta.
                if prev.get("passada") == "leve" and not leve_mode:
                    if _numero in _profundos:
                        log("ficha leve anterior + segunda passada "
                            "enfileirada — leitura COMPLETA agora "
                            "(a leve nao conta como entregue)")
                    else:
                        log("ficha de passada leve em vigor — a "
                            "leitura completa ainda nao foi "
                            "enfileirada; entrego a leve")
                        return prev
                else:
                    log(f"fact delivery still fresh ({age_h:.1f}h) — "
                        "facts change slowly; skipping the re-read")
                    return prev
        except Exception:
            pass
    if not (GROQ_KEY or GEMINI_KEY):
        base["eye"] = "off"
        base["verdict"] = ["O olho ainda não foi ligado — faltam as "
                           "chaves do olho (Groq/Gemini) no cofre "
                           "do GitHub."]
        base["criteria"], base["places"] = [], []
        base["answered"] = 0
        log("fact hunt skipped: eye off (no eye keys)")
        return base
    base["eye"] = "on"
    try:
        queries, criteria = _plan_for(want)
    except Exception as e:
        log(f"eye plan failed: {type(e).__name__}: {e}")
        base["eye_error"] = _err_detail(e)
        if getattr(e, "code", None) == 429:
            base["quota_abort"] = True  # cota da frota: nao estaciona
            base["verdict"] = ["A cota grátis do olho acabou por hoje — "
                               "ele tenta de novo amanhã."]
        else:
            base["verdict"] = ["O olho piscou na hora de planejar a busca — "
                               "tenta de novo na próxima varredura."]
        base["criteria"], base["places"] = [], []
        base["answered"] = 0
        base["eye_errors"] = dict(EYE_ERRORS)
        return base
    base["criteria"] = [{"id": c["id"], "label": c["label"]} for c in criteria]
    log(f"eye plan: {len(queries)} queries, {len(criteria)} criteria")
    # Armadilha preventiva (3b): a pagina oficial do cadastro
    # morreu (404/410 ou redirect pra dominio estranho)? Sem a
    # ancora do selo, a entrega inteira trava em NAO DIZ no fim.
    site_caido = False
    url_cad = _url_cadastro(want)
    if url_cad:
        site_caido = _site_oficial_caido(url_cad)
        if site_caido:
            base["site_oficial_caido"] = True
            base["notes"].append(
                "A página oficial do cadastro deste lugar não "
                "respondeu (caiu ou trocou de dono) — sem o selo "
                "dela, todos os vereditos desta entrega ficam "
                "NÃO DIZ.")
            log(f"site oficial do cadastro CAIDO: {url_cad} — "
                "vereditos travados em NAO DIZ")
    sem_endereco = 0

    # Armadilha preventiva (1a): gravacao incremental — cada
    # lugar lido se salva NA HORA no results-N.json, marcado
    # 'parcial'. Se o turno cortar no meio (tempo/cota), o que ja
    # foi lido sobrevive (o passo de gravar do workflow roda com
    # if: always); 'parcial' + eye_error='parcial' fazem guarda
    # de frescor, fila e pista expressa tratarem como NAO
    # entregue — a releitura vem inteira no proximo turno.
    def _grava_parcial():
        if not places:
            return
        snap = dict(base)
        snap["places"] = list(places)
        snap["parcial"] = True
        snap["eye_error"] = "parcial"
        snap["answered"] = sum(
            1 for p in places if p.get("layer") == "oficial"
            and any(a["verdict"] != "nao_diz" for a in p["answers"]))
        snap["notes"] = list(base.get("notes", [])) + [
            "ENTREGA PARCIAL: a caça parou no meio deste QUERO — "
            "o que já foi lido está aqui, e o robô relê o QUERO "
            "inteiro no próximo turno."]
        try:
            prev_file.write_text(json.dumps(
                snap, ensure_ascii=False, indent=1),
                encoding="utf-8")
        except Exception:
            pass
    log(f"fact queries: {queries}")

    if leve_mode:
        # Pacote B — candidatos da passada LEVE: SOMENTE (a) o
        # site proprio da estacao (mapa de sites) e (b) a pagina
        # do portal regional (a URL do cadastro). Busca NAO entra;
        # teto de 2 lugares. As guardas sao as do caminho normal.
        skipped = 0
        cands_leve = []
        url_portal = _url_cadastro(want)
        if url_portal:
            cands_leve.append({"url": url_portal,
                               "title": want.get("what") or url_portal})
        if mapa_sites is not None:
            try:
                _mm = re.match(r"道の駅\s*(.+?)\s*\((.+)\)\s*$",
                               want.get("what") or "")
                _site = (mapa_sites.site_da_estacao(
                    _mm.group(1), _mm.group(2), base=str(BASE))
                    if _mm else None)
                if _site and all(c["url"] != _site
                                 for c in cands_leve):
                    cands_leve.insert(
                        0, {"url": _site,
                            "title": want.get("what") or _site})
                    log(f"passada leve: site proprio pelo mapa de "
                        f"sites: {_site}")
            except Exception as e:
                log(f"passada leve: mapa de sites falhou "
                    f"({type(e).__name__}) — sigo so com o portal")
        officials, articles = [], []
        for cand in cands_leve[:2]:
            (officials if candidate_layer(cand) == "oficial"
             else articles).append(cand)
        log(f"passada leve: {len(officials) + len(articles)} "
            f"candidato(s) (site proprio + portal; sem busca)")
        if not officials and not articles:
            # Conserto 2026-12-25: leve sem NENHUM candidato nao
            # pode virar entrega vazia garantida — cai pra busca
            # da passada completa neste mesmo turno.
            log("passada leve sem candidato — caio pra busca "
                "completa (entrega vazia por construcao, nao)")
            base["passada"] = "completa"
            candidates, seen_hosts, skipped = [], set(), 0
            for q in queries:
                for r in web_search(q):
                    host = urllib.parse.urlparse(
                        r["url"]).netloc.lower()
                    if any(a in host for a in AGGREGATOR_HOSTS):
                        skipped += 1
                        continue
                    if any(x in host for x in SOCIAL_HOSTS):
                        skipped += 1
                        continue
                    if host in seen_hosts:
                        continue
                    seen_hosts.add(host)
                    candidates.append(r)
                time.sleep(SLEEP_BETWEEN)
            for cand in candidates:
                (officials if candidate_layer(cand) == "oficial"
                 else articles).append(cand)
            officials, articles = officials[:6], articles[:3]
            log(f"busca de resgate: {len(officials)} oficial + "
                f"{len(articles)} artigo(s)")
    else:
        candidates, seen_hosts, skipped = [], set(), 0
        for q in queries:
            for r in web_search(q):
                host = urllib.parse.urlparse(r["url"]).netloc.lower()
                if any(a in host for a in AGGREGATOR_HOSTS):
                    skipped += 1
                    continue
                if any(s in host for s in SOCIAL_HOSTS):
                    skipped += 1
                    continue
                if host in seen_hosts:
                    continue
                seen_hosts.add(host)
                candidates.append(r)
            time.sleep(SLEEP_BETWEEN)
        officials, articles = [], []
        for cand in candidates:
            (officials if candidate_layer(cand) == "oficial"
             else articles).append(cand)
        officials, articles = officials[:6], articles[:3]
        log(f"fact candidates: {len(officials)} official + "
            f"{len(articles)} article pages "
            f"({skipped} aggregator results skipped)")
        # Mapa de sites oficiais (pacote velocidade A, item 1): se o
        # portal regional ja revelou o site proprio desta estacao, a
        # cacada COMECA por ele — vira o primeiro candidato oficial.
        # A busca continua valendo pros demais candidatos (operadores
        # de RV/onsen que a pagina da estacao nao cita).
        if mapa_sites is not None:
            try:
                _mm = re.match(r"道の駅\s*(.+?)\s*\((.+)\)\s*$",
                               want.get("what") or "")
                _site = (mapa_sites.site_da_estacao(
                    _mm.group(1), _mm.group(2), base=str(BASE))
                    if _mm else None)
                if _site and all(c["url"] != _site for c in officials):
                    officials.insert(0, {"url": _site,
                                         "title": want.get("what")
                                         or _site})
                    officials = officials[:6]
                    log(f"mapa de sites: comeco direto no site da "
                        f"estacao: {_site}")
            except Exception as e:
                log(f"mapa de sites falhou ({type(e).__name__}) — "
                    "cacada segue pela busca")

    places = []
    quota_abort = False   # proposta 3: a estacao abortou por cota
    estacionada = False   # estaciona-e-segue: orcamento estourou
    vision_oficiais = 0   # proposta 2: lugares oficiais ja lidos
    eye_pace()  # free-tier pace before the first read
    if len(_NAV_CACHE) > 400:
        _NAV_CACHE.clear()  # teto simples: estourar so perde
        # a deduplicacao, nunca uma leitura
    nav_cache = _NAV_CACHE
    for cand in officials + articles:
        try:
            if dificeis is not None and dificeis.estourado(
                    _EYE_CALLS[0] - _eye_ini, _orc):
                raise _EstacionaAbort(
                    f"{_EYE_CALLS[0] - _eye_ini} chamadas de olho "
                    f"(orcamento {_orc})")
            page_html = ""
            text = ""
            try:
                page_html = _prefetch_pegar(cand["url"])
                if page_html is None:
                    page_html = fetch(cand["url"])
                else:
                    log(f"prefetch: pagina ja estava em memoria: "
                        f"{cand['url']}")
                text = html_to_text(page_html)
            except Exception as e:
                log(f"fact fetch failed {cand['url']}: {type(e).__name__}")
                _fetch_falhas += 1
                if cand["url"].lower().split("?")[0].endswith(".pdf"):
                    _pdf_falhas += 1
                _rep_bump(urllib.parse.urlparse(
                    cand["url"]).netloc.lower(), "blocked")
            layer = candidate_layer(cand)
            if page_html:
                main_text = extract_main_text(page_html)
                if main_text and ((layer == "artigo"
                                   and len(main_text) >= 800)
                                  or (len(text) < 200
                                      and len(main_text) >= 200)):
                    log(f"fact read via peneira (trafilatura): "
                        f"{cand['url']}")
                    text = main_text
            if len(text) >= 200:
                _rep_bump(urllib.parse.urlparse(
                    cand["url"]).netloc.lower(), "ok")
            if len(text) < 200:
                text = rescue_text(cand["url"], text)
                if len(text) >= 200:
                    page_html = ""  # Jina text: no HTML links to follow
            if len(text) < 200:
                log(f"fact page too short ({len(text)} chars): {cand['url']}")
                _fetch_falhas += 1
                if cand["url"].lower().split("?")[0].endswith(".pdf"):
                    _pdf_falhas += 1
                continue
            nav_text, nav_urls = follow_rule_links(cand["url"], page_html,
                                                   nav_cache)
            if nav_urls:
                _nav_seguida = True
                log(f"fact nav: {cand['url']} -> {nav_urls}")
            full_text = (nav_text + "\n\n" + text) if nav_text else text
            # Parser de icones ANTES do olho: criterio que o
            # portal ja respondeu com pictograma+legenda nao e
            # perguntado ao olho NESTA camada (nas outras, o
            # olho le normal). Sem parser, restantes = tudo e o
            # comportamento e o de sempre.
            parser_resp = {}
            molde_resp = {}
            if layer == "oficial" and page_html:
                # Molde Kanto PRIMEIRO: na pagina do Kanto ele
                # subsome o parser de icones (le a ficha inteira,
                # nao so o icone do onsen). Nos outros portais, o
                # parser segue sendo o caminho de sempre.
                molde_resp = _molde_respostas(
                    cand["url"], page_html, criteria)
                if molde_resp:
                    log(f"molde kanto: {len(molde_resp)} "
                        f"criterio(s) sem o olho em {cand['url']} "
                        f"({', '.join(molde_resp)})")
                if not _eh_kanto(cand["url"]):
                    parser_resp = _parser_respostas(
                        cand["url"], page_html, criteria)
                    if parser_resp:
                        log(f"parser de icones: {len(parser_resp)} "
                            f"criterio(s) sem o olho em {cand['url']} "
                            f"({', '.join(parser_resp)})")
            respostas_portal = dict(parser_resp)
            respostas_portal.update(molde_resp)
            restantes = [c for c in criteria
                         if c["id"] not in respostas_portal]
            if restantes:
                name, answers = eye_read_page(
                    cand["url"], _excerpts(full_text, restantes),
                    restantes)
            else:
                name, answers = "", []
            if respostas_portal:
                answers = _funde_respostas(answers, respostas_portal,
                                           criteria)
            # Freio de visao (proposta 2 da auditoria, aprovada
            # 2026-11-30): a leitura de imagens so roda nos 2
            # PRIMEIROS lugares oficiais da estacao, e nunca num
            # lugar cujo texto ja respondeu quase tudo — medido:
            # 1,46 chamada de visao/estacao pra 0,17 resposta/
            # estacao. As regras da visao NAO mudam (so camada
            # oficial, so promove nao_diz, transcreve + coleira).
            visao_ok = True
            if layer == "oficial":
                vision_oficiais += 1
                _resp = sum(1 for a in answers
                            if a["verdict"] != "nao_diz")
                if vision_oficiais > 2:
                    visao_ok = False
                    log(f"visao: freio — {vision_oficiais}o lugar "
                        "oficial da estacao; imagens so nos 2 "
                        "primeiros")
                elif _resp >= 3 and _resp >= len(criteria) - 1:
                    visao_ok = False
                    log(f"visao: freio — o texto ja respondeu "
                        f"{_resp} de {len(criteria)} criterios "
                        "neste lugar")
            if page_html and layer == "oficial" and visao_ok and any(
                    a["verdict"] == "nao_diz" for a in answers):
                img_answers = eye_read_image(cand["url"], page_html,
                                             criteria)
                if img_answers:
                    by_id = {a["criterion"]: a
                             for a in img_answers}
                    merged = []
                    for a in answers:
                        ia = by_id.get(a["criterion"])
                        if a["verdict"] == "nao_diz" and ia \
                                and ia["verdict"] in ("sim", "nao"):
                            merged.append(ia)
                        else:
                            merged.append(a)
                    answers = merged
            # Segunda leitura da duvida (2026-11-29): pagina
            # grande que respondeu NADA ganha uma segunda chance
            # com o recorte maior — e o rodizio preventivo faz a
            # releitura cair noutro modelo. So camada oficial, so
            # uma vez. E aqui que morava o preco do Kuni: a
            # pagina tinha a tabela; a primeira leitura nao viu.
            if layer == "oficial" and len(full_text) >= 4000 \
                    and restantes and all(
                        a["verdict"] == "nao_diz" for a in answers
                        if a.get("via") not in ("parser-icone",
                                                "molde-kanto")):
                try:
                    name2, answers2 = eye_read_page(
                        cand["url"],
                        _excerpts(full_text, restantes,
                                  budget=11500, sentences=False),
                        restantes)
                    ganhou = [a for a in answers2
                              if a["verdict"] != "nao_diz"]
                    if ganhou:
                        by_id = {a["criterion"]: a for a in answers2}
                        answers = [
                            by_id.get(a["criterion"], a)
                            if a["verdict"] == "nao_diz" else a
                            for a in answers]
                        name = name or name2
                        log(f"segunda leitura rendeu {len(ganhou)} "
                            f"resposta(s): {cand['url']}")
                    eye_pace()
                except EyeQuotaAbort:
                    raise  # proposta 3: aborto de cota nao e
                    # "segunda leitura falhou" — sobe pro loop
                except Exception as e:
                    log(f"segunda leitura falhou {cand['url']}: "
                        f"{type(e).__name__}")
            places.append({
                "layer": candidate_layer(cand),
                "name": name or cand["title"], "url": cand["url"],
                "domain": urllib.parse.urlparse(cand["url"]).netloc,
                "answers": answers, "read_at": now,
                "read_pages": [cand["url"]] + nav_urls,
            })
            log(f"eye read: {name or cand['url']} "
                f"({sum(1 for a in answers if a['verdict'] != 'nao_diz')} answered)")
            # Armadilha preventiva (3a): selo oficial so com o
            # endereco certo — pagina oficial de OUTRO municipio
            # sai da camada oficial na hora da leitura.
            if places[-1]["layer"] == "oficial":
                end = _endereco_de(full_text)
                if end:
                    places[-1]["endereco"] = end
                if not _selo_endereco_ok(want, full_text):
                    places[-1]["layer"] = "fora_do_assunto"
                    sem_endereco += 1
                    log(f"selo oficial: '{places[-1]['name']}' "
                        f"sem o endereco de '{want.get('what')}' "
                        "— fora da camada oficial")
            _grava_parcial()
            # Saida antecipada ENTRE LUGARES (proposta 1 da
            # auditoria, aprovada pelo Fabricio 2026-11-30): com
            # TODOS os criterios respondidos na camada oficial
            # COM citacao, a entrega esta completa — nao busco
            # nem leio mais candidatos desta estacao. O contrato
            # da entrega parcial NAO muda: morte ANTES de
            # completar continua parcial, e a releitura vem
            # inteira no proximo turno.
            if _criterios_cobertos(places, criteria):
                log("saida antecipada: todos os criterios com "
                    "resposta oficial citada — paro de ler "
                    "candidatos desta estacao")
                break
        except _EstacionaAbort as e:
            # Estaciona-e-segue: o orcamento DESTA estacao
            # estourou — a entrega sai PARCIAL (o que ja foi lido
            # fica na biblioteca), a estacao e estacionada com
            # motivo TEMPO na sincronizacao do main, e o turno
            # segue pra proxima estacao.
            log(f"orcamento da estacao estourou ({e}) — "
                "estacionando e seguindo pra proxima")
            base["estacionada"] = {
                "motivo": "TEMPO",
                "nota": f"orcamento de {_orc} chamadas de olho "
                        f"estourou sem completar a leitura"}
            base["parcial"] = True
            if "eye_error" not in base:
                base["eye_error"] = "estacionada: orcamento de olho"
            estacionada = True
            break
        except EyeQuotaAbort as e:
            # Proposta 3 da auditoria: cota fora de combate —
            # aborta a ESTACAO, nao so este candidato. A entrega
            # sai como eye_error com o que ja foi lido (o parcial
            # incremental ja salvou o caminho) e o proximo
            # turno/pista rele a estacao inteira.
            log(f"cota do olho: abortando esta estacao ({e}) — "
                "o proximo turno tenta de novo")
            if "eye_error" not in base:
                base["eye_error"] = _err_detail(e)
            base["quota_abort"] = True
            quota_abort = True
            break
        except Exception as e:
            log(f"eye read failed {cand['url']}: {type(e).__name__}: {e}")
            if "eye_error" not in base:
                base["eye_error"] = _err_detail(e)
        eye_pace()  # free-tier pace between eye calls

    # stage 2 (the mix at work): article-layer pages NAME places -
    # hunt each name's OWN official page and read that instead.
    # Pacote B: na passada leve o stage2 NAO roda — ele nasce de
    # busca, e busca esta fora da passada leve por desenho.
    if leve_mode:
        log("passada leve: stage2 desligado (sem busca)")
    seen_hosts = {urllib.parse.urlparse(p["url"]).netloc.lower()
                  for p in places}
    named = []
    for p in places:
        if p.get("layer") == "artigo" and p["name"] \
                and len(p["name"]) >= 3 \
                and not p["name"].endswith("県"):
            if p["name"] not in named:
                named.append(p["name"])
    for nm in ([] if leve_mode else named[:2]):
        if quota_abort:
            log("stage2 pulado: a estacao foi abortada por cota")
            break
        if dificeis is not None and dificeis.estourado(
                _EYE_CALLS[0] - _eye_ini, _orc):
            log("orcamento da estacao estourou antes do stage2 — "
                "estacionando e seguindo")
            base["estacionada"] = {
                "motivo": "TEMPO",
                "nota": f"orcamento de {_orc} chamadas de olho "
                        f"estourou sem completar a leitura"}
            base["parcial"] = True
            if "eye_error" not in base:
                base["eye_error"] = "estacionada: orcamento de olho"
            estacionada = True
            break
        if _criterios_cobertos(places, criteria):
            log("saida antecipada (stage2): criterios completos "
                "— nao busco a pagina oficial dos demais nomes")
            break
        try:
            hits = web_search(f"{nm} 公式", limit=6)
            for h in hits:
                host = urllib.parse.urlparse(
                    h["url"]).netloc.lower()
                if host in seen_hosts or any(
                        a in host for a in AGGREGATOR_HOSTS):
                    continue
                if candidate_layer(h) != "oficial":
                    continue
                text = _read_url_text(h["url"])
                if len(text) < 200:
                    continue
                name2, answers2 = eye_read_page(
                    h["url"], _excerpts(text, criteria), criteria)
                places.append({
                    "layer": "oficial", "name": name2 or h["title"],
                    "url": h["url"], "domain": host,
                    "answers": answers2, "read_at": now,
                    "read_pages": [h["url"]]})
                if not _selo_endereco_ok(want, text):
                    places[-1]["layer"] = "fora_do_assunto"
                    sem_endereco += 1
                    log(f"selo oficial (stage2): "
                        f"'{places[-1]['name']}' sem o endereco "
                        "do alvo — fora da camada oficial")
                _grava_parcial()
                seen_hosts.add(host)
                log(f"stage2: '{nm}' -> official page {h['url']}")
                eye_pace()
                break
        except EyeQuotaAbort as e:
            # Proposta 3: mesma regra do loop principal — a
            # estacao aborta, a entrega sai como eye_error.
            log(f"cota do olho: abortando esta estacao no "
                f"stage2 ({e})")
            if "eye_error" not in base:
                base["eye_error"] = _err_detail(e)
            base["quota_abort"] = True
            quota_abort = True
            break
        except Exception as e:
            log(f"stage2 failed for '{nm}': {type(e).__name__}")

    # Guarda final da regua de fechamento: pega tambem as respostas
    # que vieram da VISAO (a fusao de imagem acontece depois do
    # eye_read_page e passaria direto sem esta varredura).
    _crit = {c["id"]: c for c in criteria}
    for p in places:
        novas = []
        for a in p["answers"]:
            g = _fechamento_guard(_crit.get(a.get("criterion"), a), a,
                                  p.get("name"))
            b = dict(a)
            b["verdict"] = g["verdict"]
            b["quote"] = g["quote"]
            novas.append(b)
        p["answers"] = novas
    # Filtro de assunto: pagina oficial de OUTRO lugar sai da
    # camada oficial (fica no registro, sem veredito).
    core = _alvo_core(want)
    if core:
        fora = 0
        for p in places:
            if p.get("layer") == "oficial" and not _bate_assunto(
                    p.get("name"), core):
                p["layer"] = "fora_do_assunto"
                fora += 1
                log(f"filtro de assunto: '{p.get('name')}' nao e o "
                    f"alvo '{want.get('what')}' — fora da camada oficial")
        if fora:
            base["notes"].append(
                f"{fora} página(s) sobre OUTRO lugar foram retiradas "
                "da camada oficial: ficam no registro, sem veredito.")

    if sem_endereco:
        base["notes"].append(
            f"{sem_endereco} página(s) oficial(is) de OUTRO "
            "município foram retiradas da camada oficial pelo "
            "endereço: ficam no registro, sem veredito.")

    # Armadilha da contradicao (2026-11-30): veredito x a propria
    # citacao, na camada oficial, ANTES de montar o veredito, as
    # contagens e a biblioteca — a correcao vale pra entrega toda.
    _armadilha_contradicao(want, places, criteria, base)

    # Pacote preventivo (2026-11-30): numero x citacao, bandeira
    # de sazonalidade, citacao-fragmento pro segundo olhar e a
    # trava do site oficial caido — mesma camada, mesmo registro
    # (base['armadilha']).
    _armadilhas_entrega(want, places, criteria, base,
                        site_caido=site_caido)

    # Parser de icones x olho entre camadas: registra a briga
    # (e desliga portal reincidente) sem trocar veredito nenhum.
    _parser_divergencias(want, places, base)

    # Molde Kanto x olho entre camadas: mesmo registro, mesma
    # regra (nunca troca veredito; 2+ do mesmo criterio desligam
    # so aquele criterio do molde).
    _molde_divergencias(want, places, base)

    # Pacote B: a rodada do povo tambem nasce de busca e le
    # lugares alem dos 2 da passada — na leve, nao roda.
    if leve_mode:
        povo_linhas, povo_dados = [], None
    else:
        povo_linhas, povo_dados = _rodada_povo(want, places)
    if povo_dados:
        base["povo"] = povo_dados

    # B5: guarda de nome-lixo NA GRAVACAO — nome-lixo nao entra
    # na entrega nem na biblioteca; fica quarentenado (contado +
    # listado) em base['places_quarentena'].
    places = _filtrar_places_lixo(places, base)

    off_places = [p for p in places if p.get("layer") == "oficial"]
    answered_places = [p for p in off_places
                       if any(a["verdict"] != "nao_diz" for a in p["answers"])]
    full = [p for p in off_places
            if all(a["verdict"] == "sim" for a in p["answers"])]
    base["places"] = places
    base["answered"] = len(answered_places)
    base["fits_total"] = len(answered_places)
    base["swept"] = len(places)
    base["sources"] = [{"name": "Páginas oficiais (olho)",
                        "status": "ok", "found": len(off_places)}]
    art_places = [p for p in places if p.get("layer") == "artigo"]
    if art_places:
        base["sources"].append(
            {"name": "Artigos/blogs (contexto, sem selo)",
             "status": "ok", "found": len(art_places)})
        base["notes"].append(
            f"{len(art_places)} artigo(s)/blog(s) lidos como CONTEXTO "
            "(sem selo): ajudam a achar lugares e contam o clima, mas "
            "nunca mudam o veredito — quem manda é a página oficial.")
    if skipped:
        base["notes"].append(
            f"{skipped} resultado(s) de agregadores (reservas/guias) foram "
            "ignorados — o olho lê a página oficial do lugar.")
    if any(a.get("via") == "imagem" for p in places
           for a in p["answers"]):
        base["notes"].append(
            "Parte das respostas foi VISTA EM IMAGENS da página "
            "oficial (tabela fotografada): o olho transcreveu a "
            "imagem e citou a transcrição — vale menos que citação "
            "de texto, e fica marcado como (imagem) nas fichas.")
    if any(a.get("via") == "parser-icone" for p in places
           for a in p["answers"]):
        base["notes"].append(
            "Parte das respostas veio dos PICTOGRAMAS do portal "
            "oficial (parser de ícones, sem gastar o olho): a "
            "citação é a legenda do portal + a marca da estação, "
            "e a resposta fica marcada como (parser-icone) nas "
            "fichas. Preço e fechamento nunca vêm do parser.")
    if any(a.get("via") == "molde-kanto" for p in places
           for a in p["answers"]):
        base["notes"].append(
            "Parte das respostas veio do MOLDE do portal Kanto "
            "(ficha estruturada da estação, sem gastar o olho): a "
            "citação é a legenda do portal + a marca da estação, "
            "e a resposta fica marcada como (molde-kanto) nas "
            "fichas. Preço e fechamento nunca vêm do molde.")
    if leve_mode:
        base["notes"].append(
            "PASSADA LEVE (Pacote B): li no máximo 2 páginas — o "
            "site próprio da estação e a página dela no portal "
            "regional, sem busca. O que essas páginas não "
            "responderam ficou NÃO DIZ; a leitura completa vem "
            "numa segunda passada.")
    base["notes"].append(
        "Cada veredito só vale com o trecho da página ao lado — sem "
        "trecho, o Karutaro marca NÃO DIZ. Leitura de " +
        datetime.now(JST).strftime("%d/%m/%Y") + ".")
    vlabel = {"sim": "PODE", "nao": "NÃO PODE", "nao_diz": "NÃO DIZ"}
    verdict = []
    if full:
        verdict.append(f"Achei: 【{full[0]['name']}】 responde SIM pra tudo "
                       "que você perguntou.")
    elif answered_places:
        n, m = len(off_places), len(answered_places)
        verdict.append(f"Li {n} página{'s' if n != 1 else ''} "
                       f"oficia{'is' if n != 1 else 'l'} — {m} "
                       f"respondeu às suas perguntas." if m == 1 else
                       f"Li {n} páginas oficiais — {m} responderam às "
                       "suas perguntas.")
    else:
        verdict.append(f"Li {len(off_places)} páginas oficiais e nenhuma "
                       "respondeu às suas perguntas — sigo vigiando.")
    for p in answered_places[:3]:
        parts = " · ".join(f"{a['label'].replace('?', '')}: {vlabel[a['verdict']]}"
                           for a in p["answers"])
        verdict.append(f"【{p['name']}】 {parts}")
    art_hits = [p for p in art_places
                if any(a["verdict"] != "nao_diz" for a in p["answers"])]
    for p in art_hits[:3]:
        parts = " · ".join(f"{a['label'].replace('?', '')}: {vlabel[a['verdict']]}"
                           for a in p["answers"])
        verdict.append(f"Contexto (sem selo): 【{p['name']}】 {parts} — "
                       "dito por artigo/blog; a página oficial não "
                       "confirmou.")
    verdict.extend(povo_linhas)
    base["verdict"] = verdict
    if full:
        base["shout"] = [
            f"QUERO Nº {want.get('number')}: "
            f"【{full[0]['name']}】 responde SIM pra tudo - "
            f"{full[0]['url']}"]

    # the library: every place read stays on record, date-stamped
    try:
        facts = []
        if FACTS_FILE.exists():
            facts = json.loads(FACTS_FILE.read_text(encoding="utf-8"))
        # Dedupe canonico (armadilha preventiva 7): o mesmo
        # lugar lido por URLs diferentes vira UM registro so —
        # chave nome normalizado + municipio, leitura mais
        # recente vence.
        novos = [{"name": p["name"], "url": p["url"],
                  "answers": p["answers"],
                  "read_at": p["read_at"],
                  "layer": p.get("layer", "oficial"),
                  "criteria": criteria,
                  "want_number": want.get("number"),
                  "passada": base["passada"],
                  "muni": _local_do_want(want)[1]}
                 for p in places]
        FACTS_FILE.write_text(json.dumps(
            _fatos_mesclar(facts, novos),
            ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception as e:
        log(f"facts library write failed: {type(e).__name__}")
    base["eye_errors"] = dict(EYE_ERRORS)
    base["eye_calls"] = _EYE_CALLS[0] - _eye_ini
    # Estaciona-e-segue: os sinais de dificuldade desta leitura,
    # pra classificacao da pilha na sincronizacao do main.
    base["sinais_dificeis"] = {
        "fetch_falhas": _fetch_falhas, "pdf_falhas": _pdf_falhas,
        "nav_seguida": _nav_seguida}
    log(f"fact delivery ready: {len(places)} places read, "
        f"{len(answered_places)} answered, {len(full)} full matches, "
        f"{base['eye_calls']} eye calls, passada {base['passada']}")
    return base


# ---------------- exclusao da (re)caca por decisao ----------------
# QUEROs fora da (re)caça por decisão registrada em
# dados/exclusoes.json (chave "quereres": lista de {numero,
# querer, motivo, data}) — o mesmo espírito das aposentadorias
# de lugares do dataset: exclusão explícita, reversível
# (apagar a entrada devolve o QUERO à caça) e com motivo.
# Arquivo ausente/ilegível = nenhuma exclusão: a caça segue
# completa, como sempre seguiu.
EXCLUSOES_FILE = BASE / "dados" / "exclusoes.json"


def _exclusoes_recaca():
    """{numero: registro} dos QUEROs fora da (re)caça."""
    try:
        bruto = json.loads(EXCLUSOES_FILE.read_text(
            encoding="utf-8"))
    except Exception:
        return {}
    if not isinstance(bruto, dict):
        return {}
    out = {}
    for e in bruto.get("quereres", []):
        if isinstance(e, dict) and isinstance(
                e.get("numero"), int):
            out[e["numero"]] = e
    return out


def _recaca_excluido(numero):
    """O registro de exclusão do QUERO, ou None se ele caça."""
    return _exclusoes_recaca().get(numero)


def _fila_da_caca(wants):
    """A fila do turno: QUEROs ativos com 'what', MENOS os fora
    da (re)caça por decisão registrada — cada pulo é logado
    com o motivo, pra trilha ficar no hunter.log."""
    excl = _exclusoes_recaca()
    fila = []
    for w in wants:
        if not (w.get("active") and w.get("what")):
            continue
        reg = excl.get(w.get("number"))
        if reg:
            log(f"QUERO Nº {w.get('number')}: PULADO — fora da "
                f"(re)caça por decisão registrada "
                f"({reg.get('data', '?')}): "
                f"{reg.get('motivo', '')}")
            continue
        fila.append(w)
    return fila


def _nunca_lidos_na_fila(wants):
    """Quantos QUEROs de fato da fila ainda NUNCA foram lidos
    (na fila leve, sem entrega, ou entrega vazia/com erro).
    Enquanto houver um, a cota do olho é dele: revisita da
    memória viva e releitura por idade PAUSAM (2026-12-23 —
    estações paradas em 835 com província zerada esperando e o
    olho gasto relendo o que já tinha ficha)."""
    leve = set(_leve_numeros())
    conta = 0
    for w in _fila_da_caca(wants):
        if w.get("kind") != "fato":
            continue
        if w.get("number") in leve:
            conta += 1
            continue
        pf = BASE / f"results-{w.get('number')}.json"
        prev = None
        if pf.exists():
            try:
                prev = json.loads(pf.read_text(encoding="utf-8"))
            except Exception:
                prev = None
        if not prev or prev.get("eye_error") \
                or not prev.get("places"):
            conta += 1
    return conta


def main():
    import hashlib
    # Limite macio do turno (auditoria de velocidade 2026-11-30):
    # o workflow mata o processo aos 40 min de job — medido no
    # run 46351392014: passo da cacada cancelado aos 39,5 min, no
    # MEIO de uma estacao; a estacao interrompida vira 'parcial'
    # e e RELIDA INTEIRA no turno seguinte (o olho paga tudo de
    # novo), e quadro/releitura/saude nem rodam. Parando de abrir
    # QUERO novo aos 35 min, a estacao da vez termina, o turno
    # fecha limpo e nada se repaga. So vale pro main() — as pistas
    # expressas tem teto proprio de poucos QUEROs.
    proc_start = datetime.now(JST)
    SOFT_LIMIT_S = 35 * 60
    _h = hashlib.sha256(JINA_KEY.encode()).hexdigest()[:8] if JINA_KEY else "-"
    log(f"jina: chave {'presente' if JINA_KEY else 'AUSENTE'} "
        f"({len(JINA_KEY)} caracteres, impressão digital {_h}, "
        f"começa com jina_: {JINA_KEY.startswith('jina_')})")
    wants = []
    if WANTS_FILE.exists():
        wants = json.loads(WANTS_FILE.read_text(encoding="utf-8"))
    elif WANT_FILE.exists():
        wants = [json.loads(WANT_FILE.read_text(encoding="utf-8"))]
    # Limpeza do quadro (2026-12-14, aprovada pelo Fabricio):
    # a regua de quadro.py roda no comeco de TODO turno — teste da
    # frota arquivado com selo, produto de pessoa expira em 14
    # dias pra aba Encerradas, duplicatas da fila consolidadas
    # com contador, fila de estacoes no bastidor. Era a ausencia
    # disto que mantinha o QUERO Nº 2 (teste de 24/11) cacando
    # havia 19 dias: active nunca desligava e o eye_error da
    # entrega estacionada o punha na frente da fila todo turno.
    if quadro is not None:
        try:
            _mudancas = quadro.aplicar(wants)
            for _m in _mudancas:
                log(f"quadro: {_m}")
            if _mudancas:
                WANTS_FILE.write_text(
                    json.dumps(wants, ensure_ascii=False, indent=1),
                    encoding="utf-8")
        except Exception as e:
            log(f"quadro: limpeza falhou ({type(e).__name__}) "
                "— a cacada segue no modo de sempre")
    _heartbeat()
    _ETAPA["nome"] = "revisita (memoria viva)"
    # Nunca-lida primeiro (2026-12-23): com estação nunca lida na
    # fila, revisita e releitura por idade pausam — a cota do
    # olho do turno é reservada pra quem ainda não tem ficha.
    _nunca_lidos = _nunca_lidos_na_fila(wants)
    if _nunca_lidos:
        log(f"nunca-lidas na fila: {_nunca_lidos} — revisita e "
            f"releitura por idade pausadas neste turno (cota do "
            f"olho reservada pra primeira leitura)")
    if os.environ.get("DIFICEIS_REFAZ"):
        # Passada de refazer = SO a pilha: sem revisita da
        # memoria viva (a cota do turno e das dificeis).
        log("passada de REFAZER: revisita da memoria viva "
            "desligada — o turno e so da pilha")
        changes = []
    elif _nunca_lidos:
        changes = []
    else:
        changes = revisit_facts()
    shouts = []
    for c in changes:
        shouts.append(
            f"MUDOU: 【{c['name']}】 " + " · ".join(
                f"{d['label']}: {d['from']}->{d['to']}"
                for d in c["diffs"]) + f" - {c['url']}")
    active = _fila_da_caca(wants)
    if not active:
        log("no active wants — robot idle")
        _shout(shouts)
        _turno_ok()
        return 0
    # Prioridade de fila (2026-11-29): fato NUNCA lido (ou cuja
    # ultima entrega falhou) vai PRIMEIRO — e a onda da vez; fato
    # vencido ja lido vai depois dos demais; fato fresco vai por
    # ultimo (ele se resolve num instante, pela guarda de frescor).
    # Sem isso, os trabalhos velhos da casa gastavam as lentes
    # antes da vez da onda (Gunma, cacada nº 2: zero leituras).
    # Pacote B (2026-11-30): quem esta na fila LEVE vai antes de
    # todos (e barato); ficha leve com a segunda passada ja
    # enfileirada (profundos.json) tem prioridade de nunca-lido;
    # ficha leve ainda sem segunda passada vai pro fim (a guarda
    # de frescor devolve a leve num instante).
    _leve_set = set(_leve_numeros())
    _prof_set = set(_profundos_numeros())

    def _fila_key(w):
        if w.get("kind") != "fato":
            return 1
        pf = BASE / f"results-{w.get('number')}.json"
        prev = None
        if pf.exists():
            try:
                prev = json.loads(pf.read_text(encoding="utf-8"))
            except Exception:
                prev = None
        if not prev or prev.get("eye_error") or not prev.get("places"):
            return 0
        if prev.get("passada") == "leve":
            return 0 if w.get("number") in _prof_set else 3
        try:
            age_h = (datetime.now(JST) - datetime.fromisoformat(
                prev["swept_at"])).total_seconds() / 3600
        except Exception:
            return 0
        return 3 if age_h < 20 else 2
    active = sorted(active, key=lambda w: (
        0 if w.get("number") in _leve_set else 1, _fila_key(w)))
    # Passada de REFAZER (estaciona-e-segue): com DIFICEIS_REFAZ=1
    # o turno processa SO a pilha das dificeis, na ordem dela, com
    # o orcamento maior (ver _orcamento_estacao). O livro de
    # licoes entra pelo caminho de sempre (o olho le as ativas).
    if os.environ.get("DIFICEIS_REFAZ") and dificeis is not None:
        _pilha = dificeis.carregar(BASE)
        _antes = len(active)
        active = dificeis.fila_refazer(_pilha, active)
        log(f"passada de REFAZER: pilha com "
            f"{len(_pilha.get('itens', []))} estacao(oes); "
            f"{len(active)} casam com QUEROs ativos (de {_antes}) — "
            "orcamento maior por estacao")
    log("fila desta rodada: " + ", ".join(
        f"Nº{w.get('number')}[{_fila_key(w)}]" for w in active))
    board_want, board_results = None, None
    fato_tent, fato_fal = 0, 0
    vazias_seguidas = 0
    # Conta do turno (estaciona-e-segue): o Fabricio ve quantas
    # leituras fecharam, quantas fecharam em NAO DIZ e quantas
    # estacionaram, por motivo.
    conta_ok, conta_naodiz, conta_estac = 0, 0, 0
    conta_motivos = {}
    # B32 (integracao): aborto por cota do turno — alimenta o
    # abortado/motivo_aborto do livro-razao no fim do turno.
    turno_abortado, motivo_aborto = False, ""
    run_start = datetime.now(JST)
    processados = 0
    for _i, want in enumerate(active):
        if processados and (datetime.now(JST) - proc_start
                            ).total_seconds() > SOFT_LIMIT_S:
            log(f"turno: limite macio de {SOFT_LIMIT_S // 60} min "
                f"— paro de abrir QUERO novo e fecho o turno "
                f"({len(active) - processados} ficam pra proxima)")
            break
        processados += 1
        log(f"=== QUERO Nº {want.get('number')}: {want.get('what')} ===")
        _ETAPA["nome"] = f"QUERO Nº {want.get('number')}"
        # Prefetch (item 4b): enquanto este QUERO e cacado, a
        # pagina inicial do PROXIMO fato ja vai sendo buscada.
        if _i + 1 < len(active) \
                and active[_i + 1].get("kind") == "fato":
            _prefetch_disparar(active[_i + 1])
        kind = want.get("kind")
        # Um QUERO quebrado NAO mata a rodada (2026-11-29): sem
        # esta rede, uma excecao num want derrubava a fila inteira
        # e — com o passo de gravar dependente do sucesso — a
        # entrega de TODOS os wants ja lidos se perdia.
        try:
            if kind == "fato":
                results = hunt_fact(want)
            elif kind == "prazo":
                results = hunt_deadline(want)
            elif kind == "vigia":
                results = hunt_watch(want)
            else:
                results = hunt(want)
        except Exception as e:
            log(f"QUERO Nº {want.get('number')}: FALHOU "
                f"({type(e).__name__}: {str(e)[:140]}) "
                "— a fila continua")
            results = {
                "kind": kind or "?", "want_number": want.get("number"),
                "want_what": want.get("what"),
                "swept_at": datetime.now(JST).isoformat(
                    timespec="seconds"),
                "eye_error": True,
                "error": f"{type(e).__name__}: {str(e)[:200]}",
                "places": [], "fits": [], "fits_total": 0}
        if kind == "fato":
            fato_tent += 1
            if not results.get("places"):
                fato_fal += 1
                vazias_seguidas += 1
            else:
                vazias_seguidas = 0
        if results.get("shout"):
            shouts.extend(results["shout"])
        elif results.get("fits_total"):
            shouts.append(
                f"QUERO Nº {want.get('number')} "
                f"({want.get('what')}): {results['fits_total']} "
                "fit(s) na entrega de agora")
        _grava_entrega(want, results)
        if vazias_seguidas >= 8:
            # Disjuntor 2026-12-25: 8 entregas vazias seguidas =
            # olho/cota/rede fora do ar. Para o turno declarado
            # em vez de estacionar centenas de estacoes e queimar
            # espera/cota a cada 30 min (loop das 15 falhas).
            log("disjuntor: 8 entregas de fato vazias seguidas "
                "— turno encerrado degradado declarado; o "
                "restante da fila fica pro proximo turno")
            turno_abortado = True
            motivo_aborto = motivo_aborto or (
                "disjuntor: 8 entregas vazias seguidas "
                "(olho/cota/rede)")
            break
        # Pacote B: entrega boa paga a divida das filas leve e
        # profunda (o numero sai da fila); entrega vazia/com erro
        # nao paga — fica pra proxima passada.
        _baixa_filas_apos_entrega(want, results)
        # Estaciona-e-segue: sincroniza a pilha e soma a conta.
        _dificeis_sync(want, results)
        if results.get("quota_abort"):
            turno_abortado = True
            motivo_aborto = motivo_aborto or (
                "cota do olho esgotada (QUERO Nº "
                f"{want.get('number')})")
        if kind == "fato":
            if results.get("estacionada"):
                conta_estac += 1
                _m = (results["estacionada"] or {}).get(
                    "motivo", "OUTRO")
                conta_motivos[_m] = conta_motivos.get(_m, 0) + 1
            elif results.get("places") and not results.get(
                    "eye_error") and not results.get("parcial"):
                conta_ok += 1
                if not results.get("answered"):
                    conta_naodiz += 1
        # O quadro mostra a ENTREGA NOVA mais recente — nao o ultimo
        # da fila. Um fato "fresco" so ecoa a entrega velha (swept_at
        # antigo) e enterrava a entrega nova de produto da mesma
        # rodada (bug visto 2026-11-30: a entrega do QUERO 115 nao
        # aparecia; o quadro ficou no 112 de 29/11).
        # Vitrine publica so mostra pedido de PESSOA (limpeza do
        # quadro, 2026-12-14): entrega da fila de estacoes e do
        # bastidor e nao toma a vitrine, por mais nova que seja.
        _vitrine = quadro is None or quadro.eh_vitrine(want)
        if _vitrine and not results.get("eye_error"):
            try:
                sw = datetime.fromisoformat(results.get("swept_at", ""))
                if sw >= run_start - timedelta(minutes=5) and (
                        board_results is None or sw >= datetime.fromisoformat(
                            board_results.get("swept_at", ""))):
                    board_want, board_results = want, results
            except Exception:
                pass
    # Conta do turno no livro-razao das dificeis (a conta que o
    # Fabricio ve) + a linha de resumo no log da corrida.
    # B32 (integracao): registrar_turno_sempre INCONDICIONAL —
    # a condicao antiga (so gravar se alguma conta > 0) escondia
    # os turnos 100% falhos/abortados por cota do livro-razao.
    # B14 (integracao): pilha + wants vao junto, pra reconciliacao
    # (acionaveis x orfas) aparecer na linha do turno.
    if dificeis is not None:
        try:
            _pilha_agora = dificeis.carregar(BASE)
            _resumo_turno = {
                "lidas_ok": conta_ok,
                "nao_diz_concluidas": conta_naodiz,
                "concluidas_todas_nao_diz": conta_naodiz,
                "estacionadas": conta_estac,
                "estacionadas_por_motivo": conta_motivos,
                "pilha_total": len(_pilha_agora.get("itens", [])),
                "pilha_por_motivo": dificeis.por_motivo(_pilha_agora),
                "refaz": bool(os.environ.get("DIFICEIS_REFAZ")),
            }
            if turno_abortado:
                _resumo_turno["abortado"] = True
                _resumo_turno["motivo_aborto"] = motivo_aborto
            dificeis.registrar_turno_sempre(
                BASE, _resumo_turno,
                pilha=_pilha_agora, wants=active)
            _mot_txt = ", ".join(
                "%s: %s" % (k, v)
                for k, v in sorted(conta_motivos.items()))
            log(f"CONTA DO TURNO (estacoes): {conta_ok} lidas OK · "
                f"{conta_naodiz} NAO DIZ concluidas · "
                f"{conta_estac} estacionadas "
                f"({_mot_txt or 'nenhum motivo'})"
                f" · pilha agora com "
                f"{len(_pilha_agora.get('itens', []))}")
        except Exception as e:
            log(f"dificeis: conta do turno falhou "
                f"({type(e).__name__}) — a cacada segue")
    # Fila de releitura por idade (armadilha preventiva 6): os
    # fatos mais velhos primeiro, DEPOIS dos QUEROs da fila.
    _ETAPA["nome"] = "releitura por idade"
    if os.environ.get("DIFICEIS_REFAZ"):
        log("passada de REFAZER: releitura por idade desligada "
            "— o turno e so da pilha")
    elif _nunca_lidos_na_fila(wants):
        log("releitura por idade pausada: ainda ha estacao "
            "nunca lida na fila (cota reservada pra ela)")
    elif (datetime.now(JST) - proc_start).total_seconds() > SOFT_LIMIT_S:
        log("turno: limite macio — releitura por idade fica pro "
            "proximo turno")
    else:
        try:
            _releitura_idade(wants, {w.get("number") for w in active},
                             shouts)
        except Exception as e:
            log(f"releitura por idade falhou: {type(e).__name__}")
    _ETAPA["nome"] = "quadro"
    if board_want is None:
        # Nada novo de pessoa nesta rodada: mantem a vitrine
        # anterior SE ela ainda for pedido de pessoa ativo — a
        # vitrine velha de estacao (bastidor) nao volta.
        try:
            _prev_board = json.loads(BOARD_FILE.read_text(encoding="utf-8"))
            _prev_want = _prev_board.get("want") or {}
            _atual = next((w for w in wants
                           if w.get("number") == _prev_want.get("number")),
                          None)
            if _atual is not None and (quadro is None
                                       or quadro.eh_vitrine(_atual)):
                board_want = _atual
                board_results = _prev_board.get("results")
        except Exception:
            pass
    if board_want is None and quadro is not None:
        # Vitrine vazia: a entrega de pessoa ativa mais recente
        # que ja existe em results-N.json assume (sem inventar).
        _melhor = None
        for w in wants:
            if not quadro.eh_vitrine(w):
                continue
            pf = BASE / f"results-{w.get('number')}.json"
            if not pf.exists():
                continue
            try:
                _res = json.loads(pf.read_text(encoding="utf-8"))
                _sw = datetime.fromisoformat(_res.get("swept_at", ""))
            except Exception:
                continue
            if _melhor is None or _sw >= _melhor[0]:
                _melhor = (_sw, w, _res)
        if _melhor is not None:
            board_want, board_results = _melhor[1], _melhor[2]
    if quadro is not None:
        board = quadro.board_publico(board_want, board_results,
                                     wants, changes)
    else:
        board = {"want": None, "results": board_results,
                 "changes": changes}
    _shout(shouts)
    BOARD_FILE.write_text(json.dumps(board, ensure_ascii=False, indent=1),
                          encoding="utf-8")
    log("board updated for QUERO Nº "
        f"{(board_want or {}).get('number')} (vitrine: so pessoa)")
    # Alarme de doenca (armadilha preventiva 9): rodada em que
    # TODA entrega de fato veio vazia/com erro = turno falho.
    # Conserto 2026-12-25: turno com 0 lidas OK tambem e falho,
    # mesmo se uma entrega trouxe lugares e estacionou (o turno
    # 769 zerou o contador com 0 OK — saude nao pode mentir).
    if fato_tent and conta_ok == 0:
        _turno_falhou("entregas de fato",
                      f"nenhuma leitura OK no turno "
                      f"({fato_fal}/{fato_tent} entregas vazias; "
                      "olho/cota/rede)")
    else:
        _turno_ok()
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    try:
        _rc = main()
    except Exception as e:
        # Alarme de doenca (armadilha preventiva 9): _ETAPA diz
        # onde o turno quebrou; o raise preserva o traceback
        # e o codigo de saida.
        _turno_falhou(_ETAPA["nome"],
                      f"{type(e).__name__}: {str(e)[:160]}")
        raise
    sys.exit(_rc)
