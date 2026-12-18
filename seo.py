#!/usr/bin/env python3
"""SEO + GEO da Againdex — registro único + aplicador idempotente (13/12/2026).

Uma obra só: canonical, hreflang PT/EN/JP + x-default, meta description
nativa, Open Graph + Twitter card com a capa aprovada da sala, JSON-LD
básico e sitemap gerado. Quem regenera página (gerador de língua,
montador, robô) não reverte: o workflow seo.yml reaplica em push e
diariamente, e teste_seo.py (vigia) falha se página pública nascer
sem SEO ou fora deste registro.

Uso: python3 seo.py aplicar   # reescreve o bloco SEO de cada página
     python3 seo.py sitemap   # regenera sitemap.xml
     python3 seo.py conferir  # só relata divergência, não escreve
"""
import html as _html
import json
import os
import re
import sys

import menu as _menu
import pwa_salas as _pwa

RAIZ = os.path.dirname(os.path.abspath(__file__))
BASE = "https://wrongandugly.github.io/Karutaro/"
ICONE = BASE + "icons/icon-512.png"
CAPA = BASE + "casa/capas/"

# grupo: (chave, {língua: caminho}, imagem OG, {língua: descrição} ou None
# p/ manter a descrição nativa que a página já tem)
GRUPOS = [
    ("casa", {"pt": "casa/index.html", "en": "casa/en/index.html",
              "ja": "casa/ja/index.html"}, CAPA + "can-cant.webp", {
        "pt": "A casa da Againdex: salas de dado verificado sobre o Japão real — pode ou não pode, quanto custa, o céu agora — em português, inglês e japonês.",
        "en": "The Againdex house: rooms of verified data about the real Japan — can or can't, how much, the sky now — in Portuguese, English and Japanese.",
        "ja": "Againdexの家：本物の日本を確かめたデータの部屋。できる・できない、いくら、いまの空。ポルトガル語・英語・日本語で。"}),
    ("weatherfit", {"pt": "casa/weatherfit.html", "en": "casa/en/weatherfit.html",
                    "ja": "casa/ja/weatherfit.html"}, CAPA + "weatherfit.webp", {
        "pt": "O bom-dia da casa: tempo com hora, sensação térmica, cachorro, pesca e o resto do dia — dica útil lida do tempo na hora, com selo e fonte.",
        "en": "The house's good morning: rain with an hour on it, feels-like up front, dog, fishing and the rest of the day — a useful tip read from the weather right now, sealed and sourced.",
        "ja": "家の「おはよう」：何時に雨か、体感温度、犬の散歩、釣り、そして今日の残り。いまの天気から読んだ役立つヒントに、印と出典付き。"}),
    ("cards", {"pt": "casa/cards/index.html", "en": "casa/en/cards/index.html",
               "ja": "casa/ja/cards/index.html"}, CAPA + "collect-it.webp", None),
    ("contador", {"pt": "casa/contador/index.html", "en": "casa/en/contador/index.html",
                  "ja": "casa/ja/contador/index.html"}, CAPA + "count-it.webp", None),
    ("timer", {"pt": "casa/timer/index.html", "en": "casa/en/timer/index.html",
               "ja": "casa/ja/timer/index.html"}, CAPA + "time-it.webp", None),
    ("garra", {"pt": "casa/garra/index.html", "en": "casa/en/garra/index.html",
               "ja": "casa/ja/garra/index.html"}, CAPA + "claw-machine.webp", {
        "pt": "Máquina de garra sem ilusão: responde 3 perguntas e descobre depois de quanto o prêmio costuma sair — mini ¥1.500–3.000, pelúcia grande ¥3.500–6.000, cápsula cara ¥8.000–20.000 em jogadas, faixa típica de operadores e fabricantes, estimativa declarada — com dicas pra aumentar a chance. Matemática no aparelho, sem IA.",
        "en": "Claw machine, no illusion: answer 3 questions and see how much usually goes in before the prize drops — minis ¥1,500–3,000, big plushies ¥3,500–6,000, pricey capsules ¥8,000–20,000 in plays, typical ranges from operators and makers, declared as estimates — plus tips that raise your chance. Math on your device, no AI.",
        "ja": "クレーンゲームの現実：3つの質問に答えると、景品がだいたいいくら入れた頃に取れるかが分かります。ミニ¥1,500〜¥3,000、大きいぬいぐるみ¥3,500〜¥6,000、高いカプセル¥8,000〜¥20,000。運営者やメーカーの目安で、推定として明示。確率を上げるコツつき。計算は端末の中だけ、AIなし。"}),
    ("pet", {"pt": "casa/pet/index.html", "en": "casa/en/pet/index.html",
             "ja": "casa/ja/pet/index.html"}, CAPA + "can-my-dog-come.webp", None),
    ("gaste", {"pt": "casa/gaste-salario/index.html", "en": "casa/en/gaste-salario/index.html",
               "ja": "casa/ja/gaste-salario/index.html"}, CAPA + "spend-your-salary.webp", None),
    ("cesta", {"pt": "cesta/index.html", "en": "cesta/en/index.html",
               "ja": "cesta/ja/index.html"}, CAPA + "how-much.webp", {
        "pt": "Quanto tá a cesta da vida no Japão hoje: preços reais com fonte e data, item por item, sem chute.",
        "en": "How much the basket of life costs in Japan today: real prices with source and date, item by item, no guessing.",
        "ja": "今、日本の暮らしの買い物かごはいくら？出典と日付つきの本物の価格を、品目ごとに。推測なし。"}),
    ("vale", {"pt": "casa/vale-laudo2.html", "en": "casa/en/vale-laudo2.html",
              "ja": "casa/ja/vale-laudo2.html"}, CAPA + "how-much.webp", {
        "pt": "Quanto vale o seu usado no Japão: laudo de revenda com preços conferidos, fonte e data — e o que a fonte não diz, dito.",
        "en": "What your used item is worth in Japan: a resale report with checked prices, source and date — and what the source doesn't say, said out loud.",
        "ja": "日本で中古はいくらの価値？出典と日付つきで確かめた価格の査定レポート。出典にないことは、ないと言います。"}),
    ("listas", {"pt": "casa/listas/index.html", "en": "casa/en/weekly-lists/index.html",
                "ja": "casa/ja/weekly-lists/index.html"}, CAPA + "weekly-lists.webp", {
        "pt": "Cinco listas cortadas do banco provado da Againdex: Tóquio tem 1 michi-no-eki e Hokkaido 128; dormir no carro onde é oficial e onde é proibido por escrito; tatuagem no onsen; o leite 77% mais caro em Naha; a carta de ¥1,69 milhão que virou ¥663 mil. Cada número com fonte e data.",
        "en": "Five lists cut from the Againdex proven bank: Tokyo has 1 michi-no-eki and Hokkaido 128; sleeping in the car where it is official and where it is banned in writing; tattoos at onsen; milk 77% pricier in Naha; the ¥1.69 million card that became ¥663k. Every number with source and date.",
        "ja": "Againdexの確かめたデータから切り出した5つのリスト：東京の道の駅は1つ、北海道は128。車中泊が公式な場所と書面で禁止の場所。温泉のタトゥー。那覇の牛乳は77%高い。169万円のカードが66万3千円に。すべての数字に出典と日付つき。"}),
    ("listas-arquivo", {"pt": "casa/listas/arquivo-banhos.html",
                        "en": "casa/en/weekly-lists/bath-archive.html",
                        "ja": "casa/ja/weekly-lists/bath-archive.html"},
     CAPA + "weekly-lists.webp", {
        "pt": "Arquivo declarado das cinco listas geradas das 132 fichas de banho da Againdex em 11/12/2026: banho privativo, tatuagem com adesivo, café com chuveiro grátis, banho até ¥650 e fora de hora. Cada item com trecho, fonte e data.",
        "en": "Declared archive of the five lists generated from the Againdex 132 bath cards on Dec 11, 2026: private baths, tattoo stickers, free-shower cafés, baths up to ¥650 and off-hours baths. Every item with passage, source and date.",
        "ja": "Againdexの132のお風呂カードから2026年12月11日に生成した5つのリストの宣言済みアーカイブ：貸切風呂、タトゥーとシール、シャワー無料カフェ、650円までのお風呂、時間外のお風呂。各項目に引用文・出典・日付つき。"}),
    ("ceu", {"pt": "casa/ceu-cenas.html", "en": "casa/en/the-sky-now/index.html",
             "ja": "casa/ja/the-sky-now/index.html"}, CAPA + "the-sky-now.webp", {
        "pt": "O céu agora: aviões sobre o Japão e o mundo, lidos de verdade a cada poucos minutos, com a idade da leitura escrita.",
        "en": "The sky now: planes over Japan and the world, really read every few minutes, with the age of the reading written on the page.",
        "ja": "いまの空：日本と世界の上を飛ぶ飛行機を数分ごとに本当に読み取り、読み取り時刻も明記。"}),
    ("banhos", {"pt": "diretorio/banhos.html", "en": "diretorio/en/banhos.html",
                "ja": "diretorio/ja/banhos.html"}, CAPA + "can-cant.webp", {
        "pt": "Banhos no Japão com veredito: onsen de uso diurno, tatuagem pode ou não pode, banho privativo e preço — cada fato com fonte e data.",
        "en": "Baths in Japan with a verdict: day-use onsen, tattoo can or can't, private baths and prices — every fact with source and date.",
        "ja": "日本の温泉に判定つき：日帰り入浴、タトゥー可否、貸切風呂、料金。すべての事実に出典と日付。"}),
    ("estacoes", {"pt": "diretorio/michi-no-eki.html", "en": "diretorio/en/michi-no-eki.html",
                  "ja": "diretorio/ja/michi-no-eki.html"}, CAPA + "can-cant.webp", {
        "pt": "As 1.234 michi-no-eki do Japão com veredito: pode dormir no carro, tem banho, abre até que horas — fonte e data em cada ficha.",
        "en": "Japan's 1,234 michi-no-eki roadside stations with a verdict: can you sleep in the car, is there a bath, how late it opens — source and date on every card.",
        "ja": "全国1,234の道の駅に判定つき：車中泊できるか、お風呂はあるか、何時まで開いているか。各カードに出典と日付。"}),
    ("duelo", {"pt": "casa/duelo.html", "en": "casa/en/duelo/index.html",
               "ja": "casa/ja/duelo/index.html"}, ICONE, {
        "pt": "Duelo de escolhas rápidas: dois lados, um toque, e o seu perfil aparece no fim. Jogo da casa Againdex.",
        "en": "A quick-choice duel: two sides, one tap, and your profile shows at the end. A game from the Againdex house.",
        "ja": "素早い二択の対決：両側から一つをタップ、最後にあなたの傾向が出ます。Againdexの家のゲーム。"}),
    ("this-or-that", {"pt": "casa/this-or-that/index.html",
                      "en": "casa/en/this-or-that/index.html",
                      "ja": "casa/ja/this-or-that/index.html"}, ICONE, None),
    ("survive", {"pt": "casa/survive-tokyo/index.html",
                 "en": "casa/en/survive-tokyo/index.html",
                 "ja": "casa/ja/survive-tokyo/index.html"}, ICONE, None),
    ("sofar", {"pt": "casa/sofar.html", "en": "casa/en/so-far/index.html",
               "ja": "casa/ja/so-far/index.html"}, ICONE, None),
    ("carta", {"pt": "casa/carta/index.html", "en": "casa/en/sunday-letter/index.html",
               "ja": "casa/ja/sunday-letter/index.html"}, ICONE, None),
    ("karutaro", {"pt": "index.html", "en": "casa/en/karutaro/index.html",
                  "ja": "casa/ja/karutaro/index.html"}, ICONE, {
        "pt": "O Karutaro caça o que você procura nas lojas de usados do Japão: você pede uma vez, ele continua olhando e ranqueia o que cabe.",
        "en": "Karutaro hunts what you're looking for in Japanese used shops: you ask once, he keeps looking and ranks what fits.",
        "ja": "カルタロは日本の古物店で探し物を狩ります：一度頼めば、探し続けて合うものを順位づけ。"}),
    ("placar", {"pt": "jvgt/placar.html", "en": "casa/en/placar/index.html",
                "ja": "casa/ja/placar/index.html"}, ICONE, None),
    ("instalar", {"pt": "casa/instalar/index.html", "en": "casa/instalar/en/index.html",
                  "ja": "casa/instalar/ja/index.html"}, ICONE, None),
    ("empresa", {"en": "empresa/index.html", "ja": "empresa/ja/index.html"}, ICONE, None),
    ("empresa-terms", {"en": "empresa/terms.html", "ja": "empresa/ja/terms.html"}, ICONE, None),
    ("empresa-privacy", {"en": "empresa/privacy.html", "ja": "empresa/ja/privacy.html"}, ICONE, None),
    ("empresa-legal", {"en": "empresa/legal.html", "ja": "empresa/ja/legal.html"}, ICONE, None),
    ("bem-vindo", {"pt": "bem-vindo/index.html"}, ICONE, None),
    ("documentos", {"en": "documentos/index.html"}, ICONE, None),
    ("documentos-placar", {"en": "documentos/placar.html"}, ICONE, {
        "en": "Scoreboard of the document-traps exam: how models handle planted contradictions, expired dates and information the document never gave."}),
    ("exemplo-relatorio", {"en": "empresa/exemplo-relatorio.html"}, ICONE, {
        "en": "A real example of an Againdex exam report: invention measured against field-verified facts, errors shown without leaking the answer key."}),
    ("baby-map", {"ja": "casa/baby-map.html"}, ICONE, {
        "ja": "生まれる日本、亡くなる日本：自治体ごとの出生と死亡を、公式統計の出典つきで地図に。"}),
    ("ski", {"pt": "casa/ski.html"}, ICONE, {
        "pt": "Estações de esqui do Japão na casa Againdex: o que se sabe de cada uma, com fonte e data."}),
]

