#!/usr/bin/env python3
"""Suíte offline da varredura de Ibaraki (extração pura)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from banhos.varredura_ibaraki import extrair

PAGINA = """
<p><span><strong>常総ONSEN&amp;SAUNA お湯むすび</strong></span><br>
(常総市)</p><p>texto</p>
<p><a href="https://www.oyumusubi.com/">公式サイト</a></p>
<p><span><strong>山の湯</strong></span><br>(大子町)</p>
<p>sem link oficial</p>
<p><span><strong>湯の宿</strong></span><br>(水戸市)</p>
<p><a href="https://www.instagram.com/x/">公式サイト</a></p>
"""


def main():
    a = extrair(PAGINA)
    assert a[0] == ("常総ONSEN&SAUNA お湯むすび", "常総市",
                    "https://www.oyumusubi.com/"), a
    assert a[1][2] == "", a
    assert a[2][2] == "", a
    print("teste_varredura_ibaraki: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
