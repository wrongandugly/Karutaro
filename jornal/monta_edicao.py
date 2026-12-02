#!/usr/bin/env python3
"""
monta_edicao.py — o robo do jornal "O SEU DIA" (sala SO FAR da casa).

Monta SOZINHO a edicao do dia de nascimento pedido:
- fatos do dia e nascimentos: feed "On this day" da Wikimedia
  (Wikipedia pt + en);
- 🎵 a musica numero 1 na Billboard Hot 100 na data: lista anual
  da Wikipedia (a Hot 100 comecou em agosto de 1958);
- 🎬 o filme numero 1 nas bilheterias dos Estados Unidos na
  semana da data: lista anual da Wikipedia.
Grava UMA pagina HTML em jornal/edicoes/.

    python3 jornal/monta_edicao.py [AAAA-MM-DD]

Sem argumento, usa o pedido mais novo de jornal/pedidos/*.txt
(o nome do arquivo e a data). Sem pedido, nao faz nada (sai 0).

Regras da casa:
- NENHUM fato inventado: tudo vem das fontes, com link. Camada
  que nao se confirma se declara vazia — nunca chuta musica
  nem filme. Cada camada falha sozinha, sem matar a edicao.
- PISO DE CONTEUDO (B9): se NENHUM dos feeds "On this day"
  (pt nem en) responder com conteudo real, a edicao NAO e
  gravada e o script sai com codigo 1. Edicao oca marcada
  pronta seria eterna (a varredura pula datas com arquivo);
  sem arquivo, a data fica pendente e a proxima varredura
  tenta de novo. Musica/filme sozinhos NAO passam no piso:
  quem ancora a edicao e o feed do dia.
- Sem IA, sem chave, so biblioteca padrao.
- Sem camada de clima: a sala pede UM gesto so (a data de
  nascimento); clima amarrado a uma cidade quebraria isso.
- O robo cronometra a si mesmo (busca + montagem) e carimba o
  tempo no rodape da edicao.
"""
import datetime
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
UA = ("KarutaroJornalBot/1.0 (robo do jornal O SEU DIA; "
      "https://wrongandugly.github.io/Karutaro/)")

MESES = ["janeiro", "fevereiro", "marco", "abril", "maio", "junho",
         "julho", "agosto", "setembro", "outubro", "novembro",
         "dezembro"]
SEMANA = ["segunda-feira", "terca-feira", "quarta-feira",
          "quinta-feira", "sexta-feira", "sabado", "domingo"]
MESES_EN = {nome: i + 1 for i, nome in enumerate(
    ["January", "February", "March", "April", "May", "June",
     "July", "August", "September", "October", "November",
     "December"])}
DATA_EN_RE = re.compile(
    r"^(January|February|March|April|May|June|July|August|"
    r"September|October|November|December)\s+(\d{1,2})"
    r"(?:,\s*(\d{4}))?$")
DTS_RE = re.compile(r"\{\{dts\|(\d{4})\|([A-Za-z]+)\|(\d{1,2})")


# ----------------------------------------------------------------
# Fontes
# ----------------------------------------------------------------
def busca_feed(lang, mes, dia):
    url = (f"https://api.wikimedia.org/feed/v1/wikipedia/{lang}"
           f"/onthisday/all/{mes:02d}/{dia:02d}")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def busca_wikitext(titulo):
    """Wikitext de uma pagina da Wikipedia EN (segue redirect).
    Devolve (titulo_real, wikitext)."""
    url = ("https://en.wikipedia.org/w/api.php?action=query"
           "&prop=revisions&rvprop=content&rvslots=main"
           "&format=json&formatversion=2&redirects=1&titles="
           + urllib.parse.quote(titulo))
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    pagina_api = data["query"]["pages"][0]
    if pagina_api.get("missing"):
        raise ValueError(f"pagina nao existe: {titulo}")
    rev = pagina_api["revisions"][0]
    return pagina_api["title"], rev["slots"]["main"]["content"]