# páginas aposentadas: viram redirecionamento, fora do sitemap
REDIRECIONA = {
    "casa/michi-no-eki.html": "diretorio/michi-no-eki.html",
    "casa/banho.html": "diretorio/banhos.html",
    "casa/lista-mock.html": "casa/listas/",
    "casa/gacha/index.html": "casa/garra/",
    "casa/en/gacha/index.html": "casa/en/garra/",
    "casa/ja/gacha/index.html": "casa/ja/garra/",
}
# públicas mas fora do índice (ferramenta/mock), com noindex
SEM_INDICE = {
    "empresa/chave.html": "Deposit page for a client's API key during an Againdex exam run. The key is used only for the run and deleted after.",
    "casa/vale-mapa.html": "Formato mapa do QUANTO VALE? em teste, com dados reais. A sala oficial é o laudo de revenda.",
}

PAGINAS = {}   # caminho -> (grupo, língua, imagem, descrição do registro|None)
for _chave, _langs, _img, _descs in GRUPOS:
    for _lang, _path in _langs.items():
        PAGINAS[_path] = (_chave, _lang, _img, (_descs or {}).get(_lang))
GRUPO_DE = {c: langs for c, langs, _i, _d in GRUPOS}
LOCALE = {"pt": "pt_BR", "en": "en_US", "ja": "ja_JP"}
HREFLANG = {"pt": "pt-BR", "en": "en", "ja": "ja"}


