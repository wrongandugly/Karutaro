#!/usr/bin/env python3
"""Executor do construtor-robô da frota Karutaro.

Lê uma RECEITA (construtor/receitas/<id>.md: bloco ```json com a
spec + texto livre de instruções) e executa a obra-padrão da
classe pedida, sozinho, na cota gratuita (Actions + olhos da
rotação da frota). A doutrina é a da casa:

- VERDE (todos os portões passaram e o pronto_quando foi
  atingido) -> grava a entrega no caminho declarado + o
  relatório da obra em construtor/relatorios/.
- VERMELHO ou DÚVIDA -> NÃO grava entrega nenhuma; grava só o
  relatório com o motivo e para. Dúvida sobe pro Jarbas, nunca
  vira chute (a mesma regra dos leitores e do colhedor).

Olhos: reusa o transporte de texto da avaliação
(avaliacao/provedores.py — MESMOS endpoints, MESMAS variáveis
de ambiente: GROQ_API_KEY, GEMINI_API_KEY, OPENROUTER_API_KEY,
CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID; nenhuma chave
nova, nenhum segredo em código). Os candidatos espelham
avaliacao/executor.py (CANDIDATOS/PAUSAS), na ordem da casa:
Groq -> Gemini -> OpenRouter -> Cloudflare. Um modelo por vez:
o primeiro que responde ao smoke executa a obra; se ele cair
(Limite/Indisponivel/ErroProvedor), o próximo assume e a troca
fica registrada no relatório — cada extração é independente.

Busca: reusa a camada educada da sala de análise
(analise/motor/busca.py — >=4 s/host, cache por corrida, Jina
quando a página é bloqueada/JS). O robots.txt é lido por fetch
direto (arquivo pequeno, sem renderização), com a mesma
educação.

Uso:
  python3 -m construtor.executor --pendentes
  python3 -m construtor.executor --receita construtor/receitas/<id>.md
  python3 -m construtor.executor --listar-entregas
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent  # raiz do repo
sys.path.insert(0, str(RAIZ))

JST = timezone(timedelta(hours=9))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
INTERVALO = float(os.environ.get("CONSTRUTOR_INTERVALO_SEG", "4"))

# Espelho declarado de avaliacao/executor.py (CANDIDATOS/PAUSAS):
# os mesmos modelos gratuitos, na mesma ordem da casa.
CANDIDATOS = {
    "groq": ["openai/gpt-oss-120b", "qwen/qwen3.8-27b",
             "openai/gpt-oss-20b"],
    "gemini": ["gemini-3.1-flash-lite", "gemini-2.5-flash-lite",
               "gemini-3.8-flash"],
    "openrouter": ["nvidia/nemotron-3-ultra-550b-a55b:free"],
    "cloudflare": ["@cf/meta/llama-4-scout-17b-16e-instruct"],
}
PAUSAS = {"groq": 2.5, "gemini": 4.0, "openrouter": 6.0,
          "cloudflare": 2.0}

CLASSES = ("fila-semente",)

# Domínios que nunca são o "site oficial" de uma casa (portais,
# redes sociais, mapas) — se o âncora 公式 apontar pra um deles,
# é como se não houvesse URL oficial confirmada.
DOMINIOS_NAO_OFICIAIS = (
    "facebook.com", "instagram.com", "twitter.com", "x.com",
    "youtube.com", "jalan.net", "rakuten.co.jp", "nifty.com",
    "tripadvisor", "google.", "goo.gl", "linktr.ee",
)

SLUG_PREF = {"富山県": "toyama", "石川県": "ishikawa",
             "長野県": "nagano", "新潟県": "niigata"}


class Parado(Exception):
    """Vermelho ou dúvida: para sem publicar entrega."""


def agora():
    return datetime.now(JST).isoformat(timespec="seconds")


def hoje():
    return datetime.now(JST).strftime("%Y-%m-%d")


# ----------------------------------------------------------------
# Receita: parse e validação (offline, determinístico)
# ----------------------------------------------------------------

def parse_receita(texto):
    """Extrai (spec, instrucoes) de uma receita .md.

    A spec é o PRIMEIRO bloco ```json do arquivo; o resto do
    texto são as instruções livres. Levanta Parado se não houver
    bloco JSON legível."""
    m = re.search(r"```json\s*\n(.*?)```", texto, re.S)
    if not m:
        raise Parado("receita sem bloco ```json de spec")
    try:
        spec = json.loads(m.group(1))
    except ValueError as e:
        raise Parado(f"spec JSON ilegível: {e}")
    if not isinstance(spec, dict):
        raise Parado("spec não é um objeto JSON")
    instrucoes = (texto[:m.start()] + texto[m.end():]).strip()
    return spec, instrucoes


