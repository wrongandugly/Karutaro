#!/usr/bin/env python3
"""NUCLEO — o núcleo compartilhado de LEITOR DE TEXTO da frota
(Againdex, 2026-12-03).

O que é: as peças determinísticas que TODO leitor de texto da
casa usa, num lugar só — generalizadas do leitor da família
procedimentos (procedimentos/coleta.py, o primeiro leitor de
texto da frota, que passa a consumir este núcleo sem mudar um
fato):

  - só página oficial REGISTRADA (RegistroFontes: o domínio da
    URL precisa estar no registro da família);
  - citação VERBATIM conferida ao vivo (citacao_presente: a
    frase, palavra por palavra, no texto extraído da página —
    citação que não está na página não sustenta fato);
  - NÃO DIZ sem prova (quem chama registra o campo como
    nao_diz com a procedência 'página conferida + data'; o
    núcleo nunca inventa veredito);
  - veredito EM CAMADAS (RegistroFontes.nivel_confere: cada
    nível de fato só nasce de página do seu nível de fonte —
    nacional não vaza pro local, local não vaza pro nacional);
  - ESTACIONA-E-SEGUE (registro_estacionado monta o registro
    da pilha; quem chama decide o motivo e segue a corrida);
  - CHARSET POR CONTEÚDO (decodificar_html: cabeçalho HTTP,
    depois <meta charset>, depois UTF-8 com reserva CP932 —
    o conserto das páginas Shift_JIS de ministério, nascido na
    família procedimentos, agora é do núcleo);
  - JANELAS candidatas (janelas/frases: o recorte de texto ao
    redor dos termos que os resolvedores por regra consomem).

Zero IA neste arquivo: rede + texto + portões, tudo
determinístico e testável com fixture (leitor/teste_leitor.py).
"""

import re
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urlparse

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "Chrome/120.0 Safari/537.36")
TIMEOUT_SEG = 30


# ---------- texto da página ----------

class _Extrator(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.partes = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self._skip += 1
        if tag in ("p", "div", "li", "tr", "h1", "h2", "h3", "h4",
                   "td", "th", "br"):
            self.partes.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.partes.append(data)


def texto_de(html):
    """HTML -> texto corrido (sem script/estilo), linhas limpas."""
    e = _Extrator()
    e.feed(html)
    t = "".join(e.partes)
    t = re.sub(r"[ \t　]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return "\n".join(l.strip() for l in t.splitlines() if l.strip())


def normalizar(txt):
    """Colapsa qualquer sequência de espaços (inclui quebras de
    linha) num espaço só — a citação é verbatim na frase; a
    diagramação da página não faz parte da frase."""
    return re.sub(r"\s+", " ", txt or "").strip()


def citacao_presente(citacao, texto_pagina):
    """O portão: a citação (normalizada) é trecho do texto
    (normalizado) da página oficial?"""
    c = normalizar(citacao)
    if not c:
        return False
    return c in normalizar(texto_pagina)


def frases(texto):
    """Divide o texto em frases (fronteiras 。！？ e quebras de
    linha) — a unidade de citação dos resolvedores por regra."""
    partes = re.split(r"(?<=[。！？])\s*|\n+", texto or "")
    return [p.strip() for p in partes if p and p.strip()]


def janelas(texto, termos, raio=220):
    """Janelas candidatas: os trechos de ±raio caracteres ao
    redor de cada ocorrência de qualquer termo, na ordem do
    texto, sem sobreposição duplicada. Devolve [(inicio, trecho)]."""
    texto = texto or ""
    cortes = []
    for termo in termos:
        if not termo:
            continue
        ini = 0
        while True:
            i = texto.find(termo, ini)
            if i < 0:
                break
            cortes.append((max(0, i - raio),
                           min(len(texto), i + len(termo) + raio)))
            ini = i + len(termo)
    cortes.sort()
    out = []
    for a, b in cortes:
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return [(a, texto[a:b]) for a, b in out]


# ---------- rede e charset ----------

_CHARSETS_EQUIVALENTES = {
    "shift_jis": "cp932", "shift-jis": "cp932", "sjis": "cp932",
    "x-sjis": "cp932", "windows-31j": "cp932",
}


def _charset_declarado(raw, content_type):
    """O charset declarado da página: primeiro o cabeçalho
    HTTP, depois o <meta charset> dos primeiros bytes (lidos
    como ASCII, que é seguro: a declaração é sempre ASCII)."""
    if content_type:
        m = re.search(r"charset=([\w\-]+)", content_type, re.I)
        if m:
            return m.group(1)
    m = re.search(rb"charset=[\"']?\s*([\w\-]+)", raw[:4096],
                  re.I)
    if m:
        return m.group(1).decode("ascii", errors="replace")
    return None


def decodificar_html(raw, content_type=None):
    """Bytes de página -> texto, respeitando o charset
    declarado (Shift_JIS de ministério vira CP932, o
    superconjunto que os navegadores usam). Sem declaração:
    UTF-8, com reserva CP932. A ordem é determinística e o
    primeiro decode limpo vence."""
    candidatos = []
    declarado = _charset_declarado(raw, content_type)
    if declarado:
        candidatos.append(declarado)
    candidatos += ["utf-8", "cp932"]
    tentados = set()
    for cs in candidatos:
        norm = _CHARSETS_EQUIVALENTES.get(cs.lower(), cs.lower())
        if norm in tentados:
            continue
        tentados.add(norm)
        try:
            return raw.decode(norm)
        except (UnicodeDecodeError, LookupError):
            continue
    return raw.decode("utf-8", errors="replace")


def buscar(url):
    """Busca a página e devolve o HTML já decodificado pelo
    charset dela."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=TIMEOUT_SEG) as r:
        return decodificar_html(
            r.read(), r.headers.get("Content-Type"))


def buscar_bytes(url):
    """Os bytes crus da URL (a rota dos PDFs: quem decodifica
    é o olho de papel, não o leitor de HTML)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=TIMEOUT_SEG) as r:
        return r.read()


# ---------- registro de fontes e camadas ----------

class RegistroFontes:
    """O registro de fontes oficiais de um leitor: uma lista
    de {'nivel': rotulo, 'dominios': {host, ...}}.

    - url_oficial(url): o domínio está em ALGUM nível do
      registro;
    - nivel_confere(nivel, url): o domínio está no nível
      declarado — é o portão do veredito em camadas (fato de
      um nível só nasce de página do mesmo nível)."""

    def __init__(self, niveis):
        self._niveis = {}
        for entrada in niveis or []:
            doms = {str(d).lower()
                    for d in entrada.get("dominios") or []}
            self._niveis[entrada.get("nivel")] = doms

    def dominios(self):
        out = set()
        for doms in self._niveis.values():
            out |= doms
        return out

    def dominios_do_nivel(self, nivel):
        return set(self._niveis.get(nivel) or set())

    @staticmethod
    def _dominio(url):
        try:
            return urlparse(url or "").netloc.lower()
        except Exception:
            return ""

    def url_oficial(self, url):
        return self._dominio(url) in self.dominios()

    def nivel_confere(self, nivel, url):
        return self._dominio(url) in self.dominios_do_nivel(nivel)


def registro_estacionado(item, url, motivo, detalhe=""):
    """O registro da pilha de estacionados, na forma que as
    famílias da frota gravam: o item, a URL, o motivo e o
    detalhe. Estacionar nunca trava a corrida — quem chama
    registra e segue."""
    item = item or {}
    return {
        "item": item.get("campo"),
        "procedimento": item.get("procedimento"),
        "url": url,
        "motivo": motivo,
        "detalhe": detalhe,
    }