def url_wikipedia(titulo_real):
    return ("https://en.wikipedia.org/wiki/"
            + titulo_real.replace(" ", "_"))


# ----------------------------------------------------------------
# Limpeza de wikitext (listas anuais: Billboard e bilheteria)
# ----------------------------------------------------------------
def limpa_base(wt):
    """Tira comentarios e referencias (que poluem as celulas)."""
    wt = re.sub(r"<!--.*?-->", "", wt, flags=re.S)
    # autofechantes PRIMEIRO: senao a regex de par engole um
    # <ref .../> e apaga tudo ate o proximo </ref> (a tabela junto)
    wt = re.sub(r"<ref[^>]*/>", "", wt, flags=re.I)
    wt = re.sub(r"<ref[^>]*>.*?</ref>", "", wt, flags=re.S | re.I)
    return wt


def tira_templates(s):
    """Remove {{...}} respeitando o aninhamento."""
    out = []
    depth = 0
    i = 0
    while i < len(s):
        if s.startswith("{{", i):
            depth += 1
            i += 2
        elif s.startswith("}}", i) and depth:
            depth -= 1
            i += 2
        else:
            if depth == 0:
                out.append(s[i])
            i += 1
    return "".join(out)


def resolve_links(s):
    """[[a|b]] -> b ; [[a]] -> a."""
    return re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)


def limpa_celula(s):
    s = tira_templates(s)
    s = resolve_links(s)
    s = s.replace("'''", "").replace("''", "")
    s = re.sub(r"<[^>]+>", "", s)
    return s.strip()


def separa_atributo(p):
    """Celula 'attrs|conteudo' -> 'conteudo' (o '|' de atributo e o
    primeiro fora de [[ ]] e {{ }}; wikilink nao e atributo)."""
    depth_link = 0
    depth_tpl = 0
    i = 0
    while i < len(p):
        if p.startswith("[[", i):
            depth_link += 1
            i += 2
            continue
        if p.startswith("]]", i) and depth_link:
            depth_link -= 1
            i += 2
            continue
        if p.startswith("{{", i):
            depth_tpl += 1
            i += 2
            continue
        if p.startswith("}}", i) and depth_tpl:
            depth_tpl -= 1
            i += 2
            continue
        if p[i] == "|" and depth_link == 0 and depth_tpl == 0:
            prefixo = p[:i]
            if "=" in prefixo and "[[" not in prefixo:
                return p[i + 1:]
            return p
        i += 1
    return p


def acha_tabela(wt, marcador):
    """Recorta a wikitable que contem o marcador (cabecalho)."""
    idx = wt.find(marcador)
    if idx < 0:
        return None
    ini = wt.rfind("{|", 0, idx)
    fim = wt.find("|}", idx)
    if ini < 0 or fim < 0:
        return None
    return wt[ini:fim]


def pedacos_da_tabela(tabela):
    """Linhas da tabela: lista de pedacos (um por linha logica)."""
    return re.split(r"\n\|-", tabela)


def celulas_do_pedaco(pedaco):
    """Celulas brutas (sem atributo) de um pedaco: linhas '|' e
    separador '||' (bilheteria poe a linha inteira numa linha so;
    Billboard poe uma celula por linha, com rowspan)."""
    celulas = []
    for linha in pedaco.split("\n"):
        if (linha.startswith("|") and not linha.startswith("|-")
                and not linha.startswith("|}")):
            for parte in linha[1:].split("||"):
                celulas.append(separa_atributo(parte))
    return celulas


