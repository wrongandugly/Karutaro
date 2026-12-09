#!/usr/bin/env python3
"""Suíte offline da categoria CAFÉS COM CHUVEIRO da fatia de
banhos — zero rede.

Exercita o leitor de cafés (banhos/cafes.py) com páginas
sintéticas (os extratores recebem [(url, fragmentos)]), o
validador de procedência, e a seção da página
(banhos/secao_cafes.py + o engate em banhos/montagem.py):
vereditos, preço gratuito/pago, 24h (com a armadilha do
cabeçalho de lojas vizinhas), sala privativa, loja da fila
sem veredito e a separação das categorias (ficha de café
nunca vira bloco de onsen).

Rodar: python3 -m banhos.teste_cafes
"""

import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))

from banhos import cafes, montagem, secao_cafes   # noqa: E402

_FALHAS = []


def _check(nome, cond, detalhe=""):
    if cond:
        print(f"  ok  {nome}")
    else:
        print(f"  FALHOU  {nome} {detalhe}")
        _FALHAS.append(nome)


def _pag(frags, url="https://loja.ex.jp/detail/1.html"):
    return [(url, frags)]


# ------------------------------------------------------------------
# Extratores
# ------------------------------------------------------------------

def teste_chuveiro():
    f, d = cafes._extrai_chuveiro(_pag(["シャワー（無料）"]))
    _check("chuveiro: selo gratuito = PODE", f["veredito"] == "PODE"
           and f["valor"] is True and not d)
    f, d = cafes._extrai_chuveiro(_pag(["シャワー（有料）"]))
    _check("chuveiro: selo pago = PODE", f["veredito"] == "PODE"
           and f["valor"] is True)
    f, d = cafes._extrai_chuveiro(_pag(["ドリンクバー完備"]))
    _check("chuveiro: silêncio = NÃO DIZ", f["veredito"] == "NAO_DIZ")
    f, d = cafes._extrai_chuveiro(
        _pag(["シャワー（無料）"], "https://a.ex.jp/") +
        _pag(["シャワー設備はございません"], "https://b.ex.jp/"))
    _check("chuveiro: divergência = NÃO DIZ + dúvida",
           f["veredito"] == "NAO_DIZ" and len(d) == 1)
    f, d = cafes._extrai_chuveiro(_pag(["シャワーはありますか？"]))
    _check("chuveiro: pergunta de FAQ não sustenta veredito",
           f["veredito"] == "NAO_DIZ")


def teste_preco_chuveiro():
    f, d = cafes._extrai_preco_chuveiro(_pag(["シャワー（無料）"]))
    _check("preço chuveiro: gratuito = 0/PODE",
           f["veredito"] == "PODE" and f["valor"] == 0)
    f, d = cafes._extrai_preco_chuveiro(
        _pag(["シャワー（有料）", "シャワー30分330円（税込）"]))
    _check("preço chuveiro: valor em texto = 330/PODE",
           f["veredito"] == "PODE" and f["valor"] == 330)
    f, d = cafes._extrai_preco_chuveiro(_pag(["シャワー（有料）"]))
    _check("preço chuveiro: pago sem valor em texto = NÃO DIZ",
           f["veredito"] == "NAO_DIZ")


def teste_preco_pacote():
    f, d = cafes._extrai_preco_pacote(
        _pag(["ナイトパック8時間 2,480円", "3時間パック 1,200円"]))
    _check("preço pacote: menor em texto vence",
           f["veredito"] == "PODE" and f["valor"] == 1200)
    f, d = cafes._extrai_preco_pacote(_pag(["料金表は画像です"]))
    _check("preço pacote: sem texto = NÃO DIZ",
           f["veredito"] == "NAO_DIZ")
    f, d = cafes._extrai_preco_pacote(
        _pag(["土日・祝日はパック料金に220円が加算されます",
              "3時間パック 650円"]))
    _check("preço pacote: acréscimo de fim de semana não é pacote",
           f["veredito"] == "PODE" and f["valor"] == 650)
    f, d = cafes._extrai_preco_pacote(
        _pag(["土日・祝日はパック料金に220円が加算されます"]))
    _check("preço pacote: só o acréscimo = NÃO DIZ",
           f["veredito"] == "NAO_DIZ")


