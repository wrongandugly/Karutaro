#!/usr/bin/env python3
"""Molde das páginas de ANÁLISE — a mesma linguagem visual da
página-modelo aprovada (Yorozuya, 2026-12-02). HTML autocontido,
JA, phone-first, masthead AGAINDEX + mascote P&B no cânone.
"""

import html as _h

# O conceito interno da casa chama-se "NÃO DIZ" (nome PT — só
# no código, nos dados e nos relatórios internos). Nas páginas
# JA ele NUNCA é impresso em português: fato não confirmado
# nas fontes = 公式情報なし; escore não computável = 算定不可.
# Definição única aqui — todos os escritores herdam do molde.
ND_FATO = "公式情報なし"
ND_SCORE = "算定不可"
BADGE_ND = '<span class="badge nd">公式情報なし</span>'

CSS = """
body{font-family:system-ui,-apple-system,"Hiragino Kaku Gothic ProN",sans-serif;margin:0;background:#fafafa;color:#1a1a1a;line-height:1.7}
header{background:#000;color:#fff;padding:14px 16px}
header.brand{font-weight:800;letter-spacing:.12em;font-size:15px}
header.layer{font-size:12px;opacity:.75;letter-spacing:.08em;margin-top:2px}
main{max-width:760px;margin:0 auto;padding:16px}
h1{font-size:25px;margin:10px 0 2px;line-height:1.35}
.where{color:#444;font-size:14px;margin:0 0 14px}
.card{background:#fff;border:1.5px solid #000;border-radius:12px;padding:14px 16px;margin:12px 0}
.card h2{margin:0 0 10px;font-size:18px;border-bottom:3px solid #000;padding-bottom:5px}
.card h2.tag{display:inline-block;background:#0e5a57;color:#fff;font-size:11px;border-radius:4px;padding:1px 7px;vertical-align:middle;margin-right:8px;letter-spacing:.06em}
.note{font-size:13px;background:#f0f0ea;border-radius:8px;padding:10px 12px;margin:12px 0}
.note b{color:#0e5a57}
p{margin:8px 0;font-size:15px}
.agg{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.agg div{flex:1 1 150px;border:1px solid #ddd;border-radius:10px;padding:8px 10px;background:#fff}
.agg b{font-size:20px}
.agg span{display:block;font-size:11px;color:#555}
.score{display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-bottom:1px solid #eee}
.score:last-child{border-bottom:none}
.score.num{font-size:30px;font-weight:800;min-width:74px;text-align:center;line-height:1.1}
.score.num small{display:block;font-size:10px;color:#777;font-weight:400}
.score.body{flex:1}
.score.name{font-weight:700;font-size:15px}
.score.rule{font-size:12px;color:#555;margin-top:2px}
.bar{height:8px;background:#eee;border-radius:4px;margin-top:6px;overflow:hidden}
.bar i{display:block;height:100%;background:#0e5a57}
table.ficha{width:100%;border-collapse:collapse;font-size:14px}
table.ficha td{padding:7px 6px;border-bottom:1px solid #eee;vertical-align:top}
table.ficha td.k{width:42%}
.badge{display:inline-block;font-weight:800;font-size:11px;border:1.5px solid #000;border-radius:5px;padding:0 6px;white-space:nowrap}
.badge.ok{background:#e7f4ec}
.badge.no{background:#fdecec}
.badge.nd{background:#f3f3f3;color:#555;border-color:#999}
.src{font-size:11px;color:#555;display:block;margin-top:2px}
.price b{font-size:22px}
.btn{display:block;text-align:center;background:#000;color:#fff;font-weight:800;text-decoration:none;border-radius:10px;padding:14px 10px;font-size:16px;margin:10px 0 4px}
.sub-link{display:block;text-align:center;font-size:13px;margin-top:6px}
a{color:#0b57d0}
.empty{border:1.5px dashed #999;border-radius:12px;padding:14px 16px;margin:12px 0;background:#fff;color:#444;font-size:14px}
ul.check{margin:6px 0 6px 18px;padding:0;font-size:14px}
ul.check li{margin:3px 0}
.stamp{font-size:12px;color:#555;text-align:center;margin:18px 0 4px}
footer{max-width:760px;margin:0 auto;padding:16px;font-size:12px;color:#555}
.mascot{float:right;margin:2px 0 6px 10px}
h3{font-size:15px;margin:16px 0 4px}
.small{font-size:12px;color:#555}
"""