# ----------------------------------------------------------------
# 🎵 Billboard Hot 100
# ----------------------------------------------------------------
def entradas_billboard(ano):
    """[(data, musica, artista)] da lista anual, em ordem.
    None se a pagina nao existir ou a tabela nao se deixar ler."""
    titulo = (f"List of Billboard Hot 100 number-one singles "
              f"of {ano}")
    real, wt = busca_wikitext(titulo)
    tabela = acha_tabela(limpa_base(wt), "Issue date")
    if tabela is None:
        return None, url_wikipedia(real)
    entradas = []
    musica = None
    artista = None
    for pedaco in pedacos_da_tabela(tabela):
        brutas = celulas_do_pedaco(pedaco)
        limpas = [limpa_celula(c) for c in brutas]
        data = None
        nova_musica = None
        novo_artista = None
        for i, c in enumerate(limpas):
            m = DATA_EN_RE.match(c)
            if m and data is None:
                data = datetime.date(int(m.group(3) or ano),
                                     MESES_EN[m.group(1)],
                                     int(m.group(2)))
                continue
            q = re.search(r'"([^"]+)"', c)
            if q and nova_musica is None:
                nova_musica = q.group(1).strip()
                for c2 in limpas[i + 1:]:
                    if c2:
                        novo_artista = c2
                        break
        if nova_musica:
            musica, artista = nova_musica, novo_artista
        if data is not None and musica:
            entradas.append((data, musica, artista))
    entradas.sort(key=lambda e: e[0])
    if len(entradas) < 12:
        return None, url_wikipedia(real)
    return entradas, url_wikipedia(real)


def camada_musica(d):
    """(musica, artista, url_fonte) ou None — sem palpite."""
    if d.year < 1958:  # a Hot 100 comecou em agosto de 1958
        return None
    entradas, url = entradas_billboard(d.year)
    if not entradas:
        return None
    atual = None
    for data, musica, artista in entradas:
        if data <= d:
            atual = (musica, artista)
        else:
            break
    if atual is None:
        # nasceu antes da 1a lista do ano: vale a ultima do ano
        # anterior (o reinado atravessa a virada)
        if d.year - 1 < 1958:
            return None
        anteriores, _ = entradas_billboard(d.year - 1)
        if not anteriores:
            return None
        musica, artista = anteriores[-1][1], anteriores[-1][2]
        atual = (musica, artista)
    return atual[0], atual[1], url


# ----------------------------------------------------------------
# 🎬 Bilheteria dos Estados Unidos
# ----------------------------------------------------------------
def entradas_bilheteria(ano):
    """[(data_fim_de_semana, filme)] da lista anual, em ordem.
    None se a pagina nao existir ou a tabela nao se deixar ler."""
    titulo = (f"List of {ano} box office number-one films "
              f"in the United States")
    real, wt = busca_wikitext(titulo)
    tabela = acha_tabela(limpa_base(wt), "Weekend end date")
    if tabela is None:
        return None, url_wikipedia(real)
    entradas = []
    filme = None
    for pedaco in pedacos_da_tabela(tabela):
        m = DTS_RE.search(pedaco)
        if not m:
            continue
        fim = datetime.date(int(m.group(1)),
                            MESES_EN[m.group(2)],
                            int(m.group(3)))
        brutas = celulas_do_pedaco(pedaco)
        if len(brutas) >= 3:
            cand = limpa_celula(brutas[2])
            # celula de filme: nao e cifra ($) nem numero puro;
            # quando falta (rowspan), quem aparece ai e a cifra
            if cand and not cand.startswith("$") \
                    and not cand.isdigit():
                filme = cand
        if filme:
            entradas.append((fim, filme))
    entradas.sort(key=lambda e: e[0])
    if len(entradas) < 26:
        return None, url_wikipedia(real)
    return entradas, url_wikipedia(real)