def url_de(path):
    if path == "index.html":
        return BASE
    if path.endswith("/index.html"):
        return BASE + path[: -len("index.html")]
    return BASE + path


def _esc(s):
    return _html.escape(s, quote=True)


def bloco(path, titulo, desc):
    """Bloco SEO completo da página (sem a meta description duplicada)."""
    chave, lang, img, _ = PAGINAS[path]
    url = url_de(path)
    langs = GRUPO_DE[chave]
    linhas = ["<!-- SEO AGAINDEX (seo.py) -->",
              f'<meta name="description" content="{_esc(desc)}">',
              f'<link rel="canonical" href="{url}">']
    if len(langs) > 1:
        for lg in ("pt", "en", "ja"):
            if lg in langs:
                linhas.append(f'<link rel="alternate" hreflang="{HREFLANG[lg]}" '
                              f'href="{url_de(langs[lg])}">')
        padrao = langs.get("en") or langs.get("pt") or next(iter(langs.values()))
        linhas.append(f'<link rel="alternate" hreflang="x-default" '
                      f'href="{url_de(padrao)}">')
    linhas += [
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="AGAINDEX">',
        f'<meta property="og:title" content="{_esc(titulo)}">',
        f'<meta property="og:description" content="{_esc(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{img}">',
        f'<meta property="og:locale" content="{LOCALE[lang]}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{_esc(titulo)}">',
        f'<meta name="twitter:description" content="{_esc(desc)}">',
        f'<meta name="twitter:image" content="{img}">',
    ]
    if chave in ("casa", "empresa"):
        dados = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebSite", "name": "AGAINDEX", "url": url_de("casa/index.html"),
             "inLanguage": ["pt-BR", "en", "ja"]},
            {"@type": "Organization", "name": "Againdex",
             "url": url_de("empresa/index.html"), "logo": ICONE}]}
        linhas.append('<script type="application/ld+json">'
                      + json.dumps(dados, ensure_ascii=False) + "</script>")
    linhas.append("<!-- /SEO AGAINDEX -->")
    return "\n".join(linhas)


