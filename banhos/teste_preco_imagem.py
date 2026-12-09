#!/usr/bin/env python3
"""Suíte offline do leitor de tabela de preços em IMAGEM
(banhos/preco_imagem.py) — zero rede: download e olho são
injetados (fakes), como nas suítes da frota.

Cobre: a detecção de candidatas (contexto de preço, raster
só, bloqueio do chamador, dedupe), o parse da resposta do
olho (JSON puro, com cerca, lixo), o algoritmo inteiro com os
extratores REAIS da fatia (o pacote dos cafés e o preço do
onsen lidos da transcrição), as recusas honestas (banner sem
tabela, tabela +税 fora do padrão, olho fora do ar, imagens
divergentes) e o teto de chamadas de olho por ficha.

O gabarito AO VIVO (5 tabelas reais da 快活CLUB com verdade
de campo por rota independente) fica em
banhos/gabarito_preco_imagem.json — esta suíte é o portão
offline; o gabarito é a prova de campo do algoritmo.

Rodar: python3 -m banhos.teste_preco_imagem
"""

import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))

from banhos import cafes, leitor, preco_imagem  # noqa: E402

_FALHAS = []


def _check(nome, cond, detalhe=""):
    if cond:
        print(f"  ok  {nome}")
    else:
        print(f"  FALHOU  {nome} {detalhe}")
        _FALHAS.append(nome)


PAG = "https://loja.ex.jp/detail/1.html"
IMG_TAB = "https://loja.ex.jp/images/tabela.png"
IMG_BANNER = "https://loja.ex.jp/images/banner.png"

HTML_LOJA = """
<html><body>
<section id="area1">
  <h2><span>料金表<i>PRICE</i></span></h2>
  <figure class="price-img"><img src="../images/tabela.png" alt=""></figure>
</section>
<img src="../images/banner.png" alt="キャンペーン">
<img src="../common/svg/logo.svg" alt="logo">
</body></html>
"""

LINHAS_TABELA = [
    "土日・祝日はパック料金に220円が加算されます",
    "ご利用時間 飲み放題カフェ ブース 鍵付完全個室",
    "基本料金 最初の30分 230円 290円 380円",
    "3時間パック 650円 1,100円 1,420円",
    "6時間パック 1,050円 1,760円 2,110円",
    "ナイト8時間パック 950円 1,800円 2,110円",
]


def _olho_fake(linhas, provedor="fake", modelo="fake-1"):
    def fn(raw, mime):
        return json.dumps({"linhas": linhas, "ilegivel": False}), \
            provedor, modelo
    return fn


def _baixar_fake(url):
    return b"\x89PNG-fake", "image/png"


def teste_candidatos():
    urls = preco_imagem.candidatos_imagem(HTML_LOJA, PAG)
    _check("candidatos: a tabela da seção de preço entra",
           urls == [IMG_TAB], str(urls))
    urls = preco_imagem.candidatos_imagem(
        HTML_LOJA, PAG, bloqueados=("tabela",))
    _check("candidatos: bloqueio do chamador respeitado",
           urls == [])
    html_sem = '<img src="foto.jpg" alt="外観">'
    _check("candidatos: foto sem contexto de preço fica fora",
           preco_imagem.candidatos_imagem(html_sem, PAG) == [])
    html_alt = '<img src="p.jpg" alt="料金表">'
    _check("candidatos: alt com 料金 sustenta a candidata",
           preco_imagem.candidatos_imagem(html_alt, PAG)
           == ["https://loja.ex.jp/detail/p.jpg"])


def teste_parse():
    r = preco_imagem.parse_resposta_olho(
        '{"linhas": ["a 100円"], "ilegivel": false}')
    _check("parse: JSON puro", r == (["a 100円"], False))
    r = preco_imagem.parse_resposta_olho(
        '```json\n{"linhas": [], "ilegivel": true}\n```')
    _check("parse: JSON com cerca e ilegível", r == ([], True))
    _check("parse: lixo = None",
           preco_imagem.parse_resposta_olho("não é json") is None)
    _check("parse: sem linhas = None",
           preco_imagem.parse_resposta_olho('{"x": 1}') is None)