def camada_cinema(d):
    """(filme, url_fonte) ou None — sem palpite. A semana da data
    e a do primeiro fim de semana que termina nela ou depois."""
    entradas, url = entradas_bilheteria(d.year)
    if not entradas:
        return None
    for fim, filme in entradas:
        if fim >= d:
            return filme, url
    # data depois do ultimo fim de semana do ano: a semana fecha
    # na lista do ano seguinte
    try:
        seguintes, url2 = entradas_bilheteria(d.year + 1)
    except Exception:
        seguintes = None
    if seguintes:
        return seguintes[0][1], url2
    # senao, se a data esta colada no fim do ano (ate 6 dias do
    # ultimo fim de semana), o filme da ultima semana vale
    if (d - entradas[-1][0]).days <= 6:
        return entradas[-1][1], url
    return None


# ----------------------------------------------------------------
# Feed "On this day" (fatos e nascimentos) — como ja era
# ----------------------------------------------------------------
def pagina(item):
    pags = item.get("pages") or []
    return pags[0] if pags else {}


def url_de(item):
    p = pagina(item)
    return ((p.get("content_urls") or {}).get("desktop") or {}
            ).get("page")


def chave_de(item):
    """Identidade pra deduplicar pt x en: o item do Wikidata da
    primeira pagina; sem ele, o texto normalizado."""
    p = pagina(item)
    if p.get("wikibase_item"):
        return "wd:" + p["wikibase_item"]
    return "tx:" + (item.get("text") or "").strip().lower()


def nome_de(item):
    p = pagina(item)
    tit = (p.get("titles") or {}).get("normalized")
    if tit:
        return tit
    return (item.get("text") or "").split(",")[0].strip()


def descricao_de(item):
    return (pagina(item).get("description") or "").strip()


def junta(feeds, secao, ano=None):
    """Junta pt + en deduplicado (pt vence: a edicao e pt-BR)."""
    vistos = {}
    for lang in ("pt", "en"):
        for item in (feeds.get(lang) or {}).get(secao) or []:
            if ano is not None and item.get("year") != ano:
                continue
            vistos.setdefault(chave_de(item), item)
    return list(vistos.values())


def item_html(texto, url, extra=""):
    t = html.escape(texto.strip())
    link = ""
    if url:
        link = (f' <a href="{html.escape(url, quote=True)}">'
                f"(Wikipédia)</a>")
    return f"<li>{t}{extra}{link}</li>"


def feed_com_conteudo(feed):
    """True se o feed respondeu com conteudo real: alguma secao
    (events/selected/births/...) com pelo menos um item de
    verdade (dict com texto ou paginas). Feed vazio, erro ou
    secoes vazias nao contam."""
    if not isinstance(feed, dict):
        return False
    for secao in feed.values():
        if isinstance(secao, list):
            for item in secao:
                if isinstance(item, dict) and (
                        item.get("text") or item.get("pages")):
                    return True
    return False


def piso_conteudo_ok(feeds):
    """Piso minimo da edicao (B9): o feed pt OU o en respondeu
    com conteudo real."""
    return any(feed_com_conteudo(feeds.get(lang))
               for lang in ("pt", "en"))


