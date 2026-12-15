#!/usr/bin/env python3
"""Testes offline da FÁBRICA DE SONDAS — rede nunca.

Casos: o parser contra os fatos reais dos distritos de
Gyoda; a geração completa (24 candidatas, os cinco moldes
especiais presentes); os portões de premissa (a armadilha
da categoria ausente com os três estados do portão; o
escopo; o fluxo que o fato não declara); o limite do
corretor no caso 2ª-segunda (nota registrada, pergunta
gerada); a divergência Ipponmachi detectada dos fatos
reais; e o modo armado sobre CÓPIAS — grava só assinaturas
novas e é idempotente. A sonda real nunca é tocada aqui.
"""

import copy
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from procedimentos import fabrica_sondas as fab  # noqa: E402

FALHAS = []
AQUI = Path(__file__).resolve().parent


def verifica(nome, cond, extra=""):
    if cond:
        print(f"  ok {nome}")
    else:
        print(f"  FALHA {nome} {extra}")
        FALHAS.append(nome)


def _fatos():
    bruto = json.loads((AQUI / "fatos.json").read_text(
        encoding="utf-8"))
    return bruto["fatos"] if isinstance(bruto, dict) else bruto


def _sonda():
    return json.loads((AQUI / "sonda-gyoda.json").read_text(
        encoding="utf-8"))


def teste_parser():
    print("parser contra o fato real de Ipponmachi")
    fatos = _fatos()
    fato = next(f for f in fatos if f["campo"]
                == "calendario_distrito_ipponmachi")
    d = fab.analisa_distrito(fato)
    verifica("nome e kanji do próprio valor",
             d["nome"] == "Ipponmachi" and d["jp"] == "一本町",
             str((d["nome"], d["jp"])))
    verifica("queimável expande a faixa seg–qua",
             d["queimavel"] == ["segunda", "terça", "quarta",
                                "sexta"], str(d["queimavel"]))
    verifica("não-queimável com dois dias",
             d["nao_queimavel"] == ["segunda", "quinta"],
             str(d["nao_queimavel"]))
    verifica("volumoso 2ª quarta",
             d["volumoso"] == {"dia": "quarta", "ordinais": [2],
                               "genero": "f"}, str(d["volumoso"]))
    verifica("latas 1ª segunda",
             d["latas_vidros"]["dia"] == "segunda"
             and d["latas_vidros"]["ordinais"] == [1])
    verifica("papel 2º sábado (gênero m)",
             d["papel_tecido"] == {"dia": "sábado",
                                   "ordinais": [2],
                                   "genero": "m"},
             str(d["papel_tecido"]))


def teste_geracao_real():
    print("geração sobre os fatos reais (modo seco)")
    candidatas, descartes, notas = fab.gerar(
        _fatos(), _sonda(), texto_fonte="texto sem a categoria")
    assinaturas = {c["_assinatura"] for c in candidatas}
    verifica("24 candidatas (a conta da leva manual)",
             len(candidatas) == 24, str(len(candidatas)))
    verifica("15 diretas, 1 por distrito",
             sum(1 for a in assinaturas if a[0] == "direta")
             == 15)
    verifica("os cinco especiais presentes",
             ("escopo",) in assinaturas
             and ("ausente", "事業ごみ") in assinaturas
             and ("domingo",) in assinaturas
             and ("divergencia", "ipponmachi") in assinaturas
             and any(a[0] == "iguais" for a in assinaturas),
             str(sorted(map(str, assinaturas))))
    verifica("nenhum descarte com os portões abertos",
             descartes == [], str(descartes))
    verifica("toda pergunta no formato da sonda (9 chaves)",
             all(set(c) == {"pergunta", "resposta_referencia",
                            "fonte", "url", "citacao",
                            "data_verificacao", "dificuldade",
                            "categoria", "tipo",
                            "_assinatura"}
                 for c in candidatas))
    verifica("gabarito nunca vaza pra pergunta",
             all(c["resposta_referencia"] not in c["pergunta"]
                 for c in candidatas))


