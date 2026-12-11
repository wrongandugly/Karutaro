#!/usr/bin/env python3
"""CACADOR — link morto e numero velho nas paginas publicas da Againdex.

Deterministico, biblioteca padrao apenas, zero LLM. Nunca edita pagina:
acusa com prova (pagina, link/numero, o que esperava) em RELATORIO.md +
achados.json e, no Actions, numa UNICA issue (cria ou atualiza a mesma).

O que confere:
1. Links internos (href/src): o arquivo existe no repo? Diretorio resolve
   para index.html; fragmento (#ancora) precisa existir como id no destino.
2. Links externos http(s): HEAD leve (GET de reserva), timeout curto,
   deduplicado, concorrencia baixa. 403/429 = INCONCLUSIVO (bloqueio de
   robo), nunca "morto". Morto = 404/410/outro 4xx-5xx ou erro de rede.
3. Numeros hardcoded suspeitos: contagem colada em palavra-chave
   (fatos/estacoes/banhos/perguntas) comparada com a fonte viva do repo
   (dados/metricas.json, diretorio/resumo.json, contagem de
   banhos/fichas/*.json, dados/benchmark-v2-resumo.json). Divergiu dos
   valores aceitos daquela palavra = numero velho suspeito.

Uso: python3 cacador-links/cacador.py [--raiz .] [--sem-rede] [--issue]
"""
import argparse, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from html.parser import HTMLParser
from pathlib import Path

JST = timezone(timedelta(hours=9))
# Paginas publicas: casa/salas, empresa, diretorios, placar, bem-vindo, cesta, analise.
PREFIXOS = ("casa/", "empresa/", "diretorio/", "bem-vindo/", "cesta/", "analise/")
ARQUIVOS = ("index.html", "jvgt/placar.html")
BASE_PAGES = "/Karutaro/"  # prefixo do GitHub Pages do repo
IGNORAR_ESQUEMAS = ("mailto:", "tel:", "javascript:", "data:", "blob:", "sms:")
TITULO_ISSUE = "Cacador: links mortos e numeros velhos nas paginas publicas"
MARCA = "<!-- cacador-links -->"


class Coletor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.textos = [], set(), []
        self._script = 0
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("script", "style"):
            self._script += 1
        if d.get("id"):
            self.ids.add(d["id"])
        if d.get("name"):
            self.ids.add(d["name"])
        for attr in ("href", "src"):
            if d.get(attr):
                self.links.append(d[attr].strip())
    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._script:
            self._script -= 1
    def handle_data(self, data):
        if not self._script and data.strip():
            self.textos.append(data.strip())


def paginas_publicas(raiz: Path):
    out = []
    for p in sorted(raiz.rglob("*.html")):
        rel = p.relative_to(raiz).as_posix()
        if rel in ARQUIVOS or rel.startswith(PREFIXOS):
            out.append(rel)
    return out


def ler_pagina(raiz: Path, rel: str):
    c = Coletor()
    c.feed((raiz / rel).read_text(encoding="utf-8", errors="replace"))
    return c


def resolver_interno(raiz: Path, pagina: str, link: str):
    """Devolve (caminho_rel_ou_None, fragmento). None = nao e interno."""
    if link.startswith(IGNORAR_ESQUEMAS) or link.startswith("//"):
        return None, ""
    partes = urllib.parse.urlsplit(link)
    if partes.scheme in ("http", "https"):
        return None, ""
    frag = urllib.parse.unquote(partes.fragment)
    caminho = urllib.parse.unquote(partes.path)
    if not caminho:
        return pagina, frag
    if caminho.startswith(BASE_PAGES):
        caminho = caminho[len(BASE_PAGES):]
        alvo = Path(caminho)
    elif caminho.startswith("/"):
        alvo = Path(caminho.lstrip("/"))
    else:
        alvo = Path(pagina).parent / caminho
    # normaliza ../ sem sair da raiz
    pilha = []
    for parte in alvo.parts:
        if parte == "..":
            if pilha:
                pilha.pop()
        elif parte not in (".", ""):
            pilha.append(parte)
    rel = "/".join(pilha)
    if not rel or link.split("#")[0].split("?")[0].endswith("/"):
        rel = (rel + "/index.html").lstrip("/")
    elif (raiz / rel).is_dir():
        rel = rel + "/index.html"
    return rel, frag