# ----------------------------------------------------------------
# Montagem da edicao
# ----------------------------------------------------------------
def monta(d, feeds, musica, cinema, segundos):
    ano = d.year
    fatos_ano = junta(feeds, "events", ano)
    # "selected" do feed tambem sao eventos curados do dia
    sel_ano = [e for e in junta(feeds, "selected") if e.get("year") == ano]
    chaves = {chave_de(e) for e in fatos_ano}
    fatos_ano += [e for e in sel_ano if chave_de(e) not in chaves]
    nascimentos = junta(feeds, "births", ano)
    outros = [e for e in junta(feeds, "events") if e.get("year") != ano]
    outros += [e for e in junta(feeds, "selected")
               if e.get("year") != ano]
    vistos = set()
    pool = []
    for e in outros:
        k = chave_de(e)
        if k not in vistos:
            vistos.add(k)
            pool.append(e)
    # notavel = tem pagina e e bem ligado (mais paginas primeiro)
    pool.sort(key=lambda e: len(e.get("pages") or []), reverse=True)
    outros3 = pool[:3]

    dia_semana = SEMANA[d.weekday()]
    data_extenso = f"{d.day} de {MESES[d.month - 1]} de {ano}"
    seg_txt = f"{segundos:.1f}".replace(".", ",")

    linhas = []
    linhas.append("<!DOCTYPE html>")
    linhas.append('<html lang="pt-BR"><head><meta charset="utf-8">')
    linhas.append('<meta name="viewport" content="width=device-width, '
                  'initial-scale=1">')
    linhas.append(f"<title>O SEU DIA — {data_extenso}</title>")
    linhas.append("""<style>
body{background:#f7f2e7;color:#1c1a17;font-family:Georgia,'Times New Roman',serif;margin:0;padding:16px}
.jornal{max-width:640px;margin:0 auto;background:#fffdf6;border:1px solid #d8d0ba;padding:24px 20px 18px;box-shadow:0 1px 6px rgba(0,0,0,.12)}
h1{text-align:center;font-size:2.1em;letter-spacing:.14em;margin:.1em 0 .05em}
.sub{text-align:center;font-variant:small-caps;letter-spacing:.08em;border-top:3px double #1c1a17;border-bottom:1px solid #1c1a17;padding:.35em 0;margin:.4em 0 1em}
h2{font-size:1.15em;border-bottom:1px solid #b9b09a;padding-bottom:.2em;margin:1.2em 0 .5em;text-transform:uppercase;letter-spacing:.05em}
ul{margin:.3em 0 .8em;padding-left:1.2em;line-height:1.5}
a{color:#6b4e12}
.vazio{font-style:italic;color:#555}
.rodape{border-top:1px solid #b9b09a;margin-top:1.4em;padding-top:.6em;font-size:.82em;color:#555;line-height:1.5}
</style></head><body><div class="jornal">""")
    linhas.append("<h1>O SEU DIA</h1>")
    linhas.append(f'<p class="sub">{data_extenso} — {dia_semana}</p>')

    linhas.append(f"<h2>Naquele dia ({ano})</h2>")
    if fatos_ano:
        linhas.append("<ul>")
        for e in fatos_ano:
            linhas.append(item_html(e.get("text") or "", url_de(e)))
        linhas.append("</ul>")
    else:
        linhas.append('<p class="vazio">Nenhum fato registrado '
                      "exatamente nesse dia nas fontes.</p>")

    linhas.append("<h2>Nasceram com você</h2>")
    if nascimentos:
        linhas.append("<ul>")
        for b in nascimentos:
            desc = descricao_de(b)
            extra = (f" — {html.escape(desc)}"
                     if desc and desc.lower()
                     not in (b.get('text') or '').lower() else "")
            linhas.append(item_html(b.get("text") or nome_de(b),
                                    url_de(b), extra))
        linhas.append("</ul>")
    else:
        linhas.append('<p class="vazio">Nenhum nascimento registrado '
                      "nesse dia e ano nas fontes.</p>")

    linhas.append("<h2>🎵 Nº 1 nas paradas</h2>")
    if musica:
        cancao, artista_m, url_m = musica
        texto_m = (f"Na <b>Billboard Hot 100</b> dos Estados Unidos, "
                   f"a música nº 1 era <b>“{html.escape(cancao)}”</b>")
        if artista_m:
            texto_m += f", de <b>{html.escape(artista_m)}</b>"
        texto_m += "."
        if url_m:
            texto_m += (f' <a href="{html.escape(url_m, quote=True)}">'
                        f"(Wikipédia)</a>")
        linhas.append(f"<p>{texto_m}</p>")
    elif ano < 1958:
        linhas.append('<p class="vazio">A Billboard Hot 100 só '
                      "começou em agosto de 1958 — antes disso, "
                      "não há nº 1 por aqui.</p>")
    else:
        linhas.append('<p class="vazio">A lista da Billboard desse '
                      "ano não pôde ser confirmada nas fontes.</p>")

    linhas.append("<h2>🎬 Sucesso no cinema</h2>")
    if cinema:
        filme, url_c = cinema
        texto_c = (f"Na semana do seu nascimento, o filme nº 1 nas "
                   f"bilheterias dos <b>Estados Unidos</b> era "
                   f"<b>“{html.escape(filme)}”</b>.")
        if url_c:
            texto_c += (f' <a href="{html.escape(url_c, quote=True)}">'
                        f"(Wikipédia)</a>")
        linhas.append(f"<p>{texto_c}</p>")
    else:
        linhas.append('<p class="vazio">A lista de bilheteria desse '
                      "ano não pôde ser confirmada nas fontes.</p>")

    linhas.append("<h2>Nesse dia, em outros anos</h2>")
    if outros3:
        linhas.append("<ul>")
        for e in outros3:
            texto = f"({e.get('year')}) {e.get('text') or ''}"
            linhas.append(item_html(texto, url_de(e)))
        linhas.append("</ul>")
    else:
        linhas.append('<p class="vazio">Nada registrado nas fontes.</p>')

    linhas.append(
        '<p class="rodape">Edição montada automaticamente pelo robô '
        "do Karutaro a partir da Wikipédia (Wikimedia): fatos do "
        "dia, a lista da Billboard Hot 100 e a bilheteria dos "
        "Estados Unidos. Nenhum fato foi escrito à mão.<br>"
        f"⏱ Montada pelo robô em {seg_txt} segundos "
        "(busca nas fontes + montagem).</p>")
    linhas.append("</div></body></html>")
    return "\n".join(linhas) + "\n", len(fatos_ano), len(nascimentos)


