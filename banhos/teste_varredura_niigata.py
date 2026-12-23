#!/usr/bin/env python3
"""Suíte offline da varredura de Niigata (extração pura)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from banhos.varredura_niigata import extrair_detalhe, extrair_ids
from banhos.varredura_niigata_areas import eh_portal, validar

LISTA = """
<a href="/spot/detail_11596.html">x</a>
<a href="/spot/detail_11357.html">y</a>
<a href="/spot/detail_11596.html">dup</a>
"""

DETALHE = """
<title>福寿温泉 じょんのび館 | 新潟のスポット・体験</title>
<p>住所 新潟県新潟市西蒲区福井4067</p>
<a href="https://niigata-kankou.or.jp/blog/1">blog</a>
<a href="http://jonnobi.com/">公式サイト</a>
"""

ASSOCIACAO = DETALHE.replace("http://jonnobi.com/",
                             "https://www.tsukiokaonsen.gr.jp/")
SOCIAL = DETALHE.replace("http://jonnobi.com/",
                         "https://www.instagram.com/x/")

CASA = {"id": "niigata-abc", "nome": "白玉の湯華鳳",
        "url_oficial": "https://www.kahou.com/",
        "fonte_lista": {"nome": "月岡温泉観光協会",
                        "url": "https://www.tsukiokaonsen.gr.jp/hotel/"}}
OFICIAL = [{"nome": "福寿温泉 じょんのび館",
            "url_oficial": "http://jonnobi.com/"}]


def main():
    assert extrair_ids(LISTA) == ["11596", "11357"]
    nome, municipio, oficial = extrair_detalhe(DETALHE)
    assert nome == "福寿温泉 じょんのび館", nome
    assert municipio == "新潟市西蒲区", municipio
    assert oficial == "http://jonnobi.com/", oficial
    assert extrair_detalhe(ASSOCIACAO)[2] == ""
    assert extrair_detalhe(SOCIAL)[2] == ""
    assert eh_portal("https://www.tsukiokaonsen.gr.jp/hotel/")
    assert eh_portal("https://www.instagram.com/x/")
    assert not eh_portal("https://www.kahou.com/")
    assert validar([CASA], OFICIAL) == []
    portal = {**CASA, "url_oficial": "https://gozu.jp/inn/"}
    assert validar([portal], OFICIAL)
    sem_porta = {**CASA, "fonte_lista": {}}
    assert validar([sem_porta], OFICIAL)
    print("teste_varredura_niigata: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