def valida_receita(spec):
    """Lista de problemas da spec (vazia = receita válida)."""
    problemas = []
    for campo in ("id", "classe", "titulo", "objetivo", "fontes",
                  "saida", "limites", "pronto_quando"):
        if campo not in spec:
            problemas.append(f"campo obrigatório ausente: {campo}")
    if problemas:
        return problemas
    if not re.fullmatch(r"[a-z0-9][a-z0-9\-]*", str(spec["id"])):
        problemas.append(f"id inválido: {spec['id']!r}")
    if spec["classe"] not in CLASSES:
        problemas.append(
            f"classe desconhecida: {spec['classe']!r} "
            f"(o piloto sabe: {', '.join(CLASSES)})")
    fontes = spec["fontes"]
    if not isinstance(fontes, list) or not fontes:
        problemas.append("fontes: lista vazia ou ausente")
    else:
        for i, f in enumerate(fontes):
            if not isinstance(f, dict):
                problemas.append(f"fontes[{i}]: não é objeto")
                continue
            for campo in ("nome", "prefeitura", "entradas",
                          "padrao_detalhe"):
                if campo not in f:
                    problemas.append(f"fontes[{i}]: sem {campo}")
            for u in f.get("entradas", []):
                if not str(u).startswith("https://"):
                    problemas.append(f"fontes[{i}]: entrada não-https: {u}")
            try:
                re.compile(f.get("padrao_detalhe", ""))
            except re.error as e:
                problemas.append(f"fontes[{i}]: padrao_detalhe inválido: {e}")
    lim = spec["limites"]
    if not isinstance(lim, dict):
        problemas.append("limites: não é objeto")
    else:
        for campo in ("max_chamadas_olho", "max_paginas",
                      "max_candidatos", "tempo_max_seg"):
            v = lim.get(campo)
            if not isinstance(v, int) or v <= 0:
                problemas.append(f"limites.{campo}: inteiro positivo "
                                 f"obrigatório (veio {v!r})")
    saida = str(spec["saida"])
    if saida.startswith("/") or ".." in Path(saida).parts:
        problemas.append(f"saida fora do repo: {saida!r}")
    for campo in ("minimo_confirmados", "minimo_por_fonte"):
        if campo in spec:
            v = spec[campo]
            if not isinstance(v, int) or v < 0:
                problemas.append(f"{campo}: inteiro >= 0 esperado "
                                 f"(veio {v!r})")
    return problemas


# ----------------------------------------------------------------
# Fetch: robots (direto, educado) e páginas (camada da casa)
# ----------------------------------------------------------------

_ULTIMO = {}


def _educado(host):
    t = time.time()
    espera = INTERVALO - (t - _ULTIMO.get(host, 0))
    if espera > 0:
        time.sleep(espera)
    _ULTIMO[host] = time.time()


def fetch_direto(url, timeout=30):
    """GET simples (robots.txt). Devolve (status, texto);
    status None em erro de rede."""
    host = urllib.parse.urlparse(url).netloc
    _educado(host)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return None, ""


def buscar_padrao(url):
    """Busca de página pela camada educada da casa
    (analise/motor/busca.py). Import preguiçoso: o módulo do
    construtor precisa importar limpo mesmo fora do repo."""
    from analise.motor import busca
    return busca.buscar(url)["texto"]


def regras_robots(txt):
    """Disallow do grupo User-agent: * (lista de padrões)."""
    regras, no_grupo = [], False
    for linha in (txt or "").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        baixo = linha.lower()
        if baixo.startswith("user-agent:"):
            no_grupo = baixo.split(":", 1)[1].strip() == "*"
        elif no_grupo and baixo.startswith("disallow:"):
            regra = linha.split(":", 1)[1].strip()
            if regra:
                regras.append(regra)
    return regras


def _casa_regra(regra, caminho):
    """Casa um padrão Disallow com caminho+query, na semântica
    do robots.txt: '*' casa qualquer sequência; o primeiro
    segmento (se a regra não começa com '*') precisa ser
    prefixo do caminho, e os demais segmentos precisam
    aparecer em ordem. Ex.: a regra '/*?q=' só casa caminhos
    que CONTÊM '?q=' — '/stories/onsen' não casa."""
    segs = regra.split("*")
    if not caminho.startswith(segs[0]):
        return False
    resto = caminho[len(segs[0]):]
    for seg in segs[1:]:
        if not seg:
            continue
        i = resto.find(seg)
        if i < 0:
            return False
        resto = resto[i + len(seg):]
    return True