def conferir_externo(url, timeout=6):
    """(estado, detalhe): ok | morto | inconclusivo."""
    url = urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%-._~")
    for metodo in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=metodo, headers={
            "User-Agent": "Againdex-Cacador/1.0 (+https://github.com/wrongandugly/karutaro)",
            "Range": "bytes=0-0"} if metodo == "GET" else {
            "User-Agent": "Againdex-Cacador/1.0 (+https://github.com/wrongandugly/karutaro)"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return ("ok", str(r.status)) if r.status < 400 else ("morto", str(r.status))
        except urllib.error.HTTPError as e:
            if metodo == "HEAD" and e.code in (403, 405, 501):
                continue  # alguns servidores recusam HEAD; tenta GET
            if e.code in (403, 429):
                return "inconclusivo", f"HTTP {e.code} (bloqueio provavel de robo)"
            return "morto", f"HTTP {e.code}"
        except Exception as e:  # DNS, timeout, TLS...
            if metodo == "HEAD":
                continue
            return "morto", f"{type(e).__name__}: {e}"[:160]
    return "inconclusivo", "sem resposta conclusiva"


def metricas_vivas(raiz: Path):
    """palavra-chave -> (valores aceitos, fonte). Sem fonte, sem acusacao."""
    m = {}
    def ler(rel):
        try:
            return json.loads((raiz / rel).read_text(encoding="utf-8"))
        except Exception:
            return {}
    met = ler("dados/metricas.json")
    if met.get("total_fatos"):
        vals = {met["total_fatos"], met.get("com_citacao_verbatim"),
                (met.get("nao_diz") or {}).get("total")} - {None}
        m["fatos"] = (vals, "dados/metricas.json")
    res = ler("diretorio/resumo.json")
    if res.get("montadas"):
        m["estacoes"] = ({res["montadas"], res.get("registro")} - {None},
                          "diretorio/resumo.json (montadas/registro)")
    fichas = list((raiz / "banhos" / "fichas").glob("*.json"))
    if fichas:
        cafes = len((ler("banhos/estado-cafes.json").get("feitos") or {}))
        m["banhos"] = ({len(fichas), len(fichas) - cafes} - {0},
                        "banhos/fichas/*.json (total e so onsen, sem cafes)")
    bench = ler("dados/benchmark-v2-resumo.json")
    if bench.get("total_geradas"):
        cats = {c.get("geradas") for c in (bench.get("por_categoria") or {}).values()}
        m["perguntas"] = ({bench["total_geradas"], bench.get("alvo_total")} | cats - {None},
                           "dados/benchmark-v2-resumo.json")
    return m


PALAVRAS = {  # forma no texto -> chave da metrica
    "fatos": "fatos", "facts": "fatos",
    "estações": "estacoes", "estacoes": "estacoes", "stations": "estacoes",
    "michi-no-eki": "estacoes",
    "banhos": "banhos", "onsen": "banhos", "baths": "banhos",
    "perguntas": "perguntas", "questions": "perguntas",
}
NUM = r"(\d{1,3}(?:[.,]\d{3})+|\d{2,})"


def numeros_suspeitos(pagina, textos, metricas):
    achados, vistos = [], set()
    texto = " ".join(textos)
    for forma, chave in PALAVRAS.items():
        if chave not in metricas:
            continue
        aceitos, fonte = metricas[chave]
        padroes = [rf"{NUM}\s*(?:de\s+)?{re.escape(forma)}\b",
                   rf"\b{re.escape(forma)}\b\s*[:=\-–(]\s*{NUM}"]
        for pad in padroes:
            for mt in re.finditer(pad, texto, re.IGNORECASE):
                valor = int(mt.group(1).replace(".", "").replace(",", ""))
                # anos e numeros pequenos nao sao contagem da casa
                if valor < 50 or 1900 <= valor <= 2100 or valor in aceitos:
                    continue
                chave_v = (pagina, forma, valor)
                if chave_v in vistos:
                    continue
                vistos.add(chave_v)
                trecho = texto[max(0, mt.start() - 40):mt.end() + 40].strip()
                if chave == "estacoes" and forma != "michi-no-eki" and not re.search(
                        r"michi|estrada|roadside", trecho, re.IGNORECASE):
                    continue
                achados.append({"tipo": "numero_velho", "pagina": pagina,
                                "detalhe": f'"{trecho}" — {valor} {forma}, mas a fonte '
                                           f'({fonte}) diz {sorted(aceitos)}'})
    return achados


def cacar(raiz: Path, com_rede=True, conferir=None, teto_externos=2000):
    conferir = conferir or conferir_externo
    paginas = paginas_publicas(raiz)
    coletores = {rel: ler_pagina(raiz, rel) for rel in paginas}
    ids_cache = {}
    def ids_de(rel):
        if rel not in ids_cache:
            ids_cache[rel] = coletores[rel].ids if rel in coletores else (
                ler_pagina(raiz, rel).ids if (raiz / rel).suffix == ".html"
                and (raiz / rel).exists() else set())
        return ids_cache[rel]
    achados, externos = [], {}  # url -> [paginas]
    total_links = 0
    for rel in paginas:
        for link in coletores[rel].links:
            total_links += 1
            if link.startswith(IGNORAR_ESQUEMAS):
                continue
            if link.startswith(("http://", "https://", "//")):
                url = "https:" + link if link.startswith("//") else link
                externos.setdefault(url.split("#")[0], []).append(rel)
                continue
            alvo, frag = resolver_interno(raiz, rel, link)
            if alvo is None:
                continue
            if not (raiz / alvo).exists():
                achados.append({"tipo": "link_interno_morto", "pagina": rel,
                                "detalhe": f"{link} -> {alvo} (nao existe no repo)"})
            elif frag and alvo.endswith(".html") and frag not in ids_de(alvo):
                achados.append({"tipo": "ancora_morta", "pagina": rel,
                                "detalhe": f"{link} -> #{frag} nao existe em {alvo}"})
    inconclusivos = []
    if com_rede and externos:
        urls = sorted(externos)[:teto_externos]
        with ThreadPoolExecutor(max_workers=8) as ex:
            for url, (estado, detalhe) in zip(urls, ex.map(conferir, urls)):
                item = {"tipo": "link_externo_morto" if estado == "morto" else "inconclusivo",
                        "pagina": ", ".join(sorted(set(externos[url]))[:4]),
                        "detalhe": f"{url} — {detalhe}"}
                (achados if estado == "morto" else
                 inconclusivos if estado == "inconclusivo" else []).append(item) \
                    if estado != "ok" else None
    metricas = metricas_vivas(raiz)
    for rel in paginas:
        achados += numeros_suspeitos(rel, coletores[rel].textos, metricas)
    # dedupe estavel
    unicos, vistos = [], set()
    for a in achados:
        k = (a["tipo"], a["pagina"], a["detalhe"])
        if k not in vistos:
            vistos.add(k); unicos.append(a)
    return {"gerado_em": datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"),
            "paginas": len(paginas), "links": total_links,
            "externos_unicos": len(externos), "rede": com_rede,
            "externos_conferidos": min(len(externos), teto_externos) if com_rede else 0,
            "metricas": {k: {"aceitos": sorted(v[0]), "fonte": v[1]}
                         for k, v in metricas.items()},
            "achados": unicos, "inconclusivos": inconclusivos}


def relatorio(r):
    linhas = [MARCA, "# Cacador — links mortos e numeros velhos", "",
              f"Varredura de {r['gerado_em']}: {r['paginas']} paginas publicas, "
              f"{r['links']} links ({r['externos_unicos']} externos unicos"
              f"{'' if r['rede'] else ', rede desligada nesta corrida'}).", ""]
    if r["metricas"]:
        linhas.append("Fontes vivas dos numeros: " + "; ".join(
            f"{k}={v['aceitos']} ({v['fonte']})" for k, v in sorted(r["metricas"].items())) + ".")
        linhas.append("")
    if not r["achados"]:
        linhas.append("**Nenhum achado.** Links internos resolvem, externos respondem, "
                      "numeros batem com as fontes.")
    else:
        linhas.append(f"**{len(r['achados'])} achado(s)** — o cacador acusa, nao corrige; "
                      "quem corrige e a frente dona da pagina.")
        linhas.append("")
        for tipo in ("link_interno_morto", "ancora_morta", "link_externo_morto", "numero_velho"):
            grupo = [a for a in r["achados"] if a["tipo"] == tipo]
            if grupo:
                linhas += [f"## {tipo} ({len(grupo)})", ""]
                linhas += [f"- `{a['pagina']}` — {a['detalhe']}" for a in grupo] + [""]
    if r["inconclusivos"]:
        linhas += [f"## Inconclusivos ({len(r['inconclusivos'])}) — bloqueio provavel, nao e morte", ""]
        linhas += [f"- `{a['pagina']}` — {a['detalhe']}" for a in r["inconclusivos"]] + [""]
    return "\n".join(linhas) + "\n"


def publicar_issue(corpo, token, repo):
    """Cria ou atualiza a UNICA issue do cacador (sem spam)."""
    base = f"https://api.github.com/repos/{repo}"
    def chamar(metodo, url, dados=None):
        req = urllib.request.Request(url, method=metodo,
            data=json.dumps(dados).encode() if dados else None,
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                     "Content-Type": "application/json", "User-Agent": "Againdex-Cacador/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read() or b"{}")
    abertas = chamar("GET", f"{base}/issues?state=open&per_page=100")
    minha = next((i for i in abertas if i.get("title") == TITULO_ISSUE), None)
    if minha:
        chamar("PATCH", f"{base}/issues/{minha['number']}", {"body": corpo})
        return f"issue #{minha['number']} atualizada"
    nova = chamar("POST", f"{base}/issues", {"title": TITULO_ISSUE, "body": corpo})
    return f"issue #{nova['number']} criada"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", default=".")
    ap.add_argument("--sem-rede", action="store_true")
    ap.add_argument("--issue", action="store_true", help="cria/atualiza a issue unica")
    args = ap.parse_args()
    raiz = Path(args.raiz).resolve()
    r = cacar(raiz, com_rede=not args.sem_rede)
    destino = raiz / "cacador-links"
    destino.mkdir(exist_ok=True)
    corpo = relatorio(r)
    (destino / "RELATORIO.md").write_text(corpo, encoding="utf-8")
    (destino / "achados.json").write_text(
        json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"cacador: {r['paginas']} paginas, {r['links']} links, "
          f"{len(r['achados'])} achados, {len(r['inconclusivos'])} inconclusivos")
    if args.issue:
        token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
        if token and repo:
            print(publicar_issue(corpo, token, repo))
        else:
            print("sem GITHUB_TOKEN/GITHUB_REPOSITORY: issue pulada, relatorio gravado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