def _titulo_desc(html, path):
    m = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    titulo = re.sub(r"\s+", " ", _html.unescape(m.group(1))).strip() if m else "AGAINDEX"
    desc = PAGINAS[path][3]
    if not desc:
        m = (re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"',
                       html, re.S | re.I)
             or re.search(r'<meta[^>]+content="([^"]*)"[^>]+name="description"',
                          html, re.S | re.I))
        desc = re.sub(r"\s+", " ", _html.unescape(m.group(1))).strip() if m else None
    return titulo, desc


def aplicar_html(html, path):
    """Troca qualquer SEO antigo pelo bloco do registro. Idempotente."""
    html = _menu.aplicar_html(html, path)  # menu v3: topo limpo, Empresas destacado
    html = _pwa.aplicar_html(html, path)  # manifesto da sala (casa separada)
    titulo, desc = _titulo_desc(html, path)
    if not desc:
        raise ValueError(f"{path}: sem descrição no registro nem na página")
    html = re.sub(r"<!-- SEO AGAINDEX.*?<!-- /SEO AGAINDEX -->\n?", "", html, flags=re.S)
    html = re.sub(r'<meta[^>]+(?:name|property)=["\'](?:description|og:[^"\']+|twitter:[^"\']+)["\'][^>]*>\n?',
                  "", html, flags=re.I)
    html = re.sub(r'<link[^>]+rel=["\'](?:canonical|alternate)["\'][^>]*>\n?', "", html, flags=re.I)
    html = re.sub(r"<!-- GEO AGAINDEX.*?<!-- /GEO AGAINDEX -->\n?", "", html, flags=re.S)
    geo_bloco = bloco_geo(path, desc)
    if "</body>" in html:
        html = html.replace("</body>", geo_bloco + "\n</body>", 1)
    else:
        html = html + "\n" + geo_bloco + "\n"
    novo = bloco(path, titulo, desc)
    if "</title>" in html:
        return html.replace("</title>", "</title>\n" + novo, 1)
    return html.replace("</head>", novo + "\n</head>", 1)