def teste_24h():
    f, d = cafes._extrai_24h(_pag(["年中無休・24時間営業"]))
    _check("24h: declaração da loja = PODE",
           f["veredito"] == "PODE" and f["valor"] is True)
    f, d = cafes._extrai_24h(
        _pag(["近隣店舗のご案内(年中無休24 時間営業)"]))
    _check("24h: cabeçalho de lojas vizinhas NÃO sustenta",
           f["veredito"] == "NAO_DIZ")
    f, d = cafes._extrai_24h(_pag(["営業時間 9:00〜26:00"]))
    _check("24h: horário declarado não-24h = NAO_PODE",
           f["veredito"] == "NAO_PODE")


def teste_sala_privativa():
    f, d = cafes._extrai_sala_privativa(_pag(["鍵付完全個室"]))
    _check("privativa: selo = TEM/PODE", f["valor"] == "TEM"
           and f["veredito"] == "PODE")
    f, d = cafes._extrai_sala_privativa(_pag(["リクライニングシート"]))
    _check("privativa: silêncio = NÃO DIZ",
           f["veredito"] == "NAO_DIZ")


def teste_validador():
    ficha = {"ficha": {"preco_chuveiro": {
        "valor": 500, "veredito": "PODE", "fonte": "site oficial",
        "url": "https://loja.ex.jp/", "trecho": "シャワー（有料）",
        "casamento": "シャワー（有料）", "data": "2026-12-07",
        "fonte_unica": True}}}
    duv = cafes.validar(ficha)
    _check("validador: preço sem o número no trecho cai",
           ficha["ficha"]["preco_chuveiro"]["veredito"] == "NAO_DIZ"
           and len(duv) == 1)
    ficha = {"ficha": {"preco_chuveiro": {
        "valor": 0, "veredito": "PODE", "fonte": "site oficial",
        "url": "https://loja.ex.jp/", "trecho": "シャワー（無料）",
        "casamento": "シャワー（無料）", "data": "2026-12-07",
        "fonte_unica": True}}}
    duv = cafes.validar(ficha)
    _check("validador: gratuito com selo no trecho fica",
           ficha["ficha"]["preco_chuveiro"]["veredito"] == "PODE"
           and not duv)


# ------------------------------------------------------------------
# Seção da página + engate na montagem
# ------------------------------------------------------------------

def _fato(valor, veredito, trecho="trecho oficial"):
    return {"valor": valor, "veredito": veredito,
            "fonte": "site oficial", "url": "https://loja.ex.jp/",
            "trecho": trecho, "casamento": "x",
            "data": "2026-12-07", "fonte_unica": True}


def _nao_diz():
    return {"valor": None, "veredito": "NAO_DIZ", "fonte": None,
            "url": None, "trecho": None, "casamento": None,
            "data": "2026-12-07", "fonte_unica": True}


FICHA_CAFE = {
    "id": "cafe-teste", "nome": "快活CLUB テスト店",
    "rede": "kaikatsu-club", "prefeitura": "長野県",
    "municipio": "テスト市", "tipo": "cafe_chuveiro",
    "gerado_em": "2026-12-07", "modo": "fatia_banhos_cafes_v1",
    "fontes": ["https://loja.ex.jp/"], "chamadas": 1,
    "ficha": {
        "chuveiro": _fato(True, "PODE", "シャワー（無料）"),
        "preco_chuveiro": _fato(0, "PODE", "シャワー（無料）"),
        "preco_pacote": _nao_diz(),
        "funcionamento_24h": _nao_diz(),
        "sala_privativa": _fato("TEM", "PODE", "鍵付完全個室"),
    },
    "duvidas": [],
}

