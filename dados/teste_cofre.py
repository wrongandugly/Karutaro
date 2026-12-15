#!/usr/bin/env python3
"""Suíte offline do cofre: lista de sensíveis × .gitignore × workflow.

Sem rede: garante que todo arquivo sensível está ignorado pelo git
e que nenhum deles entra na lista de commit do dados.yml.
"""
import pathlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dados.cofre import (MAPA_COFRE, SENSIVEIS,
                         arquivos_sensiveis, baixar,
                         caminho_cofre)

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

    # organização do cofre (2026-12-11): todo sensível tem destino
    # por categoria, nada mora solto na raiz do bucket
    for padrao in SENSIVEIS:
        if "*" in padrao:
            exemplo = padrao.replace("*", "exemplo")
            destino = caminho_cofre(exemplo)
            assert "/" in destino, f"{destino} solto na raiz do cofre"
            assert not destino.startswith("biblioteca/"), destino
        else:
            assert padrao in MAPA_COFRE, f"{padrao} sem destino no cofre"
            destino = caminho_cofre(padrao)
            assert "/" in destino, f"{destino} solto na raiz do cofre"
    assert caminho_cofre("dados/benchmark-v2.jsonl") == \
        "provas-texto/benchmark-v2.jsonl"
    assert caminho_cofre("gabarito.json") == \
        "gabaritos/gabarito-estacoes-selftest.json"
    assert caminho_cofre(
        "biblioteca/pesquisas/2026-12-02-scale-ai.md") == \
        "interno/pesquisas/2026-12-02-scale-ai.md"
    assert caminho_cofre("MANUAL.md") == "interno/MANUAL.md"

    # idempotente (2026-12-16): nada a subir = verde, nao vermelho
    import tempfile
    from dados.cofre import subir
    with tempfile.TemporaryDirectory() as td:
        assert subir(raiz=pathlib.Path(td)) == 0

    print("TODOS OS TESTES DO COFRE PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