def _prefixo_literal(padrao):
    """Prefixo literal de uma regex de detalhe (até o primeiro
    metacaractere não escapado) — usado pra testar o padrão
    contra o robots sem conhecer as URLs concretas."""
    saida, i = "", 0
    while i < len(padrao or ""):
        c = padrao[i]
        if c == "\\" and i + 1 < len(padrao):
            prox = padrao[i + 1]
            if prox in "dwsDWS":
                break
            saida += prox
            i += 2
            continue
        if c in ".[](){}+*?|^$":
            break
        saida += c
        i += 1
    return saida


def portao_fonte(fonte, buscar, direto=fetch_direto):
    """Portão de termos mecânico de UMA fonte. Devolve dict com
    veredito ('aprovada'/'reprovada') e a evidência.

    O portão verifica o que um robô consegue verificar:
    robots.txt do host (regra que case com alguma entrada =
    reprovada) e acessibilidade real das entradas (bloqueio/
    erro = reprovada). A interpretação de termos em texto
    corrido NÃO é trabalho do robô: a receita só recebe fontes
    nomeadas e liberadas por decisão humana (ver README) — o
    robô re-verifica a parte mecânica a cada corrida."""
    entradas = fonte["entradas"]
    host = urllib.parse.urlparse(entradas[0]).netloc
    ev = {"host": host, "robots_status": None, "regras": [],
          "veredito": None, "motivo": None}
    status, txt = direto(f"https://{host}/robots.txt")
    ev["robots_status"] = status
    if status is None:
        ev["veredito"] = "reprovada"
        ev["motivo"] = "robots.txt inacessível (erro de rede) — sem prova do portão, não entra"
        return ev
    if status == 200:
        ev["regras"] = regras_robots(txt)
        for u in entradas:
            p = urllib.parse.urlparse(u)
            caminho = p.path + (("?" + p.query) if p.query else "")
            for regra in ev["regras"]:
                if _casa_regra(regra, caminho):
                    ev["veredito"] = "reprovada"
                    ev["motivo"] = (f"robots.txt proíbe {caminho} "
                                    f"(regra Disallow: {regra})")
                    return ev
        # O padrão de detalhe também passa pelo robots: fonte
        # cujas páginas de detalhe são proibidas não rende obra.
        prefixo = _prefixo_literal(fonte.get("padrao_detalhe", ""))
        if prefixo.startswith("/"):
            for regra in ev["regras"]:
                if _casa_regra(regra, prefixo):
                    ev["veredito"] = "reprovada"
                    ev["motivo"] = (f"robots.txt proíbe as páginas de "
                                    f"detalhe ({prefixo}…) — regra "
                                    f"Disallow: {regra}")
                    return ev
    # status 404/5xx no robots: sem regras declaradas — registra
    # e segue pras entradas (o fetch real é a segunda perna).
    falhas = []
    for u in entradas:
        try:
            buscar(u)
        except Parado:
            raise  # teto/tempo do executor não é "falha da fonte"
        except Exception as e:
            falhas.append(f"{u}: {type(e).__name__}: {e}")
    if len(falhas) == len(entradas):
        ev["veredito"] = "reprovada"
        ev["motivo"] = "todas as entradas inacessíveis: " + "; ".join(falhas)
        return ev
    ev["entradas_falhas"] = falhas
    ev["veredito"] = "aprovada"
    ev["motivo"] = ("robots sem proibição pras entradas"
                    if status == 200 else
                    f"robots.txt status {status} (sem regras declaradas)")
    return ev


# ----------------------------------------------------------------
# HTML -> texto e links (determinístico; o olho nunca inventa URL)
# ----------------------------------------------------------------

def extrair_links(html, base):
    """[(href_absoluto, texto_da_ancora)] únicos, na ordem."""
    vistos, saida = set(), []
    for href, ancora in re.findall(
            r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html or "", re.S | re.I):
        abs_url = urllib.parse.urljoin(base, href)
        abs_url = urllib.parse.urldefrag(abs_url)[0]
        if not abs_url.startswith(("http://", "https://")):
            continue
        texto = re.sub(r"<[^>]+>", "", ancora)
        texto = re.sub(r"\s+", " ", texto).strip()
        if abs_url not in vistos:
            vistos.add(abs_url)
            saida.append((abs_url, texto))
    return saida