def main():
    inicio = time.monotonic()
    if len(sys.argv) > 1:
        ds = sys.argv[1].strip()
    else:
        pedidos = sorted((BASE / "pedidos").glob("*.txt"))
        if not pedidos:
            print("jornal: nenhum pedido em jornal/pedidos — "
                  "nada a montar")
            return 0
        ds = pedidos[-1].stem.strip()
    d = datetime.date.fromisoformat(ds)
    feeds = {}
    for lang in ("pt", "en"):
        try:
            feeds[lang] = busca_feed(lang, d.month, d.day)
        except Exception as exc:  # fonte fora do ar: segue com a outra
            print(f"jornal: feed {lang} falhou: {exc}")
            feeds[lang] = {}
    if not piso_conteudo_ok(feeds):
        # B9: abaixo do piso NAO grava edicao nenhuma e sai != 0.
        # Sem arquivo no disco, a varredura deixa a data pendente
        # (e conta a tentativa); a proxima varredura tenta de novo.
        print("jornal: piso de conteudo nao atingido — feeds pt "
              "e en sem conteudo real; edicao NAO gravada, data "
              "fica pendente pra proxima tentativa")
        return 1
    # cada camada nova falha sozinha, sem matar a edicao
    try:
        musica = camada_musica(d)
    except Exception as exc:
        print(f"jornal: camada de musica falhou: {exc}")
        musica = None
    try:
        cinema = camada_cinema(d)
    except Exception as exc:
        print(f"jornal: camada de cinema falhou: {exc}")
        cinema = None
    segundos = time.monotonic() - inicio
    texto, n_fatos, n_nasc = monta(d, feeds, musica, cinema, segundos)
    saida = BASE / "edicoes" / f"{ds}.html"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(texto, encoding="utf-8")
    print(f"jornal: edicao {ds} gravada em {saida} — {n_fatos} "
          f"fato(s) de {d.year}, {n_nasc} nascimento(s), "
          f"musica: {musica[0] if musica else '—'}, "
          f"filme: {cinema[0] if cinema else '—'}, "
          f"{segundos:.1f}s de montagem")
    return 0


if __name__ == "__main__":
    sys.exit(main())
