#!/usr/bin/env python3
"""Suíte offline da repescagem de banhos
(banhos/repescagem.py) — zero rede: a leitura é injetada.

Cobre o ciclo da casa estacionada: resgate com orçamento
maior (a casa que estourava com 12 passa com 24), falha que
atualiza motivo e soma tentativa preservando o motivo
original, o teto de tentativas (esgotou = não tenta), a casa
estacionada fora da fila (ignorada sem crash), a válvula
manual (--id ignora o teto) e a garantia central: casa que
NÃO está estacionada nunca é tocada.

Rodar: python3 -m banhos.teste_repescagem
"""

import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))

from banhos import repescagem                   # noqa: E402
from banhos.leitor import Orcamento, OrcamentoEstourado  # noqa: E402

_FALHAS = []


def _check(nome, cond, detalhe=""):
    if cond:
        print(f"  ok  {nome}")
    else:
        print(f"  FALHOU  {nome} {detalhe}")
        _FALHAS.append(nome)


def _casa(cid):
    return {"id": cid, "nome": f"Casa {cid}",
            "url_oficial": f"https://{cid}.ex.jp/"}


def _ficha(cid, chamadas=24):
    return {"id": cid, "chamadas": chamadas,
            "ficha": {"preco_adulto": {"veredito": "PODE"}},
            "duvidas": []}


def _estado(estacionados):
    return {"feitos": {}, "estacionados": estacionados}


def teste_resgate_com_orcamento_maior():
    """A casa estacionada por orçamento: com teto 12 estoura,
    com 24 (o da repescagem) lê — e sai de estacionados."""
    tetos = []

    def ler(casa, orc=None):
        tetos.append(orc.teto)
        if orc.teto <= 12:
            raise OrcamentoEstourado("teto de 12 chamadas atingido")
        return _ficha(casa["id"], chamadas=orc.teto)

    estado = _estado({"casa-a": {"motivo": "OrcamentoEstourado: "
                                          "teto de 12 chamadas",
                                  "em": "2026-12-08"}})
    gravadas = []
    n = repescagem.repescagem_categoria(
        [_casa("casa-a")], estado, [], ler, gravadas.append)
    _check("resgate: orçamento da repescagem é 24",
           tetos == [repescagem.ORCAMENTO_REPESCAGEM], str(tetos))
    _check("resgate: 1 resgatada, ficha gravada, fora de "
           "estacionados e dentro de feitos",
           n == 1 and len(gravadas) == 1
           and "casa-a" not in estado["estacionados"]
           and estado["feitos"]["casa-a"]["repescagem"] is True
           and estado["feitos"]["casa-a"]["chamadas"] == 24)


def teste_falha_atualiza_e_conta():
    def ler(casa, orc=None):
        raise RuntimeError("site fora do ar")

    estado = _estado({"casa-b": {"motivo": "BuscaFalhou: bloqueio_403",
                                  "em": "2026-12-07"}})
    n = repescagem.repescagem_categoria(
        [_casa("casa-b")], estado, [], ler, lambda f: None)
    ent = estado["estacionados"]["casa-b"]
    _check("falha: segue estacionada, 0 resgatadas",
           n == 0 and "casa-b" in estado["estacionados"])
    _check("falha: tentativa somada, motivo novo, original "
           "preservado",
           ent["tentativas"] == 1
           and "site fora do ar" in ent["motivo"]
           and ent["motivo_original"] == "BuscaFalhou: bloqueio_403",
           str(ent))


def teste_teto_de_tentativas():
    chamadas = []

    def ler(casa, orc=None):
        chamadas.append(casa["id"])
        return _ficha(casa["id"])

    estado = _estado({
        "casa-c": {"motivo": "x", "em": "2026-12-01",
                   "tentativas": repescagem.MAX_TENTATIVAS},
        "casa-d": {"motivo": "y", "em": "2026-12-01",
                   "tentativas": repescagem.MAX_TENTATIVAS - 1}})
    n = repescagem.repescagem_categoria(
        [_casa("casa-c"), _casa("casa-d")], estado, [], ler,
        lambda f: None)
    _check("teto: quem esgotou as tentativas NÃO é tentado; "
           "quem tem uma é",
           chamadas == ["casa-d"] and n == 1
           and "casa-c" in estado["estacionados"], str(chamadas))
    # A válvula manual (--id) ignora o teto:
    n = repescagem.repescagem_categoria(
        [_casa("casa-c")], estado, [], ler, lambda f: None,
        forcar_id="casa-c")
    _check("teto: --id força a casa esgotada (válvula manual)",
           n == 1 and "casa-c" not in estado["estacionados"])


def teste_nao_toca_nas_outras():
    def ler(casa, orc=None):
        raise AssertionError("não devia ler ninguém")

    estado = {"feitos": {"casa-f": {"em": "2026-12-01",
                                    "campos": {}, "chamadas": 3}},
              "estacionados": {"fantasma": {"motivo": "sumiu da "
                                                    "fila",
                                            "em": "2026-12-01"}}}
    n = repescagem.repescagem_categoria(
        [_casa("casa-f"), _casa("casa-g")], estado, [], ler,
        lambda f: None)
    _check("escopo: pendente comum e feito ficam intocados; "
           "estacionada fora da fila é ignorada sem crash",
           n == 0 and "casa-f" in estado["feitos"]
           and "fantasma" in estado["estacionados"])


def teste_lote():
    def ler(casa, orc=None):
        return _ficha(casa["id"])

    est = {f"casa-{i}": {"motivo": "x", "em": "2026-12-01"}
           for i in range(6)}
    estado = _estado(est)
    n = repescagem.repescagem_categoria(
        [_casa(f"casa-{i}") for i in range(6)], estado, [], ler,
        lambda f: None)
    _check("lote: no máximo LOTE_REPESCAGEM por corrida",
           n == repescagem.LOTE_REPESCAGEM
           and len(estado["estacionados"]) == 2, str(n))


def main():
    teste_resgate_com_orcamento_maior()
    teste_falha_atualiza_e_conta()
    teste_teto_de_tentativas()
    teste_nao_toca_nas_outras()
    teste_lote()
    if _FALHAS:
        print(f"\n{len(_FALHAS)} FALHA(S): {_FALHAS}")
        return 1
    print("\nTODOS OS TESTES DA REPESCAGEM PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