def teste_algoritmo_cafe():
    fato, duv, chamadas = preco_imagem.ler_preco_imagem(
        [(PAG, HTML_LOJA)], cafes._extrai_preco_pacote,
        olho_fn=_olho_fake(LINHAS_TABELA), baixar_fn=_baixar_fake)
    _check("café: menor pacote da transcrição = 650/PODE",
           fato is not None and fato["valor"] == 650
           and fato["veredito"] == "PODE", str(fato))
    _check("café: fato carrega a procedência da imagem",
           fato["url"] == IMG_TAB and fato["imagem"] == IMG_TAB
           and fato["leitura"] == "imagem_olho"
           and fato["olho"]["provedor"] == "fake")
    _check("café: casamento dentro do trecho (procedência)",
           fato["casamento"] in fato["trecho"]
           and "650" in fato["trecho"])
    _check("café: fato confirmado por 2 transcrições (2 chamadas)",
           chamadas == 2 and fato.get("confirmado") is True)


def teste_algoritmo_onsen():
    linhas = ["料金表", "入浴料 大人 800円 小人 400円",
              "貸切風呂 1回 2,000円"]
    fato, duv, chamadas = preco_imagem.ler_preco_imagem(
        [(PAG, HTML_LOJA)], leitor._extrai_preco,
        olho_fn=_olho_fake(linhas), baixar_fn=_baixar_fake)
    _check("onsen: preço do adulto da transcrição = 800/PODE",
           fato is not None and fato["valor"] == 800
           and fato["veredito"] == "PODE", str(fato))


def teste_recusas():
    # Banner: transcrição sem padrão de pacote = sem fato.
    fato, duv, _ = preco_imagem.ler_preco_imagem(
        [(PAG, HTML_LOJA)], cafes._extrai_preco_pacote,
        olho_fn=_olho_fake(["サービスが更に充実！",
                            "無料モーニング食べ放題"]),
        baixar_fn=_baixar_fake)
    _check("recusa: banner não vira fato", fato is None)
    # Tabela +税 (sem imposto): fora do padrão da ficha.
    fato, duv, _ = preco_imagem.ler_preco_imagem(
        [(PAG, HTML_LOJA)], cafes._extrai_preco_pacote,
        olho_fn=_olho_fake(["3時間パック 991円+税",
                            "6時間パック 1,400円+税"]),
        baixar_fn=_baixar_fake)
    _check("recusa: tabela +税 não entra, com dúvida",
           fato is None and any("+税" in d["motivo"] for d in duv),
           str(duv))
    # Olho fora do ar: sem fato, sem exceção, ficha segue.
    def olho_quebrado(raw, mime):
        raise RuntimeError("olho sem chave")
    fato, duv, chamadas = preco_imagem.ler_preco_imagem(
        [(PAG, HTML_LOJA)], cafes._extrai_preco_pacote,
        olho_fn=olho_quebrado, baixar_fn=_baixar_fake)
    _check("recusa: olho fora do ar = sem fato, sem crash",
           fato is None and chamadas == 1)
    # Ilegível: sem fato.
    fato, duv, _ = preco_imagem.ler_preco_imagem(
        [(PAG, HTML_LOJA)], cafes._extrai_preco_pacote,
        olho_fn=lambda r, m: ('{"linhas": [], "ilegivel": true}',
                              "fake", "fake-1"),
        baixar_fn=_baixar_fake)
    _check("recusa: ilegível = sem fato", fato is None)


def teste_teto_e_divergencia():
    html3 = "".join(
        f'<figure class="price-img"><img src="t{i}.png"></figure>'
        for i in range(3))
    contador = {"n": 0}

    def olho_conta(raw, mime):
        contador["n"] += 1
        return _olho_fake(LINHAS_TABELA)(raw, mime)
    fato, duv, chamadas = preco_imagem.ler_preco_imagem(
        [(PAG, html3)], cafes._extrai_preco_pacote,
        olho_fn=olho_conta, baixar_fn=_baixar_fake)
    _check("teto: no máximo 2 chamadas de olho por ficha",
           chamadas <= preco_imagem.MAX_IMAGENS and contador["n"] <= 2,
           f"chamadas={chamadas}")
    # Confirmação divergente: a 2ª transcrição da MESMA imagem
    # extrai outro valor = fato não entra + dúvida.
    respostas = iter([
        (json.dumps({"linhas": ["3時間パック 650円"],
                     "ilegivel": False}), "fake", "fake-1"),
        (json.dumps({"linhas": ["3時間パック 700円"],
                     "ilegivel": False}), "fake", "fake-1")])
    fato, duv, _ = preco_imagem.ler_preco_imagem(
        [(PAG, html3)], cafes._extrai_preco_pacote,
        olho_fn=lambda r, m: next(respostas), baixar_fn=_baixar_fake)
    _check("confirmação divergente = sem fato + dúvida",
           fato is None
           and any("divergem" in d["motivo"] for d in duv), str(duv))
    # Banner consome a 1ª chamada; a tabela rende fato na 2ª,
    # mas sem orçamento pra confirmar = NÃO entra.
    respostas2 = iter([
        (json.dumps({"linhas": ["サービスが更に充実！"],
                     "ilegivel": False}), "fake", "fake-1"),
        (json.dumps({"linhas": ["3時間パック 650円"],
                     "ilegivel": False}), "fake", "fake-1")])
    fato, duv, chamadas = preco_imagem.ler_preco_imagem(
        [(PAG, html3)], cafes._extrai_preco_pacote,
        olho_fn=lambda r, m: next(respostas2), baixar_fn=_baixar_fake)
    _check("fato sem confirmação (orçamento) = sem fato + dúvida",
           fato is None and chamadas == 2
           and any("confirmação" in d["motivo"] for d in duv),
           str(duv))