def pagina_redireciona(destino_rel, path=""):
    url = BASE + destino_rel
    lang = "en" if "/en/" in path else "ja" if "/ja/" in path else "pt-BR"
    titulo = {"en": "AGAINDEX — this room moved",
              "ja": "AGAINDEX — この部屋は引っ越しました"}.get(lang, "AGAINDEX — mudou de endereço")
    texto = {"en": "This room moved:",
             "ja": "この部屋は引っ越しました："}.get(lang, "Esta sala mudou de endereço:")
    return (f"<!DOCTYPE html>\n<html lang=\"{lang}\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            f"<title>{titulo}</title>\n"
            f"<link rel=\"canonical\" href=\"{url}\">\n"
            f"<meta http-equiv=\"refresh\" content=\"0; url={url}\">\n"
            "<meta name=\"robots\" content=\"noindex\">\n</head>\n<body>\n"
            f"<p>{texto} <a href=\"{url}\">{url}</a></p>\n"
            "</body>\n</html>\n")


def pagina_sem_indice(html, path):
    titulo, _ = _titulo_desc(html, path) if path in PAGINAS else (
        (re.search(r"<title>(.*?)</title>", html, re.S | re.I) or [None, "AGAINDEX"])[1], None)
    titulo = re.sub(r"\s+", " ", _html.unescape(str(titulo))).strip()
    desc = SEM_INDICE[path]
    html = re.sub(r"<!-- SEO AGAINDEX.*?<!-- /SEO AGAINDEX -->\n?", "", html, flags=re.S)
    html = re.sub(r'<meta[^>]+(?:name|property)=["\'](?:description|robots|og:[^"\']+|twitter:[^"\']+)["\'][^>]*>\n?',
                  "", html, flags=re.I)
    html = re.sub(r'<link[^>]+rel=["\'](?:canonical|alternate)["\'][^>]*>\n?', "", html, flags=re.I)
    bloco_si = ("<!-- SEO AGAINDEX (seo.py) -->\n"
                f'<meta name="description" content="{_esc(desc)}">\n'
                '<meta name="robots" content="noindex">\n'
                f'<link rel="canonical" href="{url_de(path)}">\n'
                "<!-- /SEO AGAINDEX -->")
    return html.replace("</title>", "</title>\n" + bloco_si, 1)


