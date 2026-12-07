#!/usr/bin/env python3
"""Suíte offline da montagem da página pública dos banhos —
zero rede.

Exercita o montador (banhos/montagem.py) com fichas e fila
sintéticas: o contador honesto do .pulse, o veredito de cada
campo (PODE / PODE_COM_CONDICAO / NÃO PODE / NÃO DIZ), preço
com alternativo, fonte+data+citação na evidência, casa da
fila sem veredito, escape de HTML, a pureza da função
(montar duas vezes = a mesma página) e a CAMADA ROTULADA
(rótulo [OFICIAL] × [SEGUNDO A FONTE] por fato, com a fonte
secundária nomeada — nunca disfarçada de oficial).

Rodar: python3 -m banhos.teste_montagem
"""

import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))

from banhos import montagem        # noqa: E402

_FALHAS = []


def _check(nome, cond, detalhe=""):
    if cond:
        print(f"  ok  {nome}")
    else:
        print(f"  FALHOU  {nome} {detalhe}")
        _FALHAS.append(nome)


def _fato(valor, veredito, trecho="trecho oficial"):
    return {"valor": valor, "veredito": veredito,
            "fonte": "site oficial", "url": "https://ex.jp/",
            "trecho": trecho, "casamento": "x",
            "data": "2026-12-07", "fonte_unica": True}


def _nao_diz():
    return {"valor": None, "veredito": "NAO_DIZ", "fonte": None,
            "url": None, "trecho": None, "casamento": None,
            "data": "2026-12-07", "fonte_unica": True}


FICHA = {
    "id": "casa-teste", "nome": "湯の湯 <script>", "prefeitura": "長野県",
    "municipio": "テスト市", "tipo": "higaeri_onsen",
    "gerado_em": "2026-12-07", "modo": "fatia_banhos_v1",
    "fontes": ["https://ex.jp/"], "chamadas": 3,
    "ficha": {
        "day_use": _fato(True, "PODE", "日帰り入浴できます"),
        "horario_day_use": _fato("10:00〜22:00", "PODE", "10時〜22時"),
        "preco_adulto": {**_fato(650, "PODE", "大人650円"),
                         "preco_alternativo": [500]},
        "tatuagem": _fato("adesivo", "PODE_COM_CONDICAO",
                          "タトゥーはカバーシールで"),
        "banho_privativo": _fato("TEM", "PODE", "貸切風呂あり"),
    },
    "duvidas": [],
}

FILA = [
    {"id": "casa-teste", "nome": "湯の湯", "prefeitura": "長野県",
     "municipio": "テスト市", "url_oficial": "https://ex.jp/",
     "fonte_lista": {"nome": "lista", "url": "https://lista.jp/"}},
    {"id": "casa-fila", "nome": "未読の湯", "prefeitura": "新潟県",
     "municipio": "ミライ村", "url_oficial": "https://mirai.jp/",
     "fonte_lista": {"nome": "lista", "url": "https://lista.jp/"}},
]


def teste_pagina():
    pagina = montagem.montar(FILA, {"casa-teste": FICHA})
    _check("pulse: contador honesto (1 lida de 2 na fila)",
           "1 ficha(s) lida(s)" in pagina and "de 2 casas na fila" in pagina)
    _check("day-use PODE renderiza", "Recebe visita sem pernoite" in pagina
           and "<b>PODE</b>" in pagina)
    _check("horário renderiza o valor", "10:00〜22:00" in pagina)
    _check("preço renderiza formatado", "¥650" in pagina)
    _check("preço alternativo renderiza", "¥500" in pagina)
    _check("tatuagem condicional renderiza a condição",
           "PODE, COM CONDIÇÃO" in pagina and "adesivo" in pagina)
    _check("privativo TEM renderiza", "<b>TEM</b>" in pagina)
    _check("evidência traz fonte, data e citação",
           "site oficial" in pagina and "07/12/2026" in pagina
           and "日帰り入浴できます" in pagina)
    _check("caixa do Karutaro presente", "KARUTARO," in pagina
           and "O CAÇADOR" in pagina)
    _check("selo final presente e honesto (sem registro único)",
           "NÃO existe registro oficial único" in pagina)
    _check("nome com HTML é escapado", "<script>" not in pagina
           and "&lt;script&gt;" in pagina)
    linha_fila = next((l for l in pagina.splitlines()
                       if "未読の湯" in l), "")
    _check("casa não lida aparece na fila, sem veredito",
           "Na fila de leitura" in pagina and linha_fila != ""
           and "PODE" not in linha_fila and "NÃO DIZ" not in linha_fila)
    _check("montar é puro (duas vezes, mesma página)",
           montagem.montar(FILA, {"casa-teste": FICHA}) == pagina)