def texto_pagina(html, teto=12000):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "",
               html or "", flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = (t.replace("&nbsp;", " ").replace("&amp;", "&")
           .replace("&#39;", "'").replace("&quot;", '"'))
    return re.sub(r"\s+", " ", t).strip()[:teto]


def _norm(s):
    return re.sub(r"[\s　]+", "", s or "")


def url_oficial(html, base, host_fonte):
    """O href do âncora 公式* (HP/サイト) da página de detalhe —
    extração determinística: o olho nunca escolhe URL. None se
    não houver âncora 公式 externa válida."""
    for href, ancora in extrair_links(html, base):
        if "公式" not in ancora:
            continue
        host = urllib.parse.urlparse(href).netloc.lower()
        if not host or host == host_fonte.lower():
            continue
        if any(d in host for d in DOMINIOS_NAO_OFICIAIS):
            continue
        return href
    return None


def municipio_candidato(texto, prefeitura):
    """Município a partir do endereço (富山県○○市…): procura a
    prefeitura no texto e o [市町村] logo depois."""
    i = (texto or "").find(prefeitura)
    while i >= 0:
        trecho = texto[i + len(prefeitura): i + len(prefeitura) + 40]
        m = re.match(r"([一-龯ぁ-んァ-ヶー]{1,8}?[市町村])", trecho)
        if m:
            return m.group(1)
        i = texto.find(prefeitura, i + 1)
    return None


def titulo_candidato(html):
    m = re.search(r"<title>(.*?)</title>", html or "", re.S | re.I)
    if not m:
        return ""
    t = re.sub(r"\s+", " ", m.group(1)).strip()
    return re.split(r"[|｜]", t)[0].strip()


# ----------------------------------------------------------------
# Olho: um modelo por vez, rotação da casa, teto duro de chamadas
# ----------------------------------------------------------------

def transporte_padrao(provedor, modelo, prompt):
    from avaliacao import provedores
    return provedores.texto(provedor, modelo, prompt)


class Olho:
    def __init__(self, teto, transporte=transporte_padrao,
                 candidatos=None, pausas=None):
        self.teto = teto
        self.transporte = transporte
        self.candidatos = candidatos or CANDIDATOS
        self.pausas = pausas or PAUSAS
        self.chamadas = 0
        self.uso = []            # [{provedor, modelo, chamadas}]
        self._atual = None       # (provedor, modelo)
        self._mortos = set()     # (provedor, modelo) fora da corrida
        self.falhas = []

    def _proximo_vivo(self):
        for prov, modelos in self.candidatos.items():
            for mod in modelos:
                if (prov, mod) not in self._mortos:
                    return prov, mod
        return None

    def chamar(self, prompt):
        """Uma chamada de olho com rotação. Levanta Parado se o
        teto estourar ou se nenhum modelo responder."""
        if self.chamadas >= self.teto:
            raise Parado(f"teto de chamadas de olho ({self.teto})")
        while True:
            if self._atual is None:
                self._atual = self._proximo_vivo()
                if self._atual is None:
                    raise Parado("sem olho disponível: " +
                                 "; ".join(self.falhas[-6:]))
            prov, mod = self._atual
            if self.chamadas > 0:
                time.sleep(self.pausas.get(prov, 2.0))
            self.chamadas += 1
            try:
                txt, retornado = self.transporte(prov, mod, prompt)
            except Exception as e:  # Limite/Indisponivel/ErroProvedor
                self.falhas.append(f"{prov}/{mod}: "
                                   f"{type(e).__name__}: {e}")
                self._mortos.add((prov, mod))
                self._atual = None
                if self.chamadas >= self.teto:
                    raise Parado(
                        "sem olho disponível: teto de chamadas "
                        f"({self.teto}) gasto só em falhas de "
                        "provedor: " + "; ".join(self.falhas[-3:]))
                continue
            for u in self.uso:
                if u["provedor"] == prov and u["modelo"] == mod:
                    u["chamadas"] += 1
                    break
            else:
                self.uso.append({"provedor": prov, "modelo": mod,
                                 "chamadas": 1, "retornado": retornado})
            return txt


