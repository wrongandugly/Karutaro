#!/usr/bin/env python3
"""Dicionário de pictogramas/rótulos das OTAs.

As páginas de propriedade do Jalan e do Rakuten descrevem as
instalações com um conjunto FINITO de rótulos (no Jalan, a grade
de amenidades ○/× é um cadastro-mestre; os rótulos de banho e de
acesso seguem o mesmo princípio). Este módulo é a ÚNICA fonte do
significado de cada rótulo para todos os escritores:

- rótulo conhecido -> fato canônico (determinístico);
- rótulo desconhecido -> devolvemos None e o chamador registra o
  rótulo na lista de desconhecidos (que o índice agrega pro
  Jarbas). NUNCA se chuta um significado.
"""

import json
from pathlib import Path

_DIC = json.loads((Path(__file__).resolve().parent / "dicionario.json")
                  .read_text(encoding="utf-8"))

AMENIDADES = _DIC["jalan_amenidades"]
INSTALACAO = _DIC["rotulos_instalacao"]
NUCLEO_QUARTO = _DIC["nucleo_quarto_hotel"]


def amenidade(rotulo):
    """Verbete de uma amenidade do Jalan, ou None se desconhecida."""
    return AMENIDADES.get((rotulo or "").strip())


def instalacao(rotulo):
    """Verbete de um rótulo de instalação/banho/acesso, ou None."""
    return INSTALACAO.get((rotulo or "").strip())


def classificar_amenidades(brutas):
    """brutas: {rotulo: bool} lido da grade do Jalan.
    Devolve (fatos, desconhecidos):
      fatos = {canonico: {"tem": bool, "rotulo": str, "pt": str}}
      desconhecidos = [rotulo, ...]"""
    fatos, desc = {}, []
    for rotulo, tem in (brutas or {}).items():
        v = amenidade(rotulo)
        if v is None:
            desc.append(rotulo)
            continue
        fatos[v["canonico"]] = {"tem": bool(tem), "rotulo": rotulo, "pt": v["pt"]}
    return fatos, desc
