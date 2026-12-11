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

# --- ficha de identidade ---
import ficha as ficha_mod, hashlib
f1 = ficha_mod.criar_ficha(b"foto-bytes", arquivo="a.jpg",
                           categoria="Prateleira",
                           perguntas=[{"id": "q1", "tipo": "armadilha",
                                       "dimensao": "confiabilidade"}])
confere("hash confere", f1["hash_sha256"],
        hashlib.sha256(b"foto-bytes").hexdigest())
confere("foto_id estavel", f1["foto_id"], "a")
confere("gabarito pendente", f1["gabarito_aprovado_em"], None)
confere("armadilha marcada", f1["armadilha"]["tem"], True)
f2 = ficha_mod.criar_ficha(b"foto-bytes", arquivo="b.jpg")
confere("duplicada pelo hash", ficha_mod.duplicada(f2, [f1]), True)
confere("nao duplicada", ficha_mod.duplicada(
    ficha_mod.criar_ficha(b"outra", arquivo="c.jpg"), [f1]), False)
resumo = ficha_mod.resumo_publico([f1], leva_atual="leva-x")
confere("resumo sem sensivel",
        ficha_mod.SENSIVEIS & set(resumo), set())
confere("resumo contagens", (resumo["fotos"], resumo["perguntas"]), (1, 1))

if falhas:
    print("FALHAS:"); [print(" -", f) for f in falhas]; sys.exit(1)
print("TODOS OS TESTES DO CARTEIRO PASSARAM")