PROMPT_DETALHE = """Você é o olho do construtor-robô da frota Karutaro. A tarefa: julgar UMA página de detalhe de um site oficial de turismo do Japão e dizer se ela é uma CASA DE BANHO de uso diurno (onsen/温浴施設 onde um visitante pode tomar banho sem pernoitar — 日帰り入浴・日帰り温泉).

Responda SOMENTE com um objeto JSON em uma linha, sem texto antes ou depois:
{{"casa": true/false, "higaeri": true/false, "nome": "<nome da casa, como está na página>", "municipio": "<município, ex.: 黒部市>", "motivo": "<frase curta>"}}

Regras:
- "casa": true só se a página é de UMA instalação concreta (uma casa de banho/onsen específico). Página de uma REGIÃO/área de onsen inteira, artigo, lista, restaurante ou loja = false.
- "higaeri": true só se a página sustenta que dá pra tomar banho em visita diurna (日帰り入浴, 立ち寄り湯, 入浴のみ等). Hospedagem pura sem day-use = false.
- "nome" e "municipio": copie da página, sem traduzir nem inventar. Sem município legível, devolva "".
- NUNCA chute: sem evidência na página, false e motivo dizendo o que faltou.

Dados determinísticos já extraídos da página (podem ajudar, confira no texto):
- título: {titulo}
- url_oficial_candidata (âncora 公式): {url_oficial}
- municipio_candidato (endereço): {municipio}
- a página contém a palavra 日帰り: {tem_higaeri}

Texto da página:
{texto}"""


