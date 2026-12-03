#!/usr/bin/env python3
"""Testes do piloto de marcadores (leitor/marcadores_novos.py).

Fixtures de contexto certo x falso amigo, pros dois
marcadores: o literal ペット同伴可 e o programa くるま旅
(incluindo o falso amigo real do piloto anterior: a
frase-definição achada no site do programa). Rodar da raiz:
    python3 -m leitor.teste_piloto_marcadores
"""

import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

from leitor import marcadores_novos as mn  # noqa: E402

FALHAS = []


def checa(nome, cond):
    if cond:
        print(f"  ok  {nome}")
    else:
        FALHAS.append(nome)
        print(f"  FALHA  {nome}")


def classes(ocorrencias):
    return [(o["classe"], o["motivo"]) for o in ocorrencias]


def teste_pet():
    print("pet — marcador literal")
    # contexto certo: afirmação sobre a própria estação
    o = mn.ocorrencias_pet("当駅はペット同伴可です。リードを付けてご利用ください。")
    checa("pet afirmado -> aceita",
          classes(o) == [("aceita", "marcador_literal")] or
          classes(o) == [("aceita_condicional", "condicao_na_frase")])
    # o caso real do QUERO 172 (frase seca)
    o = mn.ocorrencias_pet("ペット同伴可")
    checa("pet seco (caso 172) -> aceita",
          classes(o) == [("aceita", "marcador_literal")])
    # condicional: o sim vem com a condição na frase
    o = mn.ocorrencias_pet("ペット同伴可（ただし小型犬のみ）。")
    checa("pet com condição -> aceita_condicional",
          classes(o) == [("aceita_condicional", "condicao_na_frase")])
    # FAQ: pergunta não é afirmação
    o = mn.ocorrencias_pet("ペット同伴可ですか？")
    checa("pet FAQ -> rejeitada/interrogativa",
          classes(o) == [("rejeitada", "interrogativa")])
    # negação do próprio marcador
    o = mn.ocorrencias_pet("当施設はペット同伴可の施設ではありません。")
    checa("pet negado -> rejeitada/negacao",
          classes(o) == [("rejeitada", "negacao")])
    # outro lugar: o sujeito é a instalação vizinha
    o = mn.ocorrencias_pet("隣接するホテルはペット同伴可です。")
    checa("pet do vizinho -> rejeitada/outro_lugar",
          classes(o) == [("rejeitada", "outro_lugar")])
    # sem marcador: silêncio
    o = mn.ocorrencias_pet("ペットについてはお問い合わせください。")
    checa("pet sem marcador -> nada", o == [])


def teste_kurumatabi():
    print("kurumatabi — o programa")
    definicao = "くるま旅施設は、車中泊可能な駐車場です。キャンプ行為はできません。"
    # O FALSO AMIGO REAL: a definição na página do programa
    o = mn.ocorrencias_kurumatabi(
        definicao, url="https://www.kurumatabi.com/rvpark/list.html")
    checa("definição no site do programa -> pagina_do_programa",
          all(c == ("rejeitada", "pagina_do_programa") for c in classes(o)) and o)
    # a mesma definição reproduzida numa página qualquer
    o = mn.ocorrencias_kurumatabi(definicao,
                                  url="https://example.jp/station/")
    checa("definição solta -> definicao_generica",
          classes(o) == [("rejeitada", "definicao_generica")])
    # contexto certo: a página da estação afirma que TEM
    o = mn.ocorrencias_kurumatabi(
        "当駅にはRVパークがあります。電源付きサイトで車中泊ができます。",
        url="https://example.jp/station/")
    checa("existência na página -> aceita",
          ("aceita", "existencia_na_pagina") in classes(o))
    o = mn.ocorrencias_kurumatabi(
        "くるま旅施設を併設しています。",
        url="https://example.jp/station/")
    checa("くるま旅施設を併設 -> aceita",
          classes(o) == [("aceita", "existencia_na_pagina")])
    # referência de conferência (o padrão goodones)
    o = mn.ocorrencias_kurumatabi(
        "RVパーク公認施設一覧（照合資料）はこちら。",
        url="https://goodones.jp/station/x/")
    checa("referência -> rejeitada/referencia",
          classes(o) == [("rejeitada", "referencia")])
    # suspensão
    o = mn.ocorrencias_kurumatabi(
        "くるま旅施設は現在休業中です。",
        url="https://example.jp/station/")
    checa("suspensão -> rejeitada/suspensao",
          classes(o) == [("rejeitada", "suspensao")])
    # outro lugar
    o = mn.ocorrencias_kurumatabi(
        "車で10分の場所にRVパークがあります。",
        url="https://example.jp/station/")
    checa("RVパーク de outro lugar -> rejeitada/outro_lugar",
          classes(o) == [("rejeitada", "outro_lugar")])
    # menção sem afirmação de existência
    o = mn.ocorrencias_kurumatabi(
        "くるま旅のマナーを守りましょう。",
        url="https://example.jp/station/")
    checa("menção -> rejeitada/mencao",
          classes(o) == [("rejeitada", "mencao")])
    # FAQ
    o = mn.ocorrencias_kurumatabi(
        "RVパークはありますか？",
        url="https://example.jp/station/")
    checa("FAQ -> rejeitada/interrogativa",
          classes(o) == [("rejeitada", "interrogativa")])


