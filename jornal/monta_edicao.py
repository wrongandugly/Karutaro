#!/usr/bin/env python3
"""
monta_edicao.py — o robo do jornal "O SEU DIA" (sala SO FAR da casa).

Monta SOZINHO a edicao do dia de nascimento pedido: le o feed
"On this day" da Wikimedia (Wikipedia pt + en), separa o que e do
ano do nascimento, e grava UMA pagina HTML em jornal/edicoes/.

    python3 jornal/monta_edicao.py [AAAA-MM-DD]

Sem argumento, usa o pedido mais novo de jornal/pedidos/*.txt
(o nome do arquivo e a data). Sem pedido, nao faz nada (sai 0).

Regras da casa:
- NENHUM fato inventado: tudo vem do feed, com link da fonte.
  Secao vazia se declara vazia ("nenhum fato registrado...").
- Sem IA, sem chave, so biblioteca padrao.
- O robo cronometra a si mesmo (busca + montagem) e carimba o
  tempo no rodape da edicao.
"""
import datetime
import html
import json
import sys
import time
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


def busca_feed(lang, mes, dia):
    url = (f"https://api.wikimedia.org/feed/v1/wikipedia/{lang}"
           f"/onthisday/all/{mes:02d}/{dia:02d}")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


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


def monta(d, feeds, segundos):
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
        "do Karutaro a partir da Wikipédia (Wikimedia). Nenhum fato "
        "foi escrito à mão.<br>"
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
    segundos = time.monotonic() - inicio
    texto, n_fatos, n_nasc = monta(d, feeds, segundos)
    saida = BASE / "edicoes" / f"{ds}.html"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(texto, encoding="utf-8")
    print(f"jornal: edicao {ds} gravada em {saida} — {n_fatos} "
          f"fato(s) de {d.year}, {n_nasc} nascimento(s), "
          f"{segundos:.1f}s de montagem")
    return 0


if __name__ == "__main__":
    sys.exit(main())
