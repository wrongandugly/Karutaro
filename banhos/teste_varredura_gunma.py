#!/usr/bin/env python3
"""Suíte offline da varredura de Gunma (extração pura)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from banhos.varredura_gunma import extrair_detalhe, extrair_ids

LISTA = """
<a href="/spots/875?q%5Bcategories_id_in%5D%5B%5D=24">x</a>
<a href="/spots/17?q%5Bcategories_id_in%5D%5B%5D=24">y</a>
<a href="/spots/875?q%5Bcategories_id_in%5D%5B%5D=24">dup</a>
"""

DETALHE = """
<title>四万温泉　豊島屋 | スポット一覧 | 心にググっと観光ぐんま</title>
<table><tr><th class="table-cmn__th">住所</th>
<td class="table-cmn__td">吾妻郡中之条町四万3887</td></tr>
<tr><th class="table-cmn__th">公式URL</th>
<td class="table-cmn__td"><a target="_blank"
href="https://tosimaya.co.jp/">https://tosimaya.co.jp/</a></td></tr>
</table>
"""

ASSOCIACAO = DETALHE.replace("https://tosimaya.co.jp/",
                             "https://nakanojo-kanko.jp/shima/")
SOCIAL = DETALHE.replace("https://tosimaya.co.jp/",
                         "https://www.instagram.com/x/")


def main():
    assert extrair_ids(LISTA) == ["875", "17"]
    assert extrair_detalhe(DETALHE) == (
        "四万温泉　豊島屋", "中之条町", "https://tosimaya.co.jp/")
    assert extrair_detalhe(ASSOCIACAO)[2] == ""
    assert extrair_detalhe(SOCIAL)[2] == ""
    print("teste_varredura_gunma: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
