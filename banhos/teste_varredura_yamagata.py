#!/usr/bin/env python3
"""Suíte offline da varredura de Yamagata (extração pura)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from banhos.varredura_yamagata import extrair

PAGINA = """<html><head><title>べに花温泉ひなの湯｜観光スポット
（河北町・村山地方）｜やまがたへの旅</title></head><body>
<a href="https://www.hinanoyu.com/">公式サイト</a>
<a href="https://www.instagram.com/x/">公式インスタグラム</a>
<a href="https://yamagatakanko.com/">トップ</a></body></html>"""


def main():
    nome, municipio, oficiais = extrair("2858", PAGINA)
    assert nome == "べに花温泉ひなの湯", nome
    assert municipio == "河北町", municipio
    assert oficiais == ["https://www.hinanoyu.com/"], oficiais
    print("teste_varredura_yamagata: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