def _json_da_resposta(txt):
    m = re.search(r"\{.*\}", txt or "", re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


# ----------------------------------------------------------------
# Classe fila-semente: monta a fila de casas de banho de uma ou
# mais listas oficiais nomeadas — SEM ler nenhuma casa (a leitura
# das casas é trabalho do leitor da fatia, depois).
# ----------------------------------------------------------------

def executar_fila_semente(spec, instrucoes, buscar=buscar_padrao,
                          transporte=transporte_padrao,
                          direto=fetch_direto, relogio=time.time,
                          pausas=None):
    """Executa a obra. Devolve (lugares, info) em caso de verde.
    Levanta Parado (vermelho/dúvida) sem devolver entrega."""
    lim = spec["limites"]
    inicio = relogio()
    olho = Olho(lim["max_chamadas_olho"], transporte=transporte,
                pausas=pausas)
    info = {"fontes": [], "confirmados": [], "excluidos": [],
            "paginas_buscadas": 0, "olho": olho}
    paginas = {"n": 0}

    def buscar_contado(url):
        if paginas["n"] >= lim["max_paginas"]:
            raise Parado(f"teto de páginas ({lim['max_paginas']})")
        if relogio() - inicio > lim["tempo_max_seg"]:
            raise Parado(f"tempo máximo ({lim['tempo_max_seg']}s) estourado")
        paginas["n"] += 1
        return buscar(url)

    fontes_ok = 0
    detalhes = []  # (fonte, url_detalhe)
    for fonte in spec["fontes"]:
        ev = portao_fonte(fonte, buscar_contado, direto=direto)
        ev["nome"] = fonte["nome"]
        info["fontes"].append(ev)
        if ev["veredito"] != "aprovada":
            continue
        fontes_ok += 1
        padrao = re.compile(fonte["padrao_detalhe"])
        vistos = set()
        for entrada in fonte["entradas"]:
            try:
                html = buscar_contado(entrada)
            except Parado:
                raise
            except Exception:
                continue  # a falha já foi registrada no portão
            for href, _ancora in extrair_links(html, entrada):
                if padrao.search(urllib.parse.urlparse(href).path) \
                        and href not in vistos:
                    vistos.add(href)
                    detalhes.append((fonte, href))
    info["paginas_buscadas"] = paginas["n"]
    if fontes_ok == 0:
        raise Parado("nenhuma fonte passou no portão de termos: " +
                     "; ".join(f"{f['nome']}: {f['motivo']}"
                               for f in info["fontes"]))
    if not detalhes:
        raise Parado("as fontes aprovadas não renderam nenhum link "
                     "de detalhe no padrão declarado")

    lugares, urls_vistas = [], set()
    for fonte, url_det in detalhes:
        if len(lugares) + len(info["excluidos"]) >= lim["max_candidatos"]:
            info["fora_do_teto"] = info.get("fora_do_teto", 0) + 1
            info["excluidos"].append(
                {"url": url_det, "motivo": "fora do teto de candidatos "
                                           "da receita (não julgado)"})
            continue
        if relogio() - inicio > lim["tempo_max_seg"]:
            raise Parado(f"tempo máximo ({lim['tempo_max_seg']}s) estourado")
        host_fonte = urllib.parse.urlparse(url_det).netloc
        try:
            html = buscar_contado(url_det)
        except Parado:
            raise
        except Exception as e:
            info["excluidos"].append(
                {"url": url_det,
                 "motivo": f"detalhe inacessível: {type(e).__name__}: {e}"})
            continue
        texto = texto_pagina(html)
        oficial = url_oficial(html, url_det, host_fonte)
        if not oficial:
            info["excluidos"].append(
                {"url": url_det,
                 "motivo": "sem âncora 公式 externa válida — URL "
                           "oficial não confirmada, não entra"})
            continue
        if oficial in urls_vistas:
            info["excluidos"].append(
                {"url": url_det,
                 "motivo": f"URL oficial repetida ({oficial})"})
            continue
        prompt = PROMPT_DETALHE.format(
            titulo=titulo_candidato(html), url_oficial=oficial,
            municipio=municipio_candidato(texto, fonte["prefeitura"]) or "(não achado)",
            tem_higaeri=("sim" if "日帰り" in texto else "não"),
            texto=texto[:7000])
        if instrucoes:
            prompt += ("\n\nInstruções da receita (valem dentro das "
                       "regras acima):\n" + instrucoes[:1200])
        crua = olho.chamar(prompt)
        d = _json_da_resposta(crua)
        if d is None:
            info["excluidos"].append(
                {"url": url_det,
                 "motivo": "olho devolveu formato inválido — "
                           "dúvida registrada, candidato fora"})
            continue
        nome = str(d.get("nome") or "").strip()
        muni = str(d.get("municipio") or "").strip()
        if not d.get("casa"):
            info["excluidos"].append(
                {"url": url_det, "motivo": f"olho: não é uma casa "
                 f"concreta ({d.get('motivo', '')})"})
            continue
        if not d.get("higaeri"):
            info["excluidos"].append(
                {"url": url_det, "motivo": f"olho: sem evidência de "
                 f"uso diurno ({d.get('motivo', '')})"})
            continue
        if not nome or _norm(nome) not in _norm(texto):
            info["excluidos"].append(
                {"url": url_det,
                 "motivo": f"nome do olho não aparece na página: {nome!r}"})
            continue
        if not muni or _norm(muni) not in _norm(texto):
            info["excluidos"].append(
                {"url": url_det,
                 "motivo": f"município do olho não aparece na página: {muni!r}"})
            continue
        urls_vistas.add(oficial)
        mnum = re.search(r"(\d{2,})", url_det)
        slug = SLUG_PREF.get(fonte["prefeitura"],
                             fonte["prefeitura"])
        lid = f"{slug}-{mnum.group(1)}" if mnum else \
            f"{slug}-{hashlib.sha1(oficial.encode()).hexdigest()[:8]}"
        lugares.append({
            "id": lid, "nome": nome, "municipio": muni,
            "prefeitura": fonte["prefeitura"],
            "url_oficial": oficial,
            "fonte_lista": {"nome": fonte["nome"], "url": url_det},
        })
        info["confirmados"].append(lugares[-1])

    info["paginas_buscadas"] = paginas["n"]
    minimo = int(spec.get("minimo_confirmados", 1))
    if len(lugares) < minimo:
        raise Parado(
            f"só {len(lugares)} candidato(s) confirmado(s) "
            f"(mínimo da receita: {minimo}) — semente fraca demais "
            "pra publicar; os motivos estão no relatório")
    minimo_fonte = int(spec.get("minimo_por_fonte", 0))
    if minimo_fonte:
        for ev in info["fontes"]:
            if ev["veredito"] != "aprovada":
                continue
            n = sum(1 for l in lugares
                    if l["fonte_lista"]["nome"] == ev["nome"])
            if n < minimo_fonte:
                raise Parado(
                    f"fonte aprovada rendeu só {n} confirmado(s) "
                    f"(mínimo por fonte da receita: {minimo_fonte}): "
                    f"{ev['nome']} — obra pela metade não se "
                    "declara pronta; os motivos estão no relatório")
    lugares.sort(key=lambda l: (l["prefeitura"], l["municipio"],
                                l["nome"]))
    return lugares, info


# ----------------------------------------------------------------
# Relatório da obra + estado + orquestração
# ----------------------------------------------------------------

def relatorio_md(spec, desfecho, motivo, info, inicio, fim):
    lim = spec["limites"]
    linhas = [
        f"# Relatório do construtor — {spec['id']}",
        "",
        f"- Receita: `construtor/receitas/{spec['id']}.md` "
        f"(classe {spec['classe']})",
        f"- Título: {spec['titulo']}",
        f"- Início: {inicio} · Fim: {fim}",
        f"- **Desfecho: {desfecho}**" + (f" — {motivo}" if motivo else ""),
        "",
        "## Fontes e portão de termos",
    ]
    for f in (info or {}).get("fontes", []):
        linhas.append(f"- **{f['nome']}** ({f['host']}): "
                      f"{f['veredito']} — {f['motivo']} "
                      f"(robots.txt: HTTP {f['robots_status']})")
    olho = (info or {}).get("olho")
    linhas += ["", "## Olho"]
    if olho is not None:
        if olho.uso:
            for u in olho.uso:
                linhas.append(f"- {u['provedor']}/{u['modelo']}: "
                              f"{u['chamadas']} chamada(s)")
        else:
            linhas.append("- nenhum modelo respondeu")
        linhas.append(f"- Total: {olho.chamadas} chamada(s) "
                      f"(teto {lim['max_chamadas_olho']})")
        for f in olho.falhas:
            linhas.append(f"- falha: {f}")
    linhas += ["", "## Limites",
               f"- Páginas buscadas: {(info or {}).get('paginas_buscadas', 0)}"
               f" (teto {lim['max_paginas']})",
               f"- Candidatos julgados: "
               f"{len((info or {}).get('confirmados', [])) + len((info or {}).get('excluidos', [])) - (info or {}).get('fora_do_teto', 0)}"
               f" (teto {lim['max_candidatos']})",
               f"- Tempo máximo da receita: {lim['tempo_max_seg']}s",
               "", "## Confirmados"]
    conf = (info or {}).get("confirmados", [])
    if conf:
        for l in conf:
            linhas.append(f"- **{l['nome']}** — {l['municipio']} "
                          f"({l['prefeitura']}) · oficial: "
                          f"{l['url_oficial']} · lista: "
                          f"{l['fonte_lista']['url']}")
    else:
        linhas.append("- nenhum")
    linhas += ["", "## Excluídos (com motivo)"]
    exc = (info or {}).get("excluidos", [])
    if exc:
        for e in exc:
            linhas.append(f"- {e['url']}: {e['motivo']}")
    else:
        linhas.append("- nenhum")
    linhas += ["", "## Entrega",
               (f"- `{spec['saida']}` gravada com {len(conf)} lugar(es)."
                if desfecho == "PRONTO" else
                "- **nenhuma entrega publicada** (vermelho/dúvida: "
                "só este relatório foi gravado)"),
               ""]
    return "\n".join(linhas)


def _ler_estado(raiz):
    arq = raiz / "construtor" / "estado.json"
    if arq.exists():
        try:
            return json.loads(arq.read_text(encoding="utf-8"))
        except ValueError:
            pass
    return {"receitas": {}}


def _gravar_estado(raiz, estado):
    arq = raiz / "construtor" / "estado.json"
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps(estado, ensure_ascii=False, indent=1),
                   encoding="utf-8")


