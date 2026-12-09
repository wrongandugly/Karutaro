#!/usr/bin/env python3
"""Suíte offline da rota de preços pelo JSON oficial da rede
(banhos/preco_json.py) — zero rede.

Exercita: o mapeamento loja->código (só 快活CLUB, pela URL
oficial), a seleção da tabela vigente (a regra do JS oficial
shop_detail.js: janela datada contendo agora vence; a sem
data é a reserva; shop_code divergente não mapeia), as
linhas da tabela lidas pelo MESMO extrator dos cafés (com a
guarda do acréscimo), o degrau completo com a busca injetada
(sucesso, queda pro degrau seguinte, divergência terminal
com a página) e o engate no ler_loja (JSON antes do olho;
olho só quando o JSON falha).

Rodar: python3 -m banhos.teste_preco_json
"""

import json
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))

from banhos import cafes, preco_imagem, preco_json   # noqa: E402

_FALHAS = []
AGORA = datetime(2026, 12, 9, 12, 0)
URL_PAG = "https://www.kaikatsu.jp/shop/detail/20389.html"
URL_JSON = "https://www.kaikatsu.jp/public/20389.json"
LOJA = {"id": "kaikatsu-teste", "nome": "快活CLUB テスト店",
        "rede": "kaikatsu-club", "url_oficial": URL_PAG}
ANOT = "土日・祝日はパック料金に220円が加算されます。"


def _check(nome, cond, detalhe=""):
    if cond:
        print(f"  ok  {nome}")
    else:
        print(f"  FALHOU  {nome} {detalhe}")
        _FALHAS.append(nome)


def _registro(shop, start, menor, ini="235500", fim="20990401"):
    reg = {"shop_code": shop, "start_date": start,
           "start_time": ini if start else "",
           "end_date": fim if start else "", "end_time": "",
           "annotation_weekend_1": ANOT,
           "open_weekday_3h_taxfee": menor,
           "open_weekday_6h_taxfee": menor + 400,
           "open_weekend_3h_taxfee": menor + 220}
    return reg


def _doc_json(registros):
    return json.dumps(registros)


# ------------------------------------------------------------------
# Mapeamento e seleção da tabela vigente
# ------------------------------------------------------------------

def teste_codigo():
    _check("código: URL oficial da loja mapeia",
           preco_json.codigo_loja(LOJA) == "20389")
    _check("código: outra rede não mapeia",
           preco_json.codigo_loja(
               {"rede": "outra", "url_oficial": URL_PAG}) is None)
    _check("código: URL fora do padrão não mapeia",
           preco_json.codigo_loja(
               {"rede": "kaikatsu-club",
                "url_oficial": "https://ex.jp/shop/20389"}) is None)
    _check("código: URL do JSON monta certo",
           preco_json.url_json("20389") == URL_JSON)


def teste_selecao():
    doc = [_registro(20389, "", 590),
           _registro(20389, "20261115", 600)]
    reg = preco_json.seleciona_registro(doc, "20389", AGORA)
    _check("seleção: janela vigente vence a reserva",
           reg is not None and reg["open_weekday_3h_taxfee"] == 600)
    reg = preco_json.seleciona_registro(
        doc, "20389", datetime(2026, 11, 1, 12, 0))
    _check("seleção: antes da janela, vale a reserva",
           reg is not None and reg["open_weekday_3h_taxfee"] == 590)
    reg = preco_json.seleciona_registro(
        [_registro(20389, "20270101", 700)], "20389", AGORA)
    _check("seleção: só janela futura = sem tabela (None)",
           reg is None)
    _check("seleção: lista vazia = None",
           preco_json.seleciona_registro([], "20389", AGORA) is None)
    _check("seleção: documento que não é lista = None",
           preco_json.seleciona_registro({"x": 1}, "20389", AGORA)
           is None)
    doc_loja_errada = [_registro(99999, "", 590)]
    _check("seleção: shop_code de outra loja não mapeia",
           preco_json.seleciona_registro(
               doc_loja_errada, "20389", AGORA) is None)
    doc_data_ruim = [_registro(20389, "15/11/2026", 600)]
    _check("seleção: data em formato novo = None (não chuta)",
           preco_json.seleciona_registro(
               doc_data_ruim, "20389", AGORA) is None)


