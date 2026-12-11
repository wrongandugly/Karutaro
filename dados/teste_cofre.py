#!/usr/bin/env python3
"""Suíte offline do cofre: lista de sensíveis × .gitignore × workflow.

Sem rede: garante que todo arquivo sensível está ignorado pelo git
e que nenhum deles entra na lista de commit do dados.yml.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dados.cofre import SENSIVEIS, arquivos_sensiveis, baixar

RAIZ = Path(__file__).resolve().parent.parent


def main():
    gitignore = (RAIZ / ".gitignore").read_text(encoding="utf-8")
    for padrao in SENSIVEIS:
        assert padrao in gitignore, f"{padrao} fora do .gitignore"

    workflow = (RAIZ / ".github/workflows/dados.yml").read_text(
        encoding="utf-8")
    linha_salva = [l for l in workflow.splitlines() if "salva.py" in l]
    assert linha_salva, "dados.yml sem passo salva.py"
    for padrao in SENSIVEIS:
        assert padrao not in linha_salva[0], \
            f"{padrao} ainda na lista de commit do dados.yml"
    assert "dados.cofre --subir" in workflow, \
        "dados.yml não sobe os sensíveis pro cofre"

    # amostra pública NÃO é sensível (é a vitrine queimada declarada)
    assert "dados/amostra-50.jsonl" not in SENSIVEIS
    assert all("amostra-50" not in a for a in arquivos_sensiveis(RAIZ))

    # baixar: travessia / fora da lista recusado sem rede
    assert baixar("../fora.json") == 1
    assert baixar("/etc/passwd") == 1
    assert baixar("dados/amostra-50.jsonl") == 1

    print("TODOS OS TESTES DO COFRE PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