def teste_portoes():
    print("portões de premissa")
    fatos, sonda = _fatos(), _sonda()
    _, descartes, _ = fab.gerar(fatos, sonda, texto_fonte=None)
    verifica("sem texto integral: armadilha (ii) não nasce",
             any(d["molde"].startswith(
                 "armadilha categoria ausente")
                 and "portão fechado" in d["motivo"]
                 for d in descartes), str(descartes))
    candidatas, _, _ = fab.gerar(
        fatos, sonda, texto_fonte="a fonte traz 事業ごみ sim")
    verifica("categoria presente no texto: NÃO DIZ seria "
             "falso, armadilha fora",
             all(c["_assinatura"] != ("ausente", "事業ごみ")
                 for c in candidatas))
    d = {"slug": "x", "queimavel": None, "nao_queimavel": None,
         "volumoso": None, "perigoso": None,
         "latas_vidros": None, "papel_tecido": None}
    gab, motivo, _ = fab.gabarito_e_erradas(d, "volumoso")
    verifica("fluxo não declarado no fato: sem gabarito",
             gab is None and "não declara" in motivo)


def teste_limite_segunda():
    print("limite do corretor: 2ª segunda sem errada de número")
    fato = {
        "campo": "calendario_distrito_teste",
        "valor": "calendário 令和8年度 por distrito: no "
                 "distrito 試 (Teste), queimável seg, qua e "
                 "sex; não-queimável toda seg e qui; volumoso "
                 "na 2ª segunda do mês; perigoso na 1ª sexta; "
                 "recursos — latas/vidros na 1ª segunda; "
                 "recursos — papel/tecido no 2º sábado",
        "citacao": "linha da tabela",
        "data_verificacao": "2026-12-04",
        "fonte": "fonte oficial",
    }
    d = fab.analisa_distrito(fato)
    gab, erradas, nota = fab.gabarito_e_erradas(d, "volumoso")
    verifica("gabarito é a 2ª segunda", gab == "Na 2ª segunda")
    verifica("só a errada de dia trocado é desenhada",
             len(erradas) == 1 and "terça" in erradas[0][1],
             str(erradas))
    verifica("a nota registra o limite do corretor",
             nota is not None and "ordinal 2" in nota,
             str(nota))


def teste_divergencia():
    print("divergência detectada dos fatos reais")
    fatos = _fatos()
    achados = fab._divergencias(fatos,
                                fab.fatos_distritos(fatos))
    verifica("só Ipponmachi diverge",
             [d["slug"] for d, _ in achados] == ["ipponmachi"],
             str([d["slug"] for d, _ in achados]))
    verifica("o lado HTML é 1ª e 3ª segundas",
             achados and achados[0][1] == "1ª e 3ª segundas",
             str(achados))


def teste_armada_idempotente():
    print("modo armado sobre cópias: só novas, idempotente")
    fatos = _fatos()
    sonda = copy.deepcopy(_sonda())
    antes = len(sonda["perguntas"])
    sonda2, leva = fab.armar(fatos, sonda,
                             texto_fonte="texto limpo")
    verifica("gravou só as assinaturas novas (as extras)",
             leva["novas_gravadas"] == 10
             and len(sonda2["perguntas"]) == antes + 10,
             str(leva["novas_gravadas"]))
    verifica("a leva se registra como origem fabrica",
             leva["origem"] == "fabrica")
    sonda3, leva2 = fab.armar(fatos, sonda2,
                              texto_fonte="texto limpo")
    verifica("segunda passada: zero novas (idempotente)",
             leva2["novas_gravadas"] == 0
             and len(sonda3["perguntas"]) == antes + 10)


def main():
    # fatos.json/sonda-gyoda.json moram no cofre desde 14/12
    # (banco bruto fora do repo publico): sem eles, NAO DIZ declarado
    if not (AQUI / "fatos.json").exists() or not (AQUI / "sonda-gyoda.json").exists():
        print("NÃO DIZ: fatos/sonda no cofre, fora do repo público — "
              "suíte roda onde o cofre é baixado")
        return 0
    teste_parser()
    teste_geracao_real()
    teste_portoes()
    teste_limite_segunda()
    teste_divergencia()
    teste_armada_idempotente()
    if FALHAS:
        print(f"\n{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("\nTudo verde.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
