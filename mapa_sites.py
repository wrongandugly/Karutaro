#!/usr/bin/env python3
"""Mapa de sites oficiais das estacoes (pacote velocidade A, item 1).

Hoje o cacador descobre o site oficial de cada estacao de michi-no-eki
na base da BUSCA (web_search) — lento e incerto. Os portais regionais
do cadastro (Kanto, Tohoku, Hokkaido...) ja apontam, na pagina de
cada estacao, o site proprio dela. Este modulo le os portais UMA vez
e grava o mapa em mapa-sites.json:

    {"name": nome da estacao, "pref": ..., "loc": municipio,
     "portal": host do portal, "portal_url": pagina do portal,
     "site": URL do site proprio da estacao, "via": texto da ancora}

Com o mapa, a cacada comeca DIRETO no site da estacao (ver a
integracao em hunter.hunt_fact: site_da_estacao()).

Casamento nome+municipio = a MESMA regra estrita do montador.py
(norm_nome + muni_bate): o hunter pergunta pelo nome/municipio do
QUERO e recebe o site, sem duplicar logica de normalizacao.

Uso: python3 mapa_sites.py [--base-dir DIR] [--limite 600]
     [--portais host1,host2] [--dormir 0.12]

Limites honestos: o portal de Hokuriku e um app JS (a pagina chega
vazia por HTTP simples) — fica fora ate existir extrator proprio.
Os portais MLIT (kkr/cbr/qsr/cgr/skr.mlit.go.jp) tambem nao foram
varridos nesta rodada; entram quando o orcamento de fetches deixar.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser

try:  # a MESMA normalizacao do montador — uma regra so no repo
    from montador import norm_nome, muni_bate
except Exception:  # copia de seguranca (identica) se o vizinho faltar
    import unicodedata
    _RE_PONT = re.compile(r"[\s　・･:：/／「」『』【】()（）☆★\-−—]")
    _RE_PREF = re.compile(r"^(北海道|東京都|京都府|大阪府|.{2,3}県|.{2,3}府)")

    def norm_nome(s):
        s = unicodedata.normalize("NFKC", s or "")
        s = s.replace("道の駅", "")
        s = _RE_PONT.sub("", s)
        return s.lower()

    def _variantes_muni(s):
        s = unicodedata.normalize("NFKC", s or "").strip()
        s = _RE_PREF.sub("", s)
        out = {s}
        out.add(re.sub(r"^[^郡]+郡", "", s))
        out.add(s.replace("郡", ""))
        return {v for v in out if len(v) >= 2}

    def muni_bate(loc_cadastro, muni_registro):
        if not (muni_registro or "").strip():
            return None
        a = _variantes_muni(loc_cadastro)
        b = _variantes_muni(muni_registro)
        for x in a:
            for y in b:
                if x == y or x in y or y in x:
                    return True
        return False


ARQUIVO_MAPA = "mapa-sites.json"
ARQUIVO_CADASTRO = "cadastro-michi.json"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 "
      "Safari/537.36"}
PORTAIS_PADRAO = ["www.kanto-michinoeki.jp", "www.michinoeki-tohoku.com",
                  "www.hokkaido-michinoeki.jp", "hokkaido-michinoeki.jp"]
# Portais cuja pagina carrega a tabela inteira nome->site (o resto
# e um fetch por estacao).
HOSTS_TABELA = {"www.kanto-michinoeki.jp"}
# Nunca sao o site proprio da estacao: redes sociais, mapas, governo,
# portal nacional e os proprios portais regionais do cadastro.
HOSTS_EXCLUIDOS = (
    "facebook.com", "twitter.com", "x.com", "instagram.com",
    "youtube.com", "line.me", "goo.gl", "google.", "jartic.or.jp",
    "hatena.ne.jp", "mlit.go.jp", "michi-no-eki.jp",
    "kanto-michinoeki.jp", "michinoeki-tohoku.com",
    "hokkaido-michinoeki.jp", "hokuriku-michinoeki.jp",
    "ogb.go.jp", "qo-renrakukai.jp",
)


def _host(url):
    return urllib.parse.urlparse(url or "").netloc.lower()


def _excluido(url):
    h = _host(url)
    return (not h) or any(x in h for x in HOSTS_EXCLUIDOS)


def _decode(raw, ctype=""):
    m = re.search(r"charset=([\w-]+)", ctype or "")
    candidatos = [m.group(1)] if m else []
    candidatos += ["utf-8", "cp932", "euc_jp"]
    for enc in candidatos:
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", "replace")


def buscar_html(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return _decode(r.read(), r.headers.get("Content-Type", ""))


class _Ancoras(HTMLParser):
    """Coleta (href, texto, alt da 1a imagem) de cada <a>."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ancoras = []
        self._atual = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self._atual = {"href": attrs["href"], "texto": [], "alt": ""}
        elif tag == "img" and self._atual is not None \
                and not self._atual["alt"]:
            self._atual["alt"] = attrs.get("alt", "") or ""

    def handle_data(self, data):
        if self._atual is not None:
            self._atual["texto"].append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._atual is not None:
            self.ancoras.append(self._atual)
            self._atual = None