def sitemap():
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
              'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for chave, langs, _img, _d in GRUPOS:
        for lang in ("pt", "en", "ja"):
            if lang not in langs:
                continue
            linhas.append("<url>")
            linhas.append(f"<loc>{url_de(langs[lang])}</loc>")
            if len(langs) > 1:
                for lg in ("pt", "en", "ja"):
                    if lg in langs:
                        linhas.append(f'<xhtml:link rel="alternate" hreflang="{HREFLANG[lg]}" '
                                      f'href="{url_de(langs[lg])}"/>')
                padrao = langs.get("en") or langs.get("pt")
                linhas.append(f'<xhtml:link rel="alternate" hreflang="x-default" '
                              f'href="{url_de(padrao)}"/>')
            linhas.append("</url>")
    linhas.append("</urlset>")
    return "\n".join(linhas) + "\n"


# --- GEO: ser citado, nao treinar modelo de graca (13/12/2026) ---
# Decisao do Fabricio: citação aberta, treino fechado. Nomes conferidos
# na documentacao de cada operador em 13/12/2026.
CITACAO_ABERTA = ["OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot",
                  "Claude-User", "PerplexityBot", "Perplexity-User",
                  "Googlebot", "Bingbot", "Applebot", "meta-webindexer",
                  "meta-externalfetcher", "facebookexternalhit",
                  "Amzn-SearchBot", "Amzn-User"]
TREINO_FECHADO = ["GPTBot", "ClaudeBot", "Google-Extended",
                  "Applebot-Extended", "CCBot", "meta-externalagent",
                  "Amazonbot", "Bytespider", "__usage_ai-training"]

def robots():
    linhas = ["# Againdex — citação aberta, treino fechado (decisão de 13/12/2026)",
              "# Robô de busca/citação: bem-vindo, cite com link.",
              "# Robô de treino: o dado verificado é o produto; sem licença, não treina.",
              "# Nota: robots.txt só manda na raiz do domínio. Enquanto a casa",
              "# mora em subcaminho do github.io, isto vale como declaração e",
              "# passa a valer como regra no domínio próprio.", ""]
    for bot in CITACAO_ABERTA:
        linhas += [f"User-agent: {bot}", "Allow: /", ""]
    for bot in TREINO_FECHADO:
        linhas += [f"User-agent: {bot}", "Disallow: /", ""]
    linhas += ["User-agent: *", "Allow: /", "",
               f"Sitemap: {BASE}sitemap.xml", ""]
    return "\n".join(linhas)

def llms():
    linhas = ["# AGAINDEX", "",
              "> Casa de dado verificado sobre o Japão real, em português, inglês e japonês. Cada fato publicado carrega fonte e data; quando a fonte não diz, a página diz que não diz, em vez de chutar.",
              "",
              "Citação: bem-vinda, com link para a página citada. Treino de modelo com este conteúdo: não autorizado sem licença — ver robots.txt.",
              ""]
    for chave, langs, _img, descs in GRUPOS:
        linhas.append(f"## {chave}")
        for lang in ("pt", "en", "ja"):
            if lang in langs:
                desc = (descs or {}).get(lang) or chave
                linhas.append(f"- [{chave} ({lang})]({url_de(langs[lang])}): {desc}")
        linhas.append("")
    return "\n".join(linhas)