LISTA_FIXTURE = """北海道エリア
RVパーク 道の駅しらぬか 恋問館
北海道白糠郡白糠町恋問3丁目2番地1
01547-5-3317
施設詳細
RVパーク 道の駅あいおい
北海道網走郡津別町相生
0152-76-2014
施設詳細
湯YOUパーク あいおい温泉
青森県青森市相生1-1
017-000-0000
施設詳細
"""


def teste_lista():
    print("K1 — a lista oficial")
    r = mn.casar_lista("しらぬか", "白糠郡白糠町", LISTA_FIXTURE)
    checa("casa com município", r["estado"] == "casa")
    r = mn.casar_lista("あいおい", "網走郡津別町", LISTA_FIXTURE)
    checa("homônima resolvida pelo município -> casa",
          r["estado"] == "casa" and r.get("homonimas") == 1)
    r = mn.casar_lista("あいおい", "青森県青森市", LISTA_FIXTURE)
    checa("a outra あいおい é de outro tipo de instalação",
          r["estado"] in ("casa", "ambiguo"))
    r = mn.casar_lista("わきのさわ", "むつ市", LISTA_FIXTURE)
    checa("ausente -> fora", r["estado"] == "fora")
    r = mn.casar_lista("しらぬか", "札幌市", LISTA_FIXTURE)
    checa("nome certo, município errado -> NÃO casa",
          r["estado"] != "casa")


LISTA_FIXTURE_V2 = """千葉エリア
コンビニRVパーク ローソン 富浦インター（とみうらインター）店
千葉県南房総市富浦町福澤873
施設詳細
RVパーク 道の駅とみうら
千葉県南房総市富浦町青木123
施設詳細
福島エリア
RVパークリステル猪苗代
福島県耶麻郡猪苗代町川桁字天王坂2414
施設詳細
RVパーク 道の駅猪苗代
福島県耶麻郡猪苗代町大字堅田字五百苅1番地
施設詳細
RVパーク Roots 猪苗代 School Area
福島県耶麻郡猪苗代町山潟港志田191
施設詳細
"""


def teste_lista_v2():
    print("K1 v2 — o refinamento medido")
    # a v1 casa o konbini (o falso positivo real); a v2, não
    r1 = mn.casar_lista("とみうら", "南房総市",
                        LISTA_FIXTURE_V2.split("RVパーク 道の駅とみうら")[0])
    checa("v1 casaria o konbini (o defeito medido)",
          r1["estado"] == "casa")
    r2 = mn.casar_lista_v2("とみうら", "南房総市", LISTA_FIXTURE_V2)
    checa("v2 casa a instalação da estação, não a loja",
          r2["estado"] == "casa" and "道の駅とみうら"
          in r2["entrada"]["instalacao"])
    # 猪苗代: 3 no mesmo município; a 道の駅 desambigua
    r = mn.casar_lista_v2("猪苗代", "耶麻郡猪苗代町", LISTA_FIXTURE_V2)
    checa("v2 desambigua 猪苗代 pela 道の駅",
          r["estado"] == "casa"
          and r.get("desambiguacao") == "nome 道の駅<nome>")
    r = mn.casar_lista("猪苗代", "耶麻郡猪苗代町", LISTA_FIXTURE_V2)
    checa("v1 deixava 猪苗代 ambíguo", r["estado"] == "ambiguo")


LISTA_FIXTURE_V3 = """青森エリア
RVパークみちのくはしかみ
青森県三戸郡階上町道仏字笹畑53-15
施設詳細
RVパーク 道の駅ならは
福島県双葉郡楢葉町山田岡字大堤入22番地の1
施設詳細
星おどるRVパークおだいとう
北海道野付郡別海町尾岱沼岬町65
施設詳細
ＲＶパーク応徳温泉 道の駅六合
群馬県吾妻郡中之条町小雨21-1
施設詳細
"""


def teste_lista_v3():
    print("K1 v3 — só a forma '道の駅<nome>'")
    # os falsos positivos reais da v1/v2: instalação de
    # terceiro nomeada pelo LUGAR, mesmo município
    r = mn.casar_lista_v3("はしかみ", "三戸郡階上町", LISTA_FIXTURE_V3)
    checa("v3 rejeita みちのくはしかみ (oficina, não a estação)",
          r["estado"] == "fora")
    r = mn.casar_lista_v3("おだいとう", "野付郡別海町", LISTA_FIXTURE_V3)
    checa("v3 rejeita 星おどるおだいとう (fazenda, não a estação)",
          r["estado"] == "fora")
    r = mn.casar_lista_v3("ならは", "双葉郡楢葉町", LISTA_FIXTURE_V3)
    checa("v3 casa 道の駅ならは", r["estado"] == "casa")
    r = mn.casar_lista_v3("ならは", "いわき市", LISTA_FIXTURE_V3)
    checa("v3: município errado -> NÃO casa",
          r["estado"] != "casa")
    # nome curto embutido no nome da instalação (o caso 六合)
    r = mn.casar_lista_v3("六合", "吾妻郡中之条町", LISTA_FIXTURE_V3)
    checa("v3 casa 六合 embutida (応徳温泉 道の駅六合)",
          r["estado"] == "casa")


def main():
    teste_pet()
    teste_kurumatabi()
    teste_lista()
    teste_lista_v2()
    teste_lista_v3()
    print()
    if FALHAS:
        print(f"{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("teste_piloto_marcadores: tudo verde")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
