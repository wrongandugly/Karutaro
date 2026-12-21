#!/usr/bin/env python3
"""Suíte offline das áreas de Gunma (validação pura)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from banhos.varredura_gunma_areas import eh_portal, validar

CASA = {"id": "gunma-abc", "nome": "湯宿 いわふじ",
        "url_oficial": "https://www.kusatsu-rotenburo.jp/",
        "fonte_lista": {"nome": "草津温泉観光協会",
                        "url": "https://www.kusatsu-onsen.ne.jp/"}}
OFICIAL = [{"nome": "福一", "url_oficial": "https://www.fukuichi.jp/"}]


def main():
    assert eh_portal("https://www.kusatsu-onsen.ne.jp/top.php")
    assert eh_portal("https://www.instagram.com/x/")
    # Domínio da casa que só contém nome de portal não é portal.
    assert not eh_portal("https://kanouya-shimaonsen.com/")
    assert validar([CASA], OFICIAL) == []
    portal = {**CASA, "url_oficial": "https://ikaho-kankou.com/"}
    assert validar([portal], OFICIAL)
    dup = {**CASA, "nome": "福一"}
    assert validar([dup], OFICIAL)
    sem_porta = {**CASA, "fonte_lista": {}}
    assert validar([sem_porta], OFICIAL)
    print("teste_varredura_gunma_areas: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
