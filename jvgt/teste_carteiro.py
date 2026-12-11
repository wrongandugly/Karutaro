#!/usr/bin/env python3
"""Suíte do carteiro: pareamento e regras de drenagem (sem rede)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import carteiro

falhas = []
def confere(nome, obtido, esperado):
    if obtido != esperado:
        falhas.append(f"{nome}: obtido {obtido!r}, esperado {esperado!r}")

linhas = [
    {"envio_id": "a", "tipo": "foto", "foto_path": "a.jpg"},
    {"envio_id": "a", "tipo": "gabarito", "categoria": "Prateleira"},
    {"envio_id": "b", "tipo": "foto", "foto_path": "b.jpg"},
    {"envio_id": "c", "tipo": "gabarito", "categoria": "Aviso"},
]
completos, pendentes = carteiro.parear(linhas)
confere("completos", [c[0] for c in completos], ["a"])
confere("pendentes", sorted(p[0] for p in pendentes), ["b", "c"])
confere("parear vazio", carteiro.parear([]), ([], []))

# arquivar sem foto_path não apaga nada
confere("sem foto_path", carteiro.arquivar("x", {}, {}), False)

if falhas:
    print("FALHAS:"); [print(" -", f) for f in falhas]; sys.exit(1)
print("TODOS OS TESTES DO CARTEIRO PASSARAM")