def teste_integracao_cafe():
    """ler_loja com a busca injetada: página sem preço em texto
    e com a tabela em imagem — o pacote nasce da transcrição."""
    html = (
        '<html><body>'
        '<p>シャワー（無料）</p><p>鍵付完全個室</p>'
        '<section id="area1"><h2>料金表 PRICE</h2>'
        '<figure class="price-img">'
        '<img src="../images/tabela.png" alt=""></figure>'
        '</section></body></html>')

    class OrcFake:
        def __init__(self):
            self.usadas = 0
            self.teto = 12

        def buscar(self, url):
            self.usadas += 1
            return {"texto": html, "via": "fake", "url": url,
                    "foto_em": None}

    original = preco_imagem.ler_preco_imagem
    preco_imagem.ler_preco_imagem = \
        lambda pags, ext, bloqueados=(): original(
            pags, ext, bloqueados=bloqueados,
            olho_fn=_olho_fake(LINHAS_TABELA),
            baixar_fn=_baixar_fake)
    try:
        ficha = cafes.ler_loja(
            {"id": "cafe-img", "nome": "Café Teste",
             "url_oficial": PAG}, orc=OrcFake())
    finally:
        preco_imagem.ler_preco_imagem = original
    pacote = ficha["ficha"]["preco_pacote"]
    _check("integração café: pacote vem da imagem (650/PODE)",
           pacote["valor"] == 650 and pacote["veredito"] == "PODE",
           str(pacote))
    _check("integração café: chuveiro segue do texto",
           ficha["ficha"]["chuveiro"]["veredito"] == "PODE")
    _check("integração café: imagem entra nas fontes da ficha",
           IMG_TAB in ficha["fontes"])


def _png_falso(w, h):
    import struct
    return (b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR"
            + struct.pack(">II", w, h) + b"\x08\x06\x00\x00\x00")


def teste_dimensoes_e_ordem():
    _check("dimensões: PNG lido do cabeçalho",
           preco_imagem._dimensoes(_png_falso(1000, 1613))
           == (1000, 1613))
    _check("dimensões: lixo = None",
           preco_imagem._dimensoes(b"isto nao e imagem") is None)
    # Banner primeiro no documento, tabela depois: a forma
    # manda a tabela pro olho primeiro.
    html = ('<figure class="price-img">'
            '<img src="banner.png"></figure>'
            '<figure class="price-img">'
            '<img src="tabela.png"></figure>')
    base = "https://loja.ex.jp/"
    baixas = {base + "banner.png": (_png_falso(1000, 200),
                                     "image/png"),
              base + "tabela.png": (_png_falso(1000, 1600),
                                    "image/png")}
    vistos = []

    def olho_registra(raw, mime):
        vistos.append(preco_imagem._dimensoes(raw))
        return _olho_fake(LINHAS_TABELA)(raw, mime)
    fato, duv, chamadas = preco_imagem.ler_preco_imagem(
        [(base, html)], cafes._extrai_preco_pacote,
        olho_fn=olho_registra,
        baixar_fn=lambda u: baixas[u])
    _check("ordem: a tabela (retrato) vai ao olho antes do banner",
           vistos and vistos[0] == (1000, 1600), str(vistos))
    _check("ordem: fato nasce da tabela", fato is not None
           and fato["imagem"] == base + "tabela.png")


def main():
    teste_candidatos()
    teste_parse()
    teste_algoritmo_cafe()
    teste_algoritmo_onsen()
    teste_recusas()
    teste_teto_e_divergencia()
    teste_dimensoes_e_ordem()
    teste_integracao_cafe()
    if _FALHAS:
        print(f"\n{len(_FALHAS)} FALHA(S): {_FALHAS}")
        return 1
    print("\nTODOS OS TESTES DO PREÇO EM IMAGEM PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