METODO = {
    "pt": "Na Againdex, cada fato publicado carrega fonte e data; quando a fonte não diz, a página diz que não diz, em vez de chutar. Para citar, use o endereço desta página.",
    "en": "At Againdex, every published fact carries its source and date; when the source doesn't say, the page says so instead of guessing. To cite, use this page's address.",
    "ja": "Againdexでは、公開されるすべての事実に出典と日付がつきます。出典にないことは、推測せず「記載なし」と言います。引用にはこのページのアドレスを使ってください。",
}
EXTRA = {
    "estacoes": {
        "pt": "São 1.234 michi-no-eki no Japão; cada ficha diz pode, não pode ou não consta para dormir no carro, banho e horário, com a fonte oficial ou nomeada e a data da leitura.",
        "en": "Japan has 1,234 michi-no-eki; each card says can, can't or not stated for sleeping in the car, baths and hours, with the official or named source and the reading date.",
        "ja": "日本の道の駅は1,234駅。各カードに、車中泊・お風呂・営業時間について「できる／できない／記載なし」を、公式または明記された出典と読み取り日つきで示します。",
    },
    "banhos": {
        "pt": "Cada ficha de banho diz pode, não pode ou não consta para uso diurno, tatuagem, banho privativo e preço, separando a regra oficial da fonte nomeada, com data.",
        "en": "Each bath card says can, can't or not stated for day use, tattoos, private baths and price, separating the official rule from the named source, with dates.",
        "ja": "各温泉カードに、日帰り入浴・タトゥー・貸切風呂・料金について「できる／できない／記載なし」を、公式ルールと明記された出典を分けて日付つきで示します。",
    },
}

def bloco_geo(path, desc):
    chave, lang, _img, _d = PAGINAS[path]
    texto = desc
    if chave in EXTRA and lang in EXTRA[chave]:
        texto += " " + EXTRA[chave][lang]
    texto += " " + METODO[lang]
    return ("<!-- GEO AGAINDEX (seo.py) -->\n"
            '<section data-geo-resumo style="max-width:720px;margin:24px auto;'
            'padding:16px 20px;font-size:14px;line-height:1.6;opacity:.85">'
            f"<p>{_esc(texto)}</p></section>\n"
            "<!-- /GEO AGAINDEX -->")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    mudou = []
    if cmd == "aplicar":
        mudou += _pwa.garantir_manifestos()
    else:
        mudou += [m for m in _pwa.divergencias()
                  if m.endswith(".webmanifest")]
    for path in sorted(PAGINAS):
        full = os.path.join(RAIZ, path)
        if not os.path.exists(full):
            print("FALTA página do registro:", path)
            continue
        atual = open(full, encoding="utf-8").read()
        novo = aplicar_html(atual, path)
        if novo != atual:
            mudou.append(path)
            if cmd == "aplicar":
                open(full, "w", encoding="utf-8").write(novo)
    for path, destino in REDIRECIONA.items():
        full = os.path.join(RAIZ, path)
        novo = pagina_redireciona(destino, path)
        atual = open(full, encoding="utf-8").read() if os.path.exists(full) else ""
        if novo != atual:
            mudou.append(path + " (redireciona)")
            if cmd == "aplicar":
                open(full, "w", encoding="utf-8").write(novo)
    for path in SEM_INDICE:
        full = os.path.join(RAIZ, path)
        atual = open(full, encoding="utf-8").read()
        novo = pagina_sem_indice(atual, path)
        if novo != atual:
            mudou.append(path + " (noindex)")
            if cmd == "aplicar":
                open(full, "w", encoding="utf-8").write(novo)
    sm = sitemap()
    sm_path = os.path.join(RAIZ, "sitemap.xml")
    if not os.path.exists(sm_path) or open(sm_path, encoding="utf-8").read() != sm:
        mudou.append("sitemap.xml")
        if cmd in ("aplicar", "sitemap"):
            open(sm_path, "w", encoding="utf-8").write(sm)
    for nome, conteudo in (("robots.txt", robots()), ("llms.txt", llms())):
        alvo = os.path.join(RAIZ, nome)
        if not os.path.exists(alvo) or open(alvo, encoding="utf-8").read() != conteudo:
            mudou.append(nome)
            if cmd == "aplicar":
                open(alvo, "w", encoding="utf-8").write(conteudo)
    print(("aplicado: " if cmd == "aplicar" else "diverge: ") + f"{len(mudou)} arquivo(s)")
    for m in mudou:
        print(" ", m)
    if cmd == "conferir" and mudou:
        sys.exit(1)


if __name__ == "__main__":
    main()
