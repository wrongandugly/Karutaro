#!/usr/bin/env python3
"""Escritor de TRANSPORTE — comparações cabeça-a-cabeça de
conforto (a primeira peça: E7/W7 do Hokuriku Shinkansen).

Os dados de cada comparação vivem em analise/dados/transporte-*.json
— cada número com fonte nomeada e data de acesso, pesquisado e
conferido antes de entrar no arquivo. Este escritor NÃO busca
nada na rede: ele calcula os vereditos por perfil a partir da
tabela de especificações, pelas regras publicadas na página, e
renderiza. Especificação sem fonte verificável entra como
NÃO DIZ na própria tabela de dados.

Dois formatos de dados:
- "classes": um trem, 3 classes (E7/W7) — chaves classes +
  especificacoes por classe;
- "duelo": DOIS veículos, uma classe (a ordinária) — chaves
  veiculos [a, b] + comparacao {a, b} com os números que as
  regras consomem + especificacoes por veículo + atencoes
  (fatos de atenção com fonte, curados no arquivo de dados).

Toda página de transporte carrega o bloco NOSSA LEITURA
(motor.leitura): posição dentro do campo gravado (todos os
veículos/classes dos arquivos de dados), a troca e os alertas
— conclusões calculadas dos números, nunca impressão.
"""

import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # analise/
sys.path.insert(0, str(BASE.parent))

from analise.motor import leitura, molde  # noqa: E402
from analise.motor.processa import HOJE  # noqa: E402
from analise.escritores.escritor import _gravar_json, _ler_json  # noqa: E402

CLASSES = [("ordinario", "普通車"), ("green", "グリーン車"),
           ("gran", "グランクラス")]


def entradas_de(todos):
    """O campo gravado: uma entrada por classe/veículo de TODOS
    os arquivos de dados — é contra ele que a leitura calcula
    posição (nunca contra um campo imaginado)."""
    entradas = []
    for d in todos:
        if "classes" in d:
            for chave, rotulo in CLASSES:
                entradas.append({
                    "rotulo": f"{d.get('nome_curto', d['slug'])} {rotulo}",
                    "pitch_mm": d["classes"][chave]["pitch_mm"],
                    "classe": chave, "dono": d["slug"]})
        elif "veiculos" in d:
            for i, lado in enumerate(("a", "b")):
                entradas.append({
                    "rotulo": d["veiculos"][i]["nome"],
                    "pitch_mm": d["comparacao"][lado].get("pitch_mm"),
                    "classe": "ordinario", "dono": d["slug"]})
    return entradas


def vereditos(d):
    """Veredito por perfil, calculado da tabela por regras fixas."""
    c = d["classes"]
    out = []
    # 寝る: maior pitch; desempate: layout menos denso
    melhor = max(CLASSES, key=lambda k: (c[k[0]]["pitch_mm"],
                                         -len(c[k[0]]["layout"])))
    out.append(("寝たい", melhor[1],
                f"ルール：シートピッチ最大（{c[melhor[0]]['pitch_mm']} mm）"
                f"＝{melhor[1]}。ピッチは「脚を伸ばせる長さ」の実測値。"))
    # 仕事: a classe mais barata com pitch >= 1100 e tomada
    cand = [k for k in CLASSES
            if c[k[0]]["pitch_mm"] >= 1100 and c[k[0]].get("tomada_todas")]
    if cand:
        esc = cand[0]
        out.append(("ノートPCで仕事", esc[1],
                    f"ルール：ピッチ1,100 mm以上＋全席コンセントを満たす"
                    f"最安クラス＝{esc[1]}（{c[esc[0]]['pitch_mm']} mm）。"))
    # 景色: janela existe nas três; a mais barata resolve
    out.append(("景色", "普通車",
                "ルール：窓側席は3クラスとも存在し、景色は席の位置で決まる。"
                "最安の普通車の窓側で十分。"))
    # 荷物: espaço de bagagem nas três -> a mais barata resolve
    if all(c[k[0]].get("bagagem_rack") for k in CLASSES):
        out.append(("大きな荷物", "普通車",
                    "ルール：荷物置場は3クラスとも設置済み（増設後の編成）。"
                    "差がつかないので最安の普通車で十分。"))
    return out


