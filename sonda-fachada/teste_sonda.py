#!/usr/bin/env python3
"""Suíte offline da sonda (rede mockada, sem tocar a fachada)."""
import importlib.util
import json
import sys
import tempfile
from datetime import date
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sonda", Path(__file__).resolve().parent / "sonda.py")
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)

CASA = ("AGAINDEX <b>772</b> de 1.234 estações de estrada lidas · "
        "<b>118</b> banhos lidos · <b>6.797</b> fatos verificados "
        "com fonte e data · números conferidos em 11/12/2026")
EST = "<b>1.234 fichas</b> · <b>771 lidas a fundo pelo Karutaro</b>"
BAN = "<b>118 ficha(s) lida(s)</b> · <b>de 125 casas na fila</b>"


def paginas(casa=CASA, est=EST, ban=BAN, status=200):
    mapa = {"/casa/": casa, "/empresa/": "Againdex",
            "/jvgt/placar.html": "placar",
            "/diretorio/michi-no-eki.html": est,
            "/diretorio/banhos.html": ban,
            "/bem-vindo/": "AGAINDEX", "/": "Karutaro"}
    def busca(url):
        for sufixo, corpo in mapa.items():
            if url.endswith(sufixo):
                return status, corpo
        raise OSError("url inesperada " + url)
    return busca


def raiz_fake(total_fatos):
    tmp = Path(tempfile.mkdtemp())
    (tmp / "dados").mkdir()
    (tmp / "dados" / "metricas.json").write_text(
        json.dumps({"total_fatos": total_fatos}), encoding="utf-8")
    return tmp


def main():
    # parsers leem os números reais do formato atual
    let = s.ler_letreiro(CASA)
    assert let == {"estacoes_lidas": 772, "estacoes_total": 1234,
                   "banhos_lidos": 118, "fatos": 6797,
                   "conferido_em": "2026-12-11"}, let
    assert s.ler_pulso_estacoes(EST) == {"total": 1234, "lidas": 771}
    assert s.ler_pulso_banhos(BAN) == {"lidas": 118}
    assert s.ler_letreiro("nada")["fatos"] is None  # não li != zero

    # formato do redesign 2026-12-11 (<i> dentro do <b>, <small> depois,
    # "Números" com maiúscula) lê igual — foi o que quebrou a sonda
    casa_nova = ("AGAINDEX <b><i>771</i> de 1.234</b>"
                 "<small>estações de estrada lidas a fundo</small> "
                 "<b><i>118</i></b><small>banhos lidos, casa a casa</small> "
                 "<b><i>6.250</i></b><small>fatos verificados</small> "
                 "Números conferidos em 11/12/2026")
    assert s.ler_letreiro(casa_nova) == {
        "estacoes_lidas": 771, "estacoes_total": 1234,
        "banhos_lidos": 118, "fatos": 6250,
        "conferido_em": "2026-12-11"}, s.ler_letreiro(casa_nova)

    # divergência real de hoje: 772x771 e 6797x6798 viram problema
    p, _, _, _ = s.sondar(paginas(), raiz_fake(6798), date(2026, 12, 11))
    assert any("772 × 771" in x for x in p), p
    assert any("6797 × 6798" in x for x in p), p
    assert len(p) == 2, p

    # tudo batendo = verde
    casa_ok = CASA.replace("772", "771").replace("6.797", "6.798")
    p, _, _, _ = s.sondar(paginas(casa_ok), raiz_fake(6798),
                          date(2026, 12, 11))
    assert p == [], p

    # página fora do ar / marcador ausente = problema por página
    p, _, _, _ = s.sondar(paginas(status=404), raiz_fake(6798),
                          date(2026, 12, 11))
    assert sum("HTTP 404" in x for x in p) == len(s.PAGINAS), p
    def quebra(url):
        raise OSError("sem rede")
    p, _, _, _ = s.sondar(quebra, raiz_fake(6798), date(2026, 12, 11))
    assert sum("não respondeu" in x for x in p) == len(s.PAGINAS), p

    # formato mudou (número some) = "não li", nunca verde silencioso
    p, _, _, _ = s.sondar(paginas(casa="AGAINDEX sem numeros"),
                          raiz_fake(6798), date(2026, 12, 11))
    assert any("não li" in x for x in p), p

    # letreiro velho alerta
    p, _ = s.cruzar(let, {"lidas": 772, "total": 1234},
                    {"lidas": 118}, 6797, date(2027, 1, 20))
    assert any("dias atrás" in x for x in p), p

    print("TODOS OS TESTES DA SONDA PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