# ------------------------------------------------------------------
# Linhas da tabela + o MESMO extrator (guarda do acréscimo)
# ------------------------------------------------------------------

def teste_linhas_e_extrator():
    reg = _registro(20389, "", 650)
    reg["booth_weekday_3h_taxfee"] = 1100
    reg["open_weekday_nightA_taxfee"] = 1380
    reg["night_pack_A_time"] = 12
    frags = preco_json.linhas_do_registro(reg)
    _check("linhas: anotação do acréscimo entra como fragmento",
           ANOT in frags)
    fato, duv = cafes._extrai_preco_pacote([(URL_JSON, frags)])
    _check("linhas: menor pacote pelo extrator (650, não 220)",
           fato["veredito"] == "PODE" and fato["valor"] == 650,
           str(fato))
    _check("linhas: citação é a linha da tabela",
           fato["trecho"] == "3時間パック 650円"
           and fato["url"] == URL_JSON, str(fato))


# ------------------------------------------------------------------
# O degrau completo (busca injetada)
# ------------------------------------------------------------------

def _busca_fake(texto_por_url, falhar=()):
    def buscar(url):
        if url in falhar:
            raise RuntimeError("fora do ar")
        return {"texto": texto_por_url[url], "via": "fake",
                "url": url, "foto_em": None}
    return buscar


def teste_degrau():
    doc = _doc_json([_registro(20389, "", 650)])
    buscar = _busca_fake({URL_JSON: doc})
    fato, duv, div = preco_json.ler_preco_json(
        LOJA, [], cafes._extrai_preco_pacote, buscar_fn=buscar,
        agora=AGORA)
    _check("degrau: fato nasce do JSON (650/PODE)",
           fato is not None and fato["valor"] == 650
           and fato["veredito"] == "PODE" and not div, str(fato))
    _check("degrau: fato marcado como json_oficial, com citação",
           fato["leitura"] == "json_oficial"
           and fato["fonte_json"] == URL_JSON
           and fato["url"] == URL_JSON
           and "650" in fato["trecho"], str(fato))

    fato, duv, div = preco_json.ler_preco_json(
        LOJA, [], cafes._extrai_preco_pacote,
        buscar_fn=_busca_fake({}, falhar={URL_JSON}), agora=AGORA)
    _check("degrau: JSON fora do ar cai pro seguinte, sem fato",
           fato is None and not div and not duv)

    fato, duv, div = preco_json.ler_preco_json(
        LOJA, [], cafes._extrai_preco_pacote,
        buscar_fn=_busca_fake({URL_JSON: "<html>não é json</html>"}),
        agora=AGORA)
    _check("degrau: resposta que não é JSON cai pro seguinte",
           fato is None and not div)

    fato, duv, div = preco_json.ler_preco_json(
        LOJA, [], cafes._extrai_preco_pacote,
        buscar_fn=_busca_fake({URL_JSON: "[]"}), agora=AGORA)
    _check("degrau: loja sem tabela (lista vazia) cai pro seguinte",
           fato is None and not div)

    chamadas = []

    def buscar_espia(url):
        chamadas.append(url)
        return {"texto": doc, "via": "fake", "url": url,
                "foto_em": None}

    fato, duv, div = preco_json.ler_preco_json(
        {"rede": "outra", "url_oficial": URL_PAG}, [],
        cafes._extrai_preco_pacote, buscar_fn=buscar_espia,
        agora=AGORA)
    _check("degrau: loja fora do mapa nem busca o JSON",
           fato is None and chamadas == [])


