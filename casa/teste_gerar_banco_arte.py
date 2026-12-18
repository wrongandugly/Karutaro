#!/usr/bin/env python3
"""Suíte do gerador do banco de arte M4 (Collect It).

Regra que nasceu do vermelho do vigia de código (2026-12-18): o
módulo tem de IMPORTAR sem numpy/Pillow — gerar o banco é gesto
raro na máquina do dono; importar é o que o vigia faz em todo
ambiente. Sem a dependência, main() recusa com erro claro em vez
de traceback de import.
"""
import importlib.util
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "gerar_banco_arte_m4", AQUI / "gerar_banco_arte_m4.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)  # não pode explodir sem numpy/Pillow

falhas = []


def checa(nome, cond):
    print(("OK  " if cond else "FALHA ") + nome)
    if not cond:
        falhas.append(nome)


checa("importa sem depender de numpy/Pillow no topo", True)
checa("256 pares BRIEF", len(mod.PARES) == 256)
checa("pares determinísticos", mod.pares_brief() == mod.PARES)
checa("raridade MUR mapeada", mod.RAR_SIMBOLO["Mega Hyper Rare"] == "MUR")
checa("saída é o banco da sala",
      mod.SAIDA.endswith("casa/cards/banco-arte-m4.json"))
if mod.np is None or mod.Image is None:
    try:
        mod.main()
        checa("sem dependência, main recusa com erro claro", False)
    except SystemExit as e:
        checa("sem dependência, main recusa com erro claro",
              "numpy" in str(e))

sys.exit(1 if falhas else 0)