def extrair_ancoras(html, base_url):
    p = _Ancoras()
    try:
        p.feed(html or "")
    except Exception:
        pass
    out = []
    for a in p.ancoras:
        href = urllib.parse.urljoin(base_url, a["href"])
        if not href.startswith(("http://", "https://")):
            continue
        texto = re.sub(r"\s+", "", "".join(a["texto"]))
        alt = re.sub(r"\s+", "", a["alt"] or "")
        out.append((href, texto or alt))
    return out


def _nome_bate(n_rec, n_cad):
    return bool(n_rec) and bool(n_cad) and len(n_rec) >= 2 and (
        n_rec == n_cad or n_rec.startswith(n_cad)
        or n_cad.startswith(n_rec))


def pares_por_nome(html, base_url, nomes_norm):
    """Ancora cujo TEXTO e o nome da estacao -> site dela (padrao
    Kanto: a tabela do portal lista nome -> site proprio).
    Devolve {nome_norm: (href, texto_da_ancora)}."""
    pares = {}
    for href, texto in extrair_ancoras(html, base_url):
        if _excluido(href):
            continue
        n = norm_nome(texto)
        if n in nomes_norm and n not in pares:
            pares[n] = (href, texto)
    return pares


def link_oficial_da_pagina(html, base_url, nome, muni):
    """Na pagina DA estacao no portal, o link que o portal designa
    como presenca oficial dela (padrao Tohoku: '道の駅・X
    ホームページ'; Hokkaido: '【X市HP】'). Devolve (href, ancora)
    ou None."""
    n_alvo = norm_nome(nome)
    melhor, melhor_score = None, 0
    for href, texto in extrair_ancoras(html, base_url):
        if _excluido(href):
            continue
        score = 0
        if n_alvo and n_alvo in norm_nome(texto):
            score += 4
        if "ホームページ" in texto:
            score += 3
        if "公式" in texto:
            score += 3
        if "オフィシャル" in texto:
            score += 2
        m = re.search(r"【(.+?(?:市|町|村))HP】", texto)
        if m and muni and (m.group(1) in muni or muni in m.group(1)):
            score += 3
        if score > melhor_score:
            melhor, melhor_score = (href, texto), score
    return melhor if melhor_score >= 3 else None


# -----------------------------------------------------------------
# Consulta (o que o hunter usa)
# -----------------------------------------------------------------
_MAPA_CACHE = {}


def carregar_mapa(base="."):
    if base not in _MAPA_CACHE:
        try:
            with open(os.path.join(base, ARQUIVO_MAPA),
                      encoding="utf-8") as f:
                dados = json.load(f)
            _MAPA_CACHE[base] = dados.get("estacoes", [])
        except Exception:
            _MAPA_CACHE[base] = []
    return _MAPA_CACHE[base]


def site_da_estacao(nome, muni, base="."):
    """Site proprio da estacao (nome+municipio do QUERO) ou None.
    Regra do montador: nome bate e municipio nao contradiz."""
    n = norm_nome(nome)
    if not n:
        return None
    for e in carregar_mapa(base):
        if _nome_bate(norm_nome(e.get("name")), n) \
                and muni_bate(e.get("loc"), muni) is not False:
            return e.get("site")
    return None


