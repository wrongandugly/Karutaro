#!/usr/bin/env python3
"""Suíte offline da varredura de Fukushima (extração pura)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from banhos.varredura_fukushima import extrair, municipio

PAGINA = """<table>
<tr><th>温泉地名</th><th>温泉施設名</th><th>所在地</th>
<th>電話番号</th><th>マップ掲載番号</th></tr>
<tr><td>赤湯温泉</td>
<td><a href="https://www.akayu-kouzanso.com/">赤湯好山荘</a></td>
<td>福島市土湯温泉町鷲倉山1-6</td><td>0242-64-3217</td>
<td>O-4</td></tr>
<tr><td>裏磐梯温泉</td><td>山の湯</td>
<td>耶麻郡北塩原村檜原1</td><td>0241-00-0000</td><td>K-1</td></tr>
<tr><td>飯坂温泉</td>
<td><a href="https://www.instagram.com/x/">湯の宿</a></td>
<td>福島市飯坂町1</td><td>024-000-0000</td><td>O-1</td></tr>
</table>"""


def main():
    achados = extrair(PAGINA)
    assert achados[0] == ("赤湯温泉", "赤湯好山荘",
                          "福島市土湯温泉町鷲倉山1-6",
                          "https://www.akayu-kouzanso.com/"), achados
    assert achados[1][3] == "", achados  # sem site oficial
    assert achados[2][3] == "", achados  # rede social não é oficial
    assert municipio("福島市土湯温泉町鷲倉山1-6") == "福島市"
    assert municipio("耶麻郡北塩原村檜原1") == "耶麻郡北塩原村"
    assert municipio("南会津郡南会津町田島1") == "南会津郡南会津町"
    print("teste_varredura_fukushima: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