FILA_CAFE = [
    {"id": "cafe-teste", "nome": "快活CLUB テスト店",
     "rede": "kaikatsu-club", "prefeitura": "長野県",
     "municipio": "テスト市", "url_oficial": "https://loja.ex.jp/",
     "fonte_lista": {"nome": "lista", "url": "https://lista.jp/"}},
    {"id": "cafe-fila", "nome": "快活CLUB ミライ店",
     "rede": "kaikatsu-club", "prefeitura": "新潟県",
     "municipio": "ミライ市", "url_oficial": "https://mirai.ex.jp/",
     "fonte_lista": {"nome": "lista", "url": "https://lista.jp/"}},
]


def teste_secao():
    html, pulse = secao_cafes.render(FILA_CAFE,
                                     {"cafe-teste": FICHA_CAFE})
    _check("seção: título da categoria presente",
           "Cafés com chuveiro" in html)
    _check("seção: pulse conta 1 lida de 2",
           "1 lida(s)" in pulse and "2 lojas" in pulse)
    _check("seção: chuveiro PODE renderiza",
           "Tem chuveiro?" in html and "<b>PODE</b>" in html)
    _check("seção: chuveiro gratuito renderiza ¥0",
           "¥0 — gratuito" in html)
    _check("seção: privativa TEM renderiza", "<b>TEM</b>" in html)
    _check("seção: evidência com citação",
           "シャワー（無料）" in html and "07/12/2026" in html)
    linha = next((l for l in html.splitlines() if "ミライ店" in l), "")
    _check("seção: loja não lida sem veredito",
           linha != "" and "PODE" not in linha
           and "NÃO DIZ" not in linha)
    html0, pulse0 = secao_cafes.render([], {})
    _check("seção: sem fila, sem seção", html0 == "" and pulse0 == "")


def teste_engate_montagem():
    pagina = montagem.montar([], {}, cafes=(FILA_CAFE,
                                            {"cafe-teste": FICHA_CAFE}))
    _check("engate: página ganha a seção dos cafés",
           "Cafés com chuveiro" in pagina
           and "cafés com chuveiro:" in pagina)
    pagina_sem = montagem.montar([], {})
    _check("engate: sem cafés, página é a dos onsen",
           "Cafés com chuveiro" not in pagina_sem)
    # carregar() filtra a ficha de café do fluxo dos onsen e
    # carregar_cafes() a recolhe na categoria própria:
    import json as _json
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        fichas_dir = tmp / "fichas"
        fichas_dir.mkdir()
        (tmp / "fila.json").write_text(_json.dumps(
            {"lugares": []}), encoding="utf-8")
        (tmp / "fila-cafes.json").write_text(_json.dumps(
            {"lugares": FILA_CAFE}), encoding="utf-8")
        (fichas_dir / "cafe-teste.json").write_text(_json.dumps(
            FICHA_CAFE), encoding="utf-8")
        antigo_dir, antigo_fila = montagem.FICHAS_DIR, montagem.FILA
        montagem.FICHAS_DIR, montagem.FILA = fichas_dir, tmp / "fila.json"
        try:
            _, fichas_on = montagem.carregar()
            lugares_c, fichas_c = montagem.carregar_cafes()
        finally:
            montagem.FICHAS_DIR, montagem.FILA = antigo_dir, antigo_fila
    _check("engate: carregar() separa as categorias",
           "cafe-teste" not in fichas_on
           and "cafe-teste" in fichas_c
           and len(lugares_c) == 2)


def main():
    teste_chuveiro()
    teste_preco_chuveiro()
    teste_preco_pacote()
    teste_24h()
    teste_sala_privativa()
    teste_validador()
    teste_secao()
    teste_engate_montagem()
    if _FALHAS:
        print(f"\n{len(_FALHAS)} FALHA(S): {_FALHAS}")
        return 1
    print("\nTODOS OS TESTES DOS CAFÉS PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