# -----------------------------------------------------------------
# Construcao do mapa (a varredura dos portais)
# -----------------------------------------------------------------
def construir(base=".", limite=600, portais=None, dormir=0.12,
              verbose=True):
    import cache_paginas
    with open(os.path.join(base, ARQUIVO_CADASTRO), encoding="utf-8") as f:
        cadastro = json.load(f)
    portais = portais or PORTAIS_PADRAO
    por_host = {}
    for st in cadastro:
        h = _host(st.get("url"))
        if h in portais and st.get("url"):
            por_host.setdefault(h, []).append(st)

    entradas = {}  # (pref, nome_norm) -> registro
    fontes = {}
    fetches = 0
    for host in portais:
        estacoes = por_host.get(host, [])
        if not estacoes:
            continue
        nomes_norm = {norm_nome(st["name"]) for st in estacoes}
        por_norm = {norm_nome(st["name"]): st for st in estacoes}
        eh_tabela = host in HOSTS_TABELA
        sem_novidade = 0
        f_host = 0
        for st in estacoes:
            if fetches >= limite:
                break
            chave = (st["pref"], norm_nome(st["name"]))
            novos = 0
            if eh_tabela:
                # Portal-tabela (Kanto): a tabela nome->site vem pelo
                # cache de portais (item 2) — a MESMA tabela se repete
                # em todas as paginas, entao o cache e a parada por
                # falta de novidade cortam quase todos os fetches.
                try:
                    tabela = cache_paginas.obter(
                        st["url"], buscar_html,
                        lambda html, u=st["url"]:
                            [[n, href, txt] for n, (href, txt) in
                             pares_por_nome(html, u, nomes_norm).items()],
                        base=base)
                    fetches += 1
                    f_host += 1
                except Exception as e:
                    if verbose:
                        print(f"[mapa] fetch falhou {st['url']}: "
                              f"{type(e).__name__}")
                    tabela = []
                for n, href, txt in tabela:
                    alvo = por_norm.get(n)
                    if not alvo:
                        continue
                    k = (alvo["pref"], n)
                    if k not in entradas:
                        entradas[k] = {
                            "name": alvo["name"], "pref": alvo["pref"],
                            "loc": alvo["loc"], "portal": host,
                            "portal_url": alvo["url"], "site": href,
                            "via": txt}
                        novos += 1
            else:
                # Portal por-estacao (Tohoku/Hokkaido): UM fetch por
                # estacao; da mesma pagina saem os pares por nome e o
                # link oficial designado dela.
                try:
                    html = buscar_html(st["url"])
                    fetches += 1
                    f_host += 1
                except Exception as e:
                    if verbose:
                        print(f"[mapa] fetch falhou {st['url']}: "
                              f"{type(e).__name__}")
                    html = ""
                if html:
                    for n, (href, txt) in pares_por_nome(
                            html, st["url"], nomes_norm).items():
                        alvo = por_norm.get(n)
                        if not alvo:
                            continue
                        k = (alvo["pref"], n)
                        if k not in entradas:
                            entradas[k] = {
                                "name": alvo["name"],
                                "pref": alvo["pref"],
                                "loc": alvo["loc"], "portal": host,
                                "portal_url": alvo["url"], "site": href,
                                "via": txt}
                            novos += 1
                    if chave not in entradas:
                        achado = link_oficial_da_pagina(
                            html, st["url"], st["name"], st["loc"])
                        if achado:
                            entradas[chave] = {
                                "name": st["name"], "pref": st["pref"],
                                "loc": st["loc"], "portal": host,
                                "portal_url": st["url"],
                                "site": achado[0], "via": achado[1]}
                            novos += 1
            sem_novidade = sem_novidade + 1 if novos == 0 else 0
            if eh_tabela and sem_novidade >= 20:
                if verbose:
                    print(f"[mapa] {host}: 20 paginas sem novidade — "
                          "tabela repetida, portal encerrado")
                break
            if dormir:
                time.sleep(dormir)
        fontes[host] = {"estacoes_cadastro": len(estacoes),
                        "com_site": sum(1 for e in entradas.values()
                                        if e["portal"] == host),
                        "fetches": f_host}
        if verbose:
            print(f"[mapa] {host}: {fontes[host]['com_site']}/"
                  f"{len(estacoes)} estacoes com site "
                  f"({f_host} fetches)")
        if fetches >= limite:
            break

    from datetime import datetime, timedelta, timezone
    saida = {
        "gerado_em": datetime.now(
            timezone(timedelta(hours=9))).isoformat(timespec="seconds"),
        "fetches": fetches, "limite_fetches": limite,
        "fontes": fontes,
        "estacoes": sorted(entradas.values(),
                           key=lambda e: (e["pref"], e["name"])),
    }
    with open(os.path.join(base, ARQUIVO_MAPA), "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=1)
    if verbose:
        print(f"[mapa] total: {len(saida['estacoes'])} estacoes com "
              f"site em {fetches} fetches")
    return saida


def main():
    ap = argparse.ArgumentParser(description="Mapa de sites oficiais "
                                             "das estacoes (Karutaro)")
    ap.add_argument("--base-dir",
                    default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--limite", type=int, default=600)
    ap.add_argument("--portais", default="",
                    help="hosts separados por virgula (padrao: Kanto, "
                         "Tohoku, Hokkaido)")
    ap.add_argument("--dormir", type=float, default=0.12)
    args = ap.parse_args()
    portais = ([p.strip() for p in args.portais.split(",") if p.strip()]
               or None)
    construir(args.base_dir, limite=args.limite, portais=portais,
              dormir=args.dormir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