def rodar(receita_path, raiz=RAIZ, buscar=buscar_padrao,
          transporte=transporte_padrao, direto=fetch_direto,
          pausas=None):
    """Roda UMA receita e cuida dos arquivos: relatório sempre;
    entrega só no verde; estado atualizado nos dois casos.
    Devolve o desfecho ('PRONTO'/'PARADO')."""
    receita_path = Path(receita_path)
    texto = receita_path.read_text(encoding="utf-8")
    estado = _ler_estado(raiz)
    stamp = datetime.now(JST).strftime("%Y%m%d-%H%M%S")
    inicio = agora()
    info, lugares = None, None
    try:
        spec, instrucoes = parse_receita(texto)
    except Parado as e:
        # Receita ilegível: registra o PARADO com uma spec mínima
        # (o relatório é a prova de que o robô parou, não chutou).
        spec = {"id": receita_path.stem, "classe": "?",
                "titulo": "(receita ilegível)", "objetivo": "",
                "fontes": [], "saida": "(nenhuma)",
                "limites": {"max_chamadas_olho": 0, "max_paginas": 0,
                            "max_candidatos": 0, "tempo_max_seg": 0},
                "pronto_quando": ""}
        desfecho, motivo = "PARADO", f"receita ilegível: {e}"
        fim = agora()
        rel_nome = f"{spec['id']}-{stamp}.md"
        rel_dir = raiz / "construtor" / "relatorios"
        rel_dir.mkdir(parents=True, exist_ok=True)
        (rel_dir / rel_nome).write_text(
            relatorio_md(spec, desfecho, motivo, info, inicio, fim),
            encoding="utf-8")
        estado.setdefault("receitas", {})[spec["id"]] = {
            "estado": "parado", "atualizado_em": fim,
            "relatorio": f"construtor/relatorios/{rel_nome}",
            "saida": None, "motivo": motivo}
        _gravar_estado(raiz, estado)
        print(f"{spec['id']}: {desfecho} — {motivo}")
        return desfecho
    problemas = valida_receita(spec)
    rel_nome = f"{spec.get('id', receita_path.stem)}-{stamp}.md"
    rel_dir = raiz / "construtor" / "relatorios"
    rel_dir.mkdir(parents=True, exist_ok=True)
    inicio = agora()
    info, lugares, motivo = None, None, None
    if problemas:
        desfecho = "PARADO"
        motivo = "receita inválida: " + "; ".join(problemas)
    else:
        try:
            if spec["classe"] == "fila-semente":
                lugares, info = executar_fila_semente(
                    spec, instrucoes, buscar=buscar,
                    transporte=transporte, direto=direto,
                    pausas=pausas)
            else:  # valida_receita já barra; defesa em profundidade
                raise Parado(f"classe sem executor: {spec['classe']}")
            desfecho = "PRONTO"
        except Parado as e:
            desfecho, motivo = "PARADO", str(e)
        except Exception as e:  # erro interno: relatório e para
            desfecho, motivo = "PARADO", \
                f"erro interno: {type(e).__name__}: {e}"
    fim = agora()
    if desfecho == "PRONTO":
        entrega = {
            "gerado_em": hoje(), "fatia": "banhos",
            "semente": True, "lida": False,
            "gerado_por": "construtor",
            "receita": spec["id"],
            "nota": ("Semente NÃO lida: candidatos confirmados na "
                     "lista-fonte (nome, município e URL oficial "
                     "verificados na página de detalhe). A leitura "
                     "das casas é trabalho posterior do leitor da "
                     "fatia — nenhum fato de casa foi lido aqui."),
            "lugares": lugares,
        }
        destino = raiz / spec["saida"]
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(
            json.dumps(entrega, ensure_ascii=False, indent=1),
            encoding="utf-8")
    (rel_dir / rel_nome).write_text(
        relatorio_md(spec, desfecho, motivo, info, inicio, fim),
        encoding="utf-8")
    estado.setdefault("receitas", {})[spec["id"]] = {
        "estado": "pronto" if desfecho == "PRONTO" else "parado",
        "atualizado_em": fim,
        "relatorio": f"construtor/relatorios/{rel_nome}",
        "saida": spec["saida"] if desfecho == "PRONTO" else None,
        "motivo": motivo,
    }
    _gravar_estado(raiz, estado)
    print(f"{spec['id']}: {desfecho}" + (f" — {motivo}" if motivo else ""))
    return desfecho