def renderizar(d, entradas):
    linhas = ""
    for spec in d["especificacoes"]:
        celulas = ""
        for chave, _ in CLASSES:
            v = spec.get(chave)
            celulas += (f"<td>{molde.e(v)}</td>" if v
                        else '<td><span class="badge nd">NÃO DIZ</span></td>')
        linhas += (f'<tr><td class="k">{molde.e(spec["rotulo"])}</td>'
                   f"{celulas}</tr>")
    precos = d.get("precos") or {}
    if precos.get("nao_diz"):
        preco_html = ('<p><span class="badge nd">NÃO DIZ</span> '
                      '料金の公式な一覧を取得できなかったため、料金差は'
                      '書かない。駅・運営会社の公式料金表で確認を。</p>')
    else:
        tds = "".join(f"<td>{precos[k]:,}円</td>" for k, _ in CLASSES)
        dif = precos["gran"] - precos["ordinario"]
        preco_html = (f'<p>区間：{molde.e(precos["rota"])}'
                      f'（{molde.e(precos["referencia"])}）</p>'
                      f'<table class="ficha"><tr><td class="k">クラス</td>'
                      f"<td>普通車</td><td>グリーン車</td><td>グランクラス</td></tr>"
                      f'<tr><td class="k">料金</td>{tds}</tr></table>'
                      f'<p class="small">普通車→グランクラスの差額は{dif:,}円。'
                      f'出典：{molde.e(precos["fonte"])}（{precos["acesso"]}取得）</p>')
    verds = ""
    for perfil, classe, regra in vereditos(d):
        verds += (f'<div class="score"><div class="body">'
                  f'<div class="name">{molde.e(perfil)} → {molde.e(classe)}</div>'
                  f'<div class="rule">{molde.e(regra)}</div></div></div>')
    fontes = "".join(
        f'<li>{molde.e(f["nome"])}（{f["acesso"]}確認）</li>'
        for f in d["fontes"])
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{molde.e(d['titulo'])}</title>
<meta name="description" content="北陸新幹線E7系・W7系の普通車・グリーン車・グランクラスを、実測スペックだけで比較。出典つき分析。">
<style>{molde.CSS}</style>
</head>
<body>
<header>
<div class="brand">AGAINDEX</div>
<div class="layer">分析レイヤー｜交通（分析ロボット作成）</div>
</header>
<main>
<h1>{molde.e(d['titulo'])}</h1>
<p class="where">{molde.e(d['rota'])}</p>
<div class="note">
{molde.MASCOT}
<b>これは「分析」です。</b>AGAINDEXはこの列車の乗り心地を体感で語りません。運営会社・製造者・公開資料で確認できた実測スペックだけを並べ、プロフィール別の結論は公開ルールで計算します。確認できない項目は <b>NÃO DIZ</b> と書きます。
</div>
<section class="card">
<h2><span class="tag">分析</span>スペック比較（実測値のみ）</h2>
<table class="ficha">
<tr><td class="k">項目</td><td>普通車</td><td>グリーン車</td><td>グランクラス</td></tr>
{linhas}
</table>
<p class="small">各数値の出典はページ末尾。NÃO DIZ = 公開資料で確認できなかった項目（推測で埋めない）。</p>
</section>
<section class="card">
<h2>料金差</h2>
{preco_html}
</section>
<section class="card">
<h2>プロフィール別 veredito（ルールで計算）</h2>
{verds}
</section>
{leitura.html(leitura.gerar_classes(d, entradas))}
<section class="card">
<h2>出典</h2>
<ul class="check">{fontes}</ul>
</section>
<p class="stamp">このページの情報は {HOJE} に確認しました。料金と仕様は変わることがあります。</p>
</main>
<footer>方法 — AGAINDEX：このページは乗車体験記ではありません。公開スペックと出典だけで組み立てた分析です。</footer>
</body>
</html>
"""


def vereditos_duelo(d):
    """Veredito por perfil de um DUELO, calculado da comparacao
    por regras fixas — as mesmas ideias da comparação de classes,
    com os dois veículos no lugar das classes."""
    comp = d["comparacao"]
    va, vb = d["veiculos"][0], d["veiculos"][1]
    a, b = comp["a"], comp["b"]
    out = []

    def nome(lado):
        return va["nome"] if lado == "a" else vb["nome"]

    # 寝る: maior pitch; desempate:制振の級 (susp_rank maior)
    pa, pb = a.get("pitch_mm"), b.get("pitch_mm")
    if pa and pb:
        if pa != pb:
            lado = "a" if pa > pb else "b"
            out.append(("寝たい", nome(lado),
                        f"ルール：シートピッチ最大＝{nome(lado)}"
                        f"（{max(pa, pb):,} mm）。ピッチは「脚を伸ばせる"
                        "長さ」の実測値。"))
        elif (a.get("susp_rank") or 0) != (b.get("susp_rank") or 0):
            lado = "a" if (a.get("susp_rank") or 0) > (b.get("susp_rank") or 0) else "b"
            out.append(("寝たい", nome(lado),
                        f"ルール：ピッチは互角（{pa:,} mm）。同点の場合は"
                        f"制振の級が上（{comp[lado].get('susp_rotulo', '')}）"
                        f"の{nome(lado)}。"))
        else:
            out.append(("寝たい", "互角",
                        f"ルール：ピッチ（{pa:,} mm）も制振の級も互角。"
                        "寝る条件では差がつかない。"))
    # 仕事: tomada em todos os assentos é a porta; mesa grande desempata
    ta, tb = a.get("tomada_todas"), b.get("tomada_todas")
    if ta or tb:
        if ta and tb:
            if a.get("mesa_pc") != b.get("mesa_pc"):
                lado = "a" if a.get("mesa_pc") else "b"
                out.append(("ノートPCで仕事", nome(lado),
                            "ルール：両形式とも全席コンセント。同点の場合は"
                            "ノートPC向けの大型テーブルがある方"
                            f"＝{nome(lado)}。"))
            else:
                out.append(("ノートPCで仕事", "互角",
                            "ルール：両形式とも全席コンセントで、テーブル"
                            "の条件も同格。仕事の条件では差がつかない。"))
        else:
            lado = "a" if ta else "b"
            out.append(("ノートPCで仕事", nome(lado),
                        "ルール：全席コンセントが編成によらず保証される"
                        f"のは{nome(lado)}だけ。相手は編成により窓側のみ"
                        "の場合がある。"))
    # 景色:展望席がある方が勝ち;なければ互角 (窓側は両方にある)
    if a.get("展望") != b.get("展望"):
        lado = "a" if a.get("展望") else "b"
        out.append(("景色", nome(lado),
                    f"ルール：展望席（追加料金なし）があるのは"
                    f"{nome(lado)}だけ。景色の条件はここで決まる。"))
    else:
        tenbo = "両形式ともある" if a.get("展望") else "両形式ともない"
        out.append(("景色", "互角",
                    f"ルール：展望席は{tenbo}。窓側席は両形式にあり、"
                    "景色は席の位置で決まる。"))
    # 荷物: bagagem_rank maior
    ba, bb = a.get("bagagem_rank") or 0, b.get("bagagem_rank") or 0
    if ba != bb:
        lado = "a" if ba > bb else "b"
        out.append(("大きな荷物", nome(lado),
                    f"ルール：大きな荷物の置き場の条件が上なのは"
                    f"{nome(lado)}（根拠はスペック表の荷物置場の行）。"))
    else:
        out.append(("大きな荷物", "互角",
                    "ルール：荷物置場の条件は同格。差がつかない。"))
    return out


def renderizar_duelo(d, entradas):
    va, vb = d["veiculos"][0], d["veiculos"][1]
    linhas = ""
    for spec in d["especificacoes"]:
        celulas = ""
        for lado in ("a", "b"):
            v = spec.get(lado)
            celulas += (f"<td>{molde.e(v)}</td>" if v
                        else '<td><span class="badge nd">NÃO DIZ</span></td>')
        linhas += (f'<tr><td class="k">{molde.e(spec["rotulo"])}</td>'
                   f"{celulas}</tr>")
    precos = d.get("precos") or {}
    if precos.get("a") and precos.get("b"):
        tds = ""
        for lado, v in (("a", va), ("b", vb)):
            p = precos[lado]
            tds += (f"<td>{p['total']:,}円"
                    f'<span class="src">{molde.e(p["rota"])}／'
                    f'{molde.e(p["detalhe"])}／出典：{molde.e(p["fonte"])}'
                    f'（{p["acesso"]}取得）</span></td>')
        preco_html = (f'<table class="ficha"><tr><td class="k">代表区間</td>'
                      f"<td>{molde.e(va['nome'])}</td>"
                      f"<td>{molde.e(vb['nome'])}</td></tr>"
                      f'<tr><td class="k">料金（片道・大人）</td>{tds}</tr>'
                      "</table>"
                      '<p class="small">行き先が違うため、料金の単純比較は'
                      "しない。各形式の代表区間の公式料金を、そのまま"
                      "並べた。</p>")
    else:
        preco_html = ('<p><span class="badge nd">NÃO DIZ</span> '
                      '料金の公式な一覧を取得できなかったため、料金は'
                      '書かない。駅・運営会社の公式料金表で確認を。</p>')
    verds = ""
    for perfil, vencedor, regra in vereditos_duelo(d):
        verds += (f'<div class="score"><div class="body">'
                  f'<div class="name">{molde.e(perfil)} → '
                  f'{molde.e(vencedor)}</div>'
                  f'<div class="rule">{molde.e(regra)}</div></div></div>')
    fontes = "".join(
        f'<li>{molde.e(f["nome"])}（{f["acesso"]}確認）</li>'
        for f in d["fontes"])
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{molde.e(d['titulo'])}</title>
<meta name="description" content="{molde.e(va['nome'])}と{molde.e(vb['nome'])}の普通車を、実測スペックだけで比較。出典つき分析。">
<style>{molde.CSS}</style>
</head>
<body>
<header>
<div class="brand">AGAINDEX</div>
<div class="layer">分析レイヤー｜交通（分析ロボット作成）</div>
</header>
<main>
<h1>{molde.e(d['titulo'])}</h1>
<p class="where">{molde.e(d['rota'])}</p>
<div class="note">
{molde.MASCOT}
<b>これは「分析」です。</b>AGAINDEXはこの列車の乗り心地を体感で語りません。運営会社・製造者・公開資料で確認できた実測スペックだけを並べ、プロフィール別の結論は公開ルールで計算します。確認できない項目は <b>NÃO DIZ</b> と書きます。
</div>
<section class="card">
<h2><span class="tag">分析</span>スペック比較（実測値のみ）</h2>
<table class="ficha">
<tr><td class="k">項目</td><td>{molde.e(va['nome'])}</td><td>{molde.e(vb['nome'])}</td></tr>
{linhas}
</table>
<p class="small">各数値の出典はページ末尾。NÃO DIZ = 公開資料で確認できなかった項目（推測で埋めない）。</p>
</section>
<section class="card">
<h2>料金（代表区間）</h2>
{preco_html}
</section>
<section class="card">
<h2>プロフィール別 veredito（ルールで計算）</h2>
{verds}
</section>
{leitura.html(leitura.gerar_duelo(d, entradas))}
<section class="card">
<h2>出典</h2>
<ul class="check">{fontes}</ul>
</section>
<p class="stamp">このページの情報は {HOJE} に確認しました。料金と仕様は変わることがあります。</p>
</main>
<footer>方法 — AGAINDEX：このページは乗車体験記ではありません。公開スペックと出典だけで組み立てた分析です。</footer>
</body>
</html>
"""


def main():
    estado = _ler_json(BASE / "estado" / "transporte.json",
                       {"feitos": {}, "estacionados": {}})
    todos = []
    for arq in sorted((BASE / "dados").glob("transporte-*.json")):
        todos.append(json.loads(arq.read_text(encoding="utf-8")))
    entradas = entradas_de(todos)
    for d in todos:
        slug = d["slug"]
        destino = BASE / "paginas" / "transporte" / f"{slug}.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        if "veiculos" in d:
            pagina = renderizar_duelo(d, entradas)
        else:
            pagina = renderizar(d, entradas)
        destino.write_text(pagina, encoding="utf-8")
        estado["feitos"][slug] = {
            "em": HOJE, "pagina": f"analise/paginas/transporte/{slug}.html"}
        print(f"OK transporte {slug} -> {destino}")
    _gravar_json(BASE / "estado" / "transporte.json", estado)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