MASCOT = """<svg class="mascot" width="86" height="66" viewBox="0 0 120 90" aria-hidden="true">
<circle cx="17" cy="40" r="6" fill="#fff" stroke="#111" stroke-width="2.5"/>
<circle cx="103" cy="40" r="6" fill="#fff" stroke="#111" stroke-width="2.5"/>
<ellipse cx="60" cy="45" rx="44" ry="32" fill="#fff" stroke="#111" stroke-width="2.5"/>
<ellipse cx="61" cy="44" rx="44" ry="32" fill="none" stroke="#111" stroke-width="1.4" transform="rotate(-3 60 45)" opacity=".65"/>
<g fill="none" stroke="#111" stroke-width="2">
<ellipse cx="47" cy="35" rx="9" ry="15"/>
<ellipse cx="48" cy="35" rx="9.5" ry="15" transform="rotate(4 48 35)" opacity=".7"/>
<ellipse cx="46" cy="36" rx="8.5" ry="14.5" transform="rotate(-4 46 36)" opacity=".7"/>
<ellipse cx="77" cy="37" rx="4" ry="7"/>
<ellipse cx="77.5" cy="37" rx="4.4" ry="7.2" transform="rotate(5 77 37)" opacity=".7"/>
</g>
<path d="M28 57 Q52 72 76 61 Q88 55 93 49" fill="none" stroke="#111" stroke-width="2.5" stroke-linecap="round"/>
<path d="M28 57 q-3 1 -4 -2" fill="none" stroke="#111" stroke-width="2" stroke-linecap="round"/>
<path d="M63 63 v7 a2.5 2.5 0 0 0 5 0 v-6" fill="#fff" stroke="#111" stroke-width="1.8"/>
<path d="M73 61.5 v7 a2.5 2.5 0 0 0 5 0 v-6" fill="#fff" stroke="#111" stroke-width="1.8"/>
</svg>"""


def e(s):
    return _h.escape(str(s if s is not None else ""), quote=True)


def _badge(tipo):
    return {"ok": '<span class="badge ok">PODE</span>',
            "no": '<span class="badge no">NÃO PODE</span>',
            "nd": BADGE_ND}.get(tipo, "")


def montar_ficha(lugar, ficha, fatos, data):
    """Linhas da ficha (rótulo, selo, texto, fonte) — funde a ficha
    guardada com os fatos da OTA, sempre com fonte e data."""
    f = ficha or {}
    j = fatos.get("jalan") or {}
    r = fatos.get("rakuten") or {}
    b = j.get("banhos") or {}
    linhas = []
    fonte_ficha = f"出典：ficha確認済み（{f.get('source', 'fonte oficial')}・{f.get('checked', '')}確認）" if f else ""
    fonte_j = f"出典：じゃらんnet・{data}取得"
    fonte_r = f"出典：楽天トラベル・{data}取得"
    tipo = lugar.get("tipo")
    # banho / entrada
    if tipo == "day_use":
        linhas.append(("日帰り入浴", "ok",
                       (f.get("price") or "営業している") +
                       (f"／{f['hours']}" if f.get("hours") else ""),
                       fonte_ficha))
    elif b:
        linhas.append(("大浴場・温泉", "ok",
                       "宿泊者は利用可" + ("（天然温泉・掛け流し）"
                                           if b.get("kakenagashi") else ""),
                       fonte_j))
        hig = fatos.get("higaeri")
        if hig is True:
            linhas.append(("日帰り入浴", "ok", "受け入れている", fonte_r))
        elif hig is False:
            linhas.append(("日帰り入浴", "no", "行っていない（宿泊者のみ）", fonte_r))
    #貸切
    kash = b.get("kashikiri")
    if kash is None:
        kash = f.get("private_bath")
    if kash is True:
        linhas.append(("貸切風呂", "ok", "有り", fonte_j if b.get("kashikiri") is not None else fonte_ficha))
    elif kash is False:
        linhas.append(("貸切風呂", "no", "なし", fonte_j))
    else:
        linhas.append(("貸切風呂", "nd", "記載を確認できなかった",
                       fonte_j if j else fonte_ficha))
    # tatuagem
    banda = f.get("tattoo_banda")
    tat_txt = {"sem_condicao": ("ok", "無条件で可"),
               "adesivo": ("ok", "カバーシール等の条件付きで大浴場可"),
               "so_kashikiri": ("ok", "貸切形式の浴場のみ（大浴場の扱いとは別）"),
               "proibido": ("no", "公式に不可と明記")}.get(banda)
    if tat_txt:
        linhas.append(("タトゥー", tat_txt[0], tat_txt[1] +
                       (f"／{f['tattoo']}" if f.get("tattoo") else ""), fonte_ficha))
    elif tipo != "hotel":
        linhas.append(("タトゥー", "nd",
                       f.get("tattoo") or "公式に記載を確認できなかった",
                       fonte_ficha if f.get("tattoo") else fonte_j))
    # crianças
    if f.get("kids"):
        linhas.append(("子供の利用", "ok", f["kids"], fonte_ficha))
    elif tipo != "hotel":
        linhas.append(("子供の利用", "nd", "料金・条件の記載を確認できなかった",
                       fonte_j if j else fonte_ficha))
    # estacionamento
    est = j.get("estacionamento") or {}
    faq_r = " ".join(r.get("faq", {}).values())
    if est.get("tem"):
        linhas.append(("駐車場", "ok", "有り" + ("・無料" if est.get("gratis") else ""),
                       fonte_j))
    elif est.get("tem") is False:
        linhas.append(("駐車場", "no", "なし", fonte_j))
    elif "駐車場" in faq_r:
        linhas.append(("駐車場", "ok", "有り（宿のFAQに明記）", fonte_r))
    else:
        linhas.append(("駐車場", "nd", "記載を確認できなかった",
                       fonte_j if j else fonte_ficha))
    return linhas


