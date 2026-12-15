#!/usr/bin/env python3
"""Suite da faxina de issues: só título exato fecha, mais nova
fica, alerta real nunca é tocado. Sem rede."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from faxina.issues_caca import TITULO, escolher_para_fechar


def main():
    issues = [
        {"number": 10, "title": TITULO, "state": "open"},
        {"number": 236, "title": TITULO, "state": "open"},
        {"number": 100, "title": TITULO, "state": "open"},
        {"number": 234, "title": "[guardiao] expiração", "state": "open"},
        {"number": 192, "title": "[cacador] links", "state": "open"},
        {"number": 5, "title": TITULO, "state": "closed"},
        {"number": 300, "title": TITULO, "state": "open",
         "pull_request": {}},
    ]
    fechar, mantida = escolher_para_fechar(issues)
    assert [i["number"] for i in fechar] == [10, 100], fechar
    assert mantida["number"] == 236
    fechar, mantida = escolher_para_fechar(
        [{"number": 1, "title": TITULO, "state": "open"}])
    assert fechar == [] and mantida["number"] == 1
    fechar, mantida = escolher_para_fechar([])
    assert fechar == [] and mantida is None
    print("teste_issues_caca: OK")


if __name__ == "__main__":
    main()
