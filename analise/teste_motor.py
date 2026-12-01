#!/usr/bin/env python3
"""Testes do motor da sala de análise — trechos sintéticos que
replicam os padrões REAIS conferidos nas páginas das OTAs em
2026-12-02 (classes e formatos idênticos; conteúdo inventado).
Rodar: python3 -m analise.teste_motor (da raiz do repo).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analise.motor import adapt_jalan, adapt_rakuten, leitura, picto, rubrica # noqa: E402

JALAN_SNIPPET = """
<html><head><title>テスト温泉 やど - 宿泊予約は＜じゃらんnet＞</title>
<meta name="description" content="テスト温泉 やどの宿泊・予約情報・2名税込30000円～。"></head>
<body>
<dl class="jlnpc-kuchikomiSougouBox"><dd class="jlnpc-kuchikomi-average">
<span class="jlnpc-average-num">4.5</span>
<span class="jlnpc-kuchikomi-average__totalNumber">(120件)</span></dd></dl>
<table><tr><th>部屋</th><td>4.1</td><th>風呂</th><td>4.9</td></tr></table>
<table class="shisetsu-amenityspec_body jlnpc-table-basic-layout"><tbody>
<tr><td>○</td><td>ハンドタオル</td><td>×</td><td>石けん</td>
<td>○</td><td>ドライヤー</td><td>○</td><td>浴衣</td></tr>
<tr><td>○</td><td>謎の新設備</td><td>○</td><td>歯ブラシ・歯磨き粉</td></tr>
</tbody></table>
<div>温泉 天然温泉 掛け流し 露天風呂 あり その他の風呂施設 サウナ 内湯
貸切風呂をご希望のお客様はプライベートSPAをご利用ください</div>
<div>パーキング 有り（無料）</div>
<div>アクセス 長野電鉄 テスト駅徒歩3分</div>
<div>標準的な チェックイン時間 15:00～ 標準的な チェックアウト時間 ～10:00</div>
<div>総部屋数 - 0室 10室 0室 0室 10室</div>
<div>プラン 1泊2食プラン</div>
</body></html>
"""

RAKUTEN_SNIPPET = """
<html><head><title>テスト温泉 やど 宿泊予約</title></head>
<body><script>hotelinfoheader.score = 4.25; hotelinfoheader.total = "321";</script>
<script type="application/ld+json">{"mainEntity":[
{"name":"大浴場は日帰りでも入れますか。","acceptedAnswer":{"text":"当館は「日帰り入浴」は実施しておりません。","@type":"Answer"},"@type":"Question"},
{"name":"駐車場はありますか？","acceptedAnswer":{"text":"有り 10台 無料","@type":"Answer"},"@type":"Question"}]}</script>
</body></html>
"""

RANKING_SNIPPET = """
<article class="jlnpc-ranking__casette">
<h4 class="jlnpc-ranking__casette__title"><a href="/yad111111/">テスト宿A</a></h4>
<p class="jlnpc-ranking__casette__score">4.5</p>
<p class="jlnpc-ranking__casette__post">（<a href="/yad111111/kuchikomi/">クチコミ10件</a>）</p>
<p class="jlnpc-ranking__casette__headPrice"><span>最安料金(税込)</span>
<span><strong>10,000円～</strong><span>/人</span></span></p></article>
<article class="jlnpc-ranking__casette">
<h4 class="jlnpc-ranking__casette__title"><a href="/yad222222/">テスト宿B</a></h4>
<p class="jlnpc-ranking__casette__score">4.0</p>
<p class="jlnpc-ranking__casette__headPrice"><span>最安料金(税込)</span>
<span><strong>20,000円～</strong><span>/人</span></span></p></article>
"""


OKS = []


def check(nome, cond):
    assert cond, f"FALHOU: {nome}"
    OKS.append(nome)
    print("ok", nome)


def main():
    p = adapt_jalan.parse_propriedade(JALAN_SNIPPET)
    check("jalan avaliacao", p["avaliacao"] == 4.5 and p["avaliacoes_n"] == 120)
    check("jalan categorias", p["categorias"].get("風呂") == 4.9)
    check("jalan amenidades", p["amenidades_brutas"].get("石けん") is False)
    fatos, desc = picto.classificar_amenidades(p["amenidades_brutas"])
    check("picto canonico", fatos["dryer"]["tem"] is True)
    check("picto desconhecido nao chutado", desc == ["謎の新設備"])
    check("jalan banhos", p["banhos"]["roten"] is True
          and p["banhos"]["kashikiri"] is True
          and "サウナ" in p["banhos"]["tipos"])
    check("jalan estacionamento", p["estacionamento"]["gratis"] is True)
    check("jalan estacao", p["estacao"] == {"nome": "テスト駅", "minutos": 3})
    check("jalan preco2", p["preco_2pessoas"] == 30000)

    r = adapt_rakuten.parse_propriedade(RAKUTEN_SNIPPET)
    check("rakuten avaliacao", r["avaliacao"] == 4.25 and r["avaliacoes_n"] == 321)
    check("rakuten higaeri", r["higaeri"] is False)
    check("rakuten faq", len(r["faq"]) == 2
          and any("実施しておりません" in v for v in r["faq"].values()))

    itens = adapt_jalan.parse_ranking(RANKING_SNIPPET)
    check("ranking 2 itens", len(itens) == 2 and itens[0]["preco_min_pessoa"] == 10000)

    s = rubrica._checklist("X", [("a", True), ("b", None), ("c", None),
                                 ("d", None), ("e", None), ("f", None)], "base")
    check("rubrica escape metade", s["valor"] is None)
    s = rubrica._checklist("X", [("a", True), ("b", True), ("c", False),
                                 ("d", None), ("e", None), ("f", None)], "base")
    check("rubrica 2/3 -> 3.3", s["valor"] == 3.3)
    check("banda r=1.6", rubrica._banda_preco(1.6) == 2.0)
    check("banda r=0.8", rubrica._banda_preco(0.8) == 5.0)
    check("tattoo nao diz", rubrica._tattoo({})["valor"] is None)
    check("tattoo adesivo", rubrica._tattoo({"tattoo_banda": "adesivo"})["valor"] == 3.5)

    # ---- leitura (NOSSA LEITURA) --------------------------------
    lugar = {"id": "teste", "nome_curto": "テスト宿", "tipo": "ryokan"}
    ficha = {"tattoo_banda": "adesivo"}
    fatos = {"jalan": {"avaliacao": 4.5, "avaliacoes_n": 120,
                       "banhos": {"kakenagashi": True, "roten": True,
                                  "kashikiri": True, "tipos": ["内湯", "露天", "サウナ"]},
                       "estacionamento": {"tem": True, "gratis": True},
                       "checkout": "～10:00", "checkin": "15:00～"},
             "rakuten": None, "higaeri": False,
             "preco_min_pessoa": 25000}
    banda = {"mediana": 15625.0, "n": 10,
             "precos": [5698, 7980, 10300, 12100, 14050, 17200, 18700,
                        19800, 25000, 29700]}
    scores = rubrica.pontuar_hospedagem(ficha, fatos, banda)
    conjunto = [
        {"id": "outro1", "nota": 4.8, "nota_fonte": "じゃらん",
         "nota_n": 900, "preco": 12000, "checkout_min": 660,
         "estac_tem": True, "estac_gratis": True},
        {"id": "outro2", "nota": 4.2, "nota_fonte": "じゃらん",
         "nota_n": 300, "preco": 9000, "checkout_min": 660,
         "estac_tem": True, "estac_gratis": True},
    ]
    itens = leitura.gerar(lugar, ficha, fatos, scores, banda, conjunto,
                          "hospedagem")
    tipos = [i["tipo"] for i in itens]
    check("leitura nasce com conjunto", len(itens) >= 4)
    check("leitura tem posicao e troca",
          "posicao" in tipos and "troca" in tipos)
    check("leitura veredito tatuagem",
          any(i.get("perfil") == "タトゥーがある人" for i in itens))
    check("leitura atencao checkout cedo",
          any(i["tipo"] == "atencao" for i in itens))
    # sem conjunto e sem banda: conclusões insuficientes -> sem bloco
    itens_vazios = leitura.gerar(lugar, {}, {"jalan": None, "rakuten": None},
                                 [], None, None, "hospedagem")
    check("leitura sem dados nao nasce", itens_vazios == [])
    check("leitura html vazio", leitura.html([]) == "")
    check("leitura html rotulo",
          "NOSSA LEITURA" in leitura.html(itens))
    print(f"\n{len(OKS)} verificacoes OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
