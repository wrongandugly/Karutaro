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

confere("id com travessia recusado",
        carteiro._id_seguro("../jvgt-provas/x"), False)
confere("id normal aceito", carteiro._id_seguro("abc-123"), True)
confere("foto_path com .. recusado",
        carteiro._caminho_seguro("../jvgt-provas/prova.json"), None)
confere("foto_path normal quoted",
        carteiro._caminho_seguro("a b.jpg"), "a%20b.jpg")
_dup = [{"envio_id": "d", "tipo": "foto", "foto_path": "1.jpg"},
        {"envio_id": "d", "tipo": "foto", "foto_path": "2.jpg"},
        {"envio_id": "d", "tipo": "gabarito"}]
confere("duplicado nao completa", carteiro.parear(_dup)[0], [])

_ap = [{"envio_id": "e", "tipo": "foto", "foto_path": "e.jpg"},
       {"envio_id": "e", "tipo": "apagar"},
       {"envio_id": "f", "tipo": "foto", "foto_path": "f.jpg"}]
confere("pedidos apagar", carteiro.pedidos_apagar(_ap), ["e"])
confere("apagar fora do pareamento",
        [c[0] for c in carteiro.parear(_ap)[0]], [])
confere("apagar nao vira pendente duplicado",
        sorted(p[0] for p in carteiro.parear(_ap)[1]), ["e", "f"])

if falhas:
    print("FALHAS:"); [print(" -", f) for f in falhas]; sys.exit(1)
print("TODOS OS TESTES DO CARTEIRO PASSARAM")
