#!/usr/bin/env python3
"""Suíte offline do sentinela (sem rede, sem git de verdade)."""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sentinela import sentinela as s


def main():
    # validades: longe = verde, perto = problema, vencido = problema
    p, _ = s.checar_validades(date(2026, 12, 11))
    assert p == [], p
    p, _ = s.checar_validades(date(2027, 2, 1))
    assert len(p) == 2, p
    p, _ = s.checar_validades(date(2027, 3, 5))
    assert len(p) == 2 and "VENCEU" in p[0], p

    # páginas: 200+marcador verde; 404 e marcador ausente = problema
    ok = lambda url: (200, "AGAINDEX Michi-no-eki ficha Againdex Karutaro")
    p, _ = s.checar_paginas(ok)
    assert p == [], p
    p, _ = s.checar_paginas(lambda url: (404, "nada"))
    assert len(p) == len(s.PAGINAS), p
    def quebra(url):
        raise OSError("sem rede")
    p, _ = s.checar_paginas(quebra)
    assert len(p) == len(s.PAGINAS), p

    # famílias têm cadência positiva e caminhos
    for familia, (caminhos, limite) in s.FAMILIAS.items():
        assert caminhos and limite > 0, familia

    print("TODOS OS TESTES DO SENTINELA PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
