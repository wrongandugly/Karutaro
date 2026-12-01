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
"""

import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # analise/
sys.path.insert(0, str(BASE.parent))

from analise.motor import molde  # noqa: E402
from analise.motor.processa import HOJE  # noqa: E402
from analise.escritores.escritor import _gravar_json, _ler_json  # noqa: E402

CLASSES = [("ordinario", "普通車"), ("green", "グリーン車"),
           ("gran", "グランクラス")]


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


def renderizar(d):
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
    for arq in sorted((BASE / "dados").glob("transporte-*.json")):
        d = json.loads(arq.read_text(encoding="utf-8"))
        slug = d["slug"]
        destino = BASE / "paginas" / "transporte" / f"{slug}.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(renderizar(d), encoding="utf-8")
        estado["feitos"][slug] = {
            "em": HOJE, "pagina": f"analise/paginas/transporte/{slug}.html"}
        print(f"OK transporte {slug} -> {destino}")
    _gravar_json(BASE / "estado" / "transporte.json", estado)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
