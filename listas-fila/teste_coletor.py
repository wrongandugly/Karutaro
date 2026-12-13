#!/usr/bin/env python3
"""Testes do coletor da fila (sem rede: portão e rotação)."""
import datetime
import coletor


def test_rotacao_sem_a():
    itens = {coletor.item_da_semana(datetime.date(2026, 12, 14) + datetime.timedelta(weeks=i))
             for i in range(8)}
    assert itens == {"B", "C", "D", "E"}, itens


def test_a_bloqueado_com_gesto():
    r = coletor.coletar("A")
    assert r["estado"] == "gesto_pendente" and "cadastro" in r["gesto"]


def test_portao():
    assert coletor.portao("A", "商用で利用してよろしいですか")
    assert not coletor.portao("A", "sem licenca aqui")
    assert not coletor.portao("D", "<html>oi</html>")
    assert coletor.portao("D", "CC BY 4.0")


if __name__ == "__main__":
    test_rotacao_sem_a()
    test_a_bloqueado_com_gesto()
    test_portao()
    print("teste_coletor: 3/3 verde")