def pendentes(raiz=RAIZ):
    """Receitas executáveis aguardando: arquivo em receitas/ com
    estado 'pendente' na spec e sem desfecho 'pronto' no estado."""
    estado = _ler_estado(raiz)
    prontas = {rid for rid, r in estado.get("receitas", {}).items()
               if r.get("estado") == "pronto"}
    saida = []
    pasta = raiz / "construtor" / "receitas"
    for arq in sorted(pasta.glob("*.md")):
        if arq.name.startswith("_"):
            continue
        try:
            spec, _ = parse_receita(arq.read_text(encoding="utf-8"))
        except Parado:
            saida.append(arq)  # ilegível: roda pra registrar o PARADO
            continue
        if spec.get("estado", "pendente") != "pendente":
            continue
        if spec.get("id") in prontas:
            continue
        saida.append(arq)
    return saida


def listar_entregas(raiz=RAIZ):
    estado = _ler_estado(raiz)
    for r in estado.get("receitas", {}).values():
        if r.get("estado") == "pronto" and r.get("saida"):
            if (raiz / r["saida"]).exists():
                print(r["saida"])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="construtor.executor")
    ap.add_argument("--pendentes", action="store_true",
                    help="roda todas as receitas pendentes")
    ap.add_argument("--receita", help="roda uma receita (caminho)")
    ap.add_argument("--listar-entregas", action="store_true",
                    help="imprime as saídas das receitas prontas")
    args = ap.parse_args(argv)
    if args.listar_entregas:
        listar_entregas()
        return 0
    if args.receita:
        rodar(Path(args.receita))
        return 0
    if args.pendentes:
        fila = pendentes()
        if not fila:
            print("construtor: nenhuma receita pendente")
        for arq in fila:
            rodar(arq)
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