def renderizar(lugar, ficha, fatos, scores, paragrafos, banda, data,
               urls, rubrica_titulo, rubrica_extra="", leitura_html=""):
    nome = lugar["nome"]
    titulo_sufixo = ("分析・料金・タトゥー対応"
                     if lugar.get("tipo") != "hotel"
                     else "分析・料金・アクセス")
    aggs = ""
    for rotulo, dados, fonte_url in urls.get("agregados", []):
        if dados.get("avaliacao") and dados.get("avaliacoes_n"):
            extra = ""
            cats = dados.get("categorias") or {}
            if cats:
                melhor = max(cats, key=cats.get)
                extra = f"・{melhor} {cats[melhor]}"
            aggs += (f"<div><b>{e(dados['avaliacao'])}</b><span>{e(rotulo)}総合"
                     f"（{dados['avaliacoes_n']:,}件）{e(extra)}／{data}取得</span></div>")
    scores_html = ""
    for s in scores:
        if s["valor"] is None:
            num = f'<div class="num">—<small>{ND_SCORE}</small></div>'
            bar = ""
        else:
            num = f'<div class="num">{s["valor"]}<small>/ 5.0</small></div>'
            bar = f'<div class="bar"><i style="width:{int(s["valor"] / 5 * 100)}%"></i></div>'
        scores_html += (f'<div class="score">{num}<div class="body">'
                        f'<div class="name">{e(s["nome"])}</div>{bar}'
                        f'<div class="rule">{e(s["regra"])}</div></div></div>')
    ficha_html = ""
    for rotulo, selo, texto, fonte in montar_ficha(lugar, ficha, fatos, data):
        ficha_html += (f'<tr><td class="k">{e(rotulo)}</td><td>{_badge(selo)} '
                       f'{e(texto)}<span class="src">{e(fonte)}</span></td></tr>')
    preco_html = ""
    preco = fatos.get("preco_min_pessoa")
    if preco:
        preco_html += (f'<p class="price">1名あたり最安：<b>{preco:,}円〜</b>'
                       f'<span class="src">出典：{e(fatos.get("preco_fonte", ""))}'
                       f'・{data}取得</span></p>')
    if (fatos.get("jalan") or {}).get("preco_2pessoas"):
        preco_html += (f'<p>2名1室の目安：<b>{fatos["jalan"]["preco_2pessoas"]:,}円〜</b>'
                       f'（税込）<span class="src">出典：じゃらんnet・{data}取得</span></p>')
    if ficha and ficha.get("price"):
        preco_html += (f'<p>ficha確認済みの料金：{e(ficha["price"])}'
                       f'<span class="src">出典：{e(ficha.get("source", ""))}</span></p>')
    botoes = ""
    if urls.get("jalan"):
        botoes += (f'<a class="btn" href="{e(urls["jalan"])}" target="_blank" '
                   'rel="noopener">じゃらんnetで空室・料金を見る（外部サイト）</a>')
    if urls.get("rakuten"):
        botoes += (f'<a class="sub-link" href="{e(urls["rakuten"])}" target="_blank" '
                   'rel="noopener">楽天トラベルで見る（外部サイト）</a>')
    itens_rubrica = ""
    for s in scores:
        if s.get("itens"):
            lis = ""
            for rotulo, estado in s["itens"]:
                marca = "✓" if estado is True else ("✗" if estado is False else "—")
                lis += f"<li>{marca} {e(rotulo)}</li>"
            itens_rubrica += (f"<h3>{e(s['nome'])}</h3>"
                              f'<ul class="check">{lis}</ul>'
                              f'<p class="small">{e(s["regra"])}</p>')
    paras = "".join(f"<p>{e(p)}</p>" for p in paragrafos)
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(nome)}｜{titulo_sufixo}</title>
<meta name="description" content="{e(nome)}を、公式情報と公開データだけで分析。出典と確認日つき。泊まっていないからこそ、書けることだけを書く。">
<style>{CSS}</style>
</head>
<body>
<header>
<div class="brand">AGAINDEX</div>
<div class="layer">分析レイヤー｜CAN / CAN'T の ficha の上に載る「読み解き」（分析ロボット作成）</div>
</header>
<main>
<h1>{e(nome)}</h1>
<p class="where">{e(lugar.get("area", ""))}</p>
<div class="note">
{MASCOT}
<b>これは「分析」です。</b>AGAINDEXはこの場所に泊まっていません。公式情報（ficha）と予約サイトの公開データで確認できたことだけを使い、出典と確認日を付けて読み解きます。確認できないことは、推測で埋めずに <b>「公式情報なし」</b>と正直に書きます。このページは分析ロボットが公開ルールで作成しました。
</div>
<section class="card">
<h2><span class="tag">分析</span>{e(lugar.get("nome_curto", nome))}は、どんな場所か</h2>
{paras}
<div class="agg">{aggs}</div>
<p class="small">※ 集計値は各サイトが公開している平均点と件数の引用です。個別の口コミ本文は引用していません。</p>
</section>
<section class="card">
<h2>AGAINDEX スコア（ルールで計算）</h2>
{scores_html}
</section>
{leitura_html}
<section class="card">
<h2>ficha — できる／できない／書いていない</h2>
<table class="ficha">{ficha_html}</table>
</section>
<section class="card">
<h2>料金の目安（いつの料金か明記）</h2>
{preco_html}
{botoes}
<p class="small">予約は各予約サイトで行います。AGAINDEXは予約を受け付けません。今後、アフィリエイト・プログラムが承認された場合、このリンクは「PR（広告）」と明記したうえで提携リンクに切り替えます。現時点では通常リンクです。</p>
</section>
<div class="empty">
<b>行った人の声 — QUEM FOI DIZ</b><br>
まだ投稿はありません。ここは、実際に泊まった人の声だけを、本人の投稿として載せる場所です。上の「分析」とは別枠で、混ぜることはありません。
</div>
<section class="card" id="rubric">
<h2>採点基準（ルーブリック）— {e(rubrica_titulo)}</h2>
<p>スコアはすべて、出典確認できた項目だけから、以下の公開ルールで機械的に計算します。感想で点は付けません。</p>
<h3>共通ルール</h3>
<ul class="check">
<li>確認できない項目は「0点」にせず、計算の対象から外します。</li>
<li>確認できる項目が全体の半分未満の場合、そのスコア自体を「算定不可」とします。</li>
<li>総合点は付けません。各スコアの根拠を、そのまま読んで判断してください。</li>
</ul>
{itens_rubrica}
{rubrica_extra}
</section>
<p class="stamp">このページの情報は {data} に確認しました。料金と方針は変わることがあります。予約前に各公式・予約サイトで最新情報をご確認ください。</p>
</main>
<footer>方法 — AGAINDEX：このページは宿泊体験記ではありません。公式情報（ficha）と、楽天トラベル・じゃらんが公開する集計値・施設データだけを使い、出典と確認日を付けて分析しています。確認できないことは「公式情報なし」と書きます。</footer>
</body>
</html>
"""