def teste_nao_diz():
    ficha = dict(FICHA)
    ficha["ficha"] = {c: _nao_diz() for c in montagem.CAMPOS}
    pagina = montagem.montar(FILA[:1], {"casa-teste": ficha})
    _check("campo sem evidência vira NÃO DIZ na página",
           pagina.count("NÃO DIZ") >= 5)
    _check("NÃO DIZ não ganha linha de evidência",
           "Trecho:" not in pagina)


def _fato_sec(valor, veredito, trecho="trecho da fonte pública"):
    return {"valor": valor, "veredito": veredito,
            "fonte": "Lista Pública de Teste",
            "url": "https://lista.jp/casa", "trecho": trecho,
            "casamento": "x", "data": "2026-12-07",
            "fonte_unica": True, "camada": "SEGUNDO_A_FONTE"}


def teste_camada_rotulada():
    ficha = dict(FICHA)
    ficha["ficha"] = dict(FICHA["ficha"])
    ficha["ficha"]["tatuagem"] = _fato_sec(
        "adesivo", "PODE_COM_CONDICAO",
        "タトゥーはカバーシールで隠せば入浴できます")
    ficha["fontes_secundarias"] = [
        {"nome": "Lista Pública de Teste",
         "url": "https://lista.jp/casa"}]
    pagina = montagem.montar(FILA[:1], {"casa-teste": ficha})
    _check("fato secundário carrega o rótulo [SEGUNDO A FONTE]",
           "[SEGUNDO A FONTE]" in pagina)
    _check("fato oficial carrega o rótulo [OFICIAL]",
           "[OFICIAL]" in pagina)
    _check("evidência secundária nomeia a fonte e linka como "
           "'página da fonte'",
           "Lista Pública de Teste" in pagina
           and "página da fonte" in pagina)
    _check("resposta da tatuagem nomeia a fonte pública",
           "segundo a fonte pública Lista Pública de Teste"
           in pagina)
    _check("caixa do Karutaro explica a camada rotulada",
           "Camada rotulada" in pagina
           and "a página oficial da casa não os declara" in pagina)
    ficha2 = dict(FICHA)
    ficha2["ficha"] = {c: _nao_diz() for c in montagem.CAMPOS}
    ficha2["fontes_secundarias"] = [
        {"nome": "Lista Pública de Teste",
         "url": "https://lista.jp/casa"}]
    pagina2 = montagem.montar(FILA[:1], {"casa-teste": ficha2})
    _check("NÃO DIZ com secundária consultada diz que nenhuma "
           "camada resolve",
           "nem a página oficial nem a fonte pública nomeada"
           in pagina2)
    _check("NÃO DIZ continua sem evidência nem com camada",
           "Trecho:" not in pagina2)


def main():
    teste_pagina()
    teste_nao_diz()
    teste_camada_rotulada()
    if _FALHAS:
        print(f"\n{len(_FALHAS)} FALHA(S): {_FALHAS}")
        return 1
    print("\nTODOS OS TESTES DA MONTAGEM DOS BANHOS PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