def teste_divergencia():
    doc = _doc_json([_registro(20389, "", 600)])
    buscar = _busca_fake({URL_JSON: doc})
    # A página em texto corrobora o JSON: o fato passa.
    pags = [(URL_PAG, ["3時間パック 600円でご利用いただけます"])]
    fato, duv, div = preco_json.ler_preco_json(
        LOJA, pags, cafes._extrai_preco_pacote, buscar_fn=buscar,
        agora=AGORA)
    _check("divergência: página que corrobora não bloqueia",
           fato is not None and fato["valor"] == 600 and not div,
           str(fato))
    # FAQ oficial responde OUTRO preço em texto: divergência.
    pags = [(URL_PAG, ["3時間パックはいくらですか？ 550円です"])]
    fato, duv, div = preco_json.ler_preco_json(
        LOJA, pags, cafes._extrai_preco_pacote, buscar_fn=buscar,
        agora=AGORA)
    _check("divergência: FAQ com outro preço = NÃO DIZ + dúvida",
           fato is None and div and len(duv) == 1
           and duv[0]["valores"] == [600, 550], str(duv))
    # Só a anotação do acréscimo na página: NÃO é divergência.
    pags = [(URL_PAG, [ANOT])]
    fato, duv, div = preco_json.ler_preco_json(
        LOJA, pags, cafes._extrai_preco_pacote, buscar_fn=buscar,
        agora=AGORA)
    _check("divergência: anotação do acréscimo não diverge",
           fato is not None and fato["valor"] == 600 and not div,
           str(fato))


# ------------------------------------------------------------------
# Engate no ler_loja: JSON antes do olho
# ------------------------------------------------------------------

HTML_LOJA = (
    '<html><body>'
    '<p>シャワー（無料）</p><p>鍵付完全個室</p>'
    '<section id="area1"><h2>料金表 PRICE</h2>'
    '<figure class="price-img">'
    '<img src="../images/tabela.png" alt=""></figure>'
    '</section></body></html>')


class _OrcFake:
    def __init__(self, respostas):
        self.usadas = 0
        self.teto = 12
        self.respostas = respostas

    def buscar(self, url):
        self.usadas += 1
        r = self.respostas[url]
        if isinstance(r, Exception):
            raise r
        return {"texto": r, "via": "fake", "url": url,
                "foto_em": None}


def _espia_imagem(chamadas):
    def espia(pags, ext, bloqueados=()):
        chamadas.append(pags)
        fato = {"valor": 999, "veredito": "PODE",
                "fonte": "site oficial",
                "url": "https://www.kaikatsu.jp/shop/images/t.png",
                "trecho": "3時間パック 999円",
                "casamento": "3時間パック 999円",
                "data": "2026-12-09", "fonte_unica": True,
                "camada": None, "leitura": "imagem_olho",
                "imagem": "https://www.kaikatsu.jp/shop/images/t.png"}
        return fato, [], 2
    return espia


def teste_integracao():
    doc = _doc_json([_registro(20389, "", 650)])
    chamadas_img = []
    original = preco_imagem.ler_preco_imagem
    preco_imagem.ler_preco_imagem = _espia_imagem(chamadas_img)
    try:
        orc = _OrcFake({URL_PAG: HTML_LOJA, URL_JSON: doc})
        ficha = cafes.ler_loja(dict(LOJA), orc=orc)
    finally:
        preco_imagem.ler_preco_imagem = original
    pacote = ficha["ficha"]["preco_pacote"]
    _check("integração: pacote vem do JSON (650/PODE)",
           pacote["valor"] == 650 and pacote["veredito"] == "PODE",
           str(pacote))
    _check("integração: olho NÃO é chamado quando o JSON resolve",
           chamadas_img == [] and ficha["chamadas_olho"] == 0)
    _check("integração: URL do JSON entra nas fontes da ficha",
           URL_JSON in ficha["fontes"])

    chamadas_img = []
    preco_imagem.ler_preco_imagem = _espia_imagem(chamadas_img)
    try:
        orc = _OrcFake({URL_PAG: HTML_LOJA,
                        URL_JSON: RuntimeError("fora do ar")})
        ficha = cafes.ler_loja(dict(LOJA), orc=orc)
    finally:
        preco_imagem.ler_preco_imagem = original
    pacote = ficha["ficha"]["preco_pacote"]
    _check("integração: JSON fora do ar cai pro olho (999)",
           pacote["valor"] == 999 and len(chamadas_img) == 1,
           str(pacote))


def main():
    teste_codigo()
    teste_selecao()
    teste_linhas_e_extrator()
    teste_degrau()
    teste_divergencia()
    teste_integracao()
    if _FALHAS:
        print(f"\n{len(_FALHAS)} FALHA(S): {_FALHAS}")
        return 1
    print("\nTODOS OS TESTES DO PREÇO-JSON PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
