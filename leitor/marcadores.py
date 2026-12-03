#!/usr/bin/env python3
"""MARCADORES — as regras de marcador literal pros critérios
das ondas de estações (Frente 1 da expansão de leitores,
2026-12-03).

O que é: dado o TEXTO de uma página oficial (já extraído pelo
núcleo), procura frases com marcador literal INEQUÍVOCO de um
dos temas — onsen (tem banho?), dog (cachorro pode?), shachuhaku
(pode dormir no carro?) — e devolve o veredito com a frase como
citação. Sem marcador inequívoco, SILÊNCIO (o critério segue pro
olho). Ambiguidade NUNCA vira veredito:

  - marcador dos dois lados (sim e nao) pro mesmo tema na
    página -> conflito -> silêncio nos dois;
  - frase interrogativa (pergunta de FAQ) -> não é afirmação;
  - termo do tema sem marcador de existência/negativa -> é
    menção, não prova (a guarda 'menção != prova' da casa).

Fechamento (closed) fica FORA de propósito: é a regra dos
outros resolvedores determinísticos da frota (parser de ícones
e molde Kanto nunca respondem fechamento) — o olho decide.

Preço também fica fora: o marcador responde PRESENÇA/REGRA;
o preço do banho continua do olho, como no parser de ícones.

A citação devolvida é a frase da página (recortada em volta do
marcador se a frase for longa) — quem consome confere a citação
no texto com o portão do núcleo (citacao_presente) ou com a
coleira do hunter (_quote_ok); marcador cuja citação não
confere NÃO sai daqui (a conferência é refeita no resolver).
"""

import re

from . import nucleo

# ----------------------------------------------------------------
# Regras por tema: (padrões de NÃO, padrões de SIM). A ordem de
# avaliação é: frase interrogativa não conta; frase com marcador
# conta. Marcador = regex sobre a frase normalizada em espaços.
# ----------------------------------------------------------------

_REGRAS = {
    "dog": {
        "termos": ("ペット", "ドッグラン", "犬同伴", "愛犬"),
        "nao": (
            r"ペット同伴\s*[×✕✗]", r"ペット同伴不可", r"ペット不可",
            r"ペット同伴はできません", r"ペットの?入(場|館)はできません",
            r"ペット同伴はご遠慮", r"ペット同伴禁止", r"ペット入(場|館)不可",
            r"犬(の)?同伴不可", r"犬の入場はできません",
            r"ペット同伴はお断り",
        ),
        "sim": (
            r"ペット同伴\s*(可|ＯＫ|OK|可能)", r"ペット同伴できます",
            r"犬(の)?同伴\s*(可|ＯＫ|OK|可能)",
            r"ドッグラン\s*(あり|あります|完備|設置|併設)",
            r"ドッグランを(完備|設置)",
        ),
        # o termo precisa estar na frase do marcador ou ser o
        # próprio marcador (ドッグラン já é o termo)
        "exige_termo": False,
    },
    "shachuhaku": {
        "termos": ("車中泊",),
        "nao": (
            r"車中泊\s*(禁止|不可|はできません|できません)",
            r"車中泊は(禁止|ご遠慮|お断り)", r"車中泊をお断り",
            r"車内(での)?宿泊\s*(禁止|不可|はできません)",
            r"駐車場での宿泊\s*(禁止|不可)",
        ),
        "sim": (
            r"車中泊\s*(可|ＯＫ|OK|可能|できます|歓迎)",
            r"車中泊ができます", r"車中泊もできます",
        ),
        "exige_termo": True,
    },
    "onsen": {
        "termos": ("温泉", "入浴", "風呂", "浴場"),
        "nao": (
            r"(温泉|入浴)施設は(ありません|ございません)",
            r"日帰り(温泉|入浴)は(ありません|できません)",
            r"入浴施設なし",
        ),
        "sim": (
            r"日帰り(温泉|入浴)\s*(施設|あり|あります|可|営業)",
            r"(温泉|入浴)施設\s*(あり|あります|完備|併設)",
            r"(温泉|入浴)施設です",
            r"(入浴|入泉)料\s*[0-9０-９]",
            r"露天風呂\s*(あり|あります|完備)",
            r"足湯\s*(あり|あります|完備|併設)",
        ),
        "exige_termo": True,
    },
}

# frase de pergunta (FAQ) não é afirmação da fonte
_INTERROGATIVA = re.compile(r"[？?]|ですか[。\s]|でしょうか[。\s]")


def _frases(texto):
    return nucleo.frases(texto)


def _recorte(frase, inicio, fim, limite=140):
    """A citação: a frase inteira, ou a janela em volta do
    marcador quando a frase passa do limite."""
    frase = frase.strip()
    if len(frase) <= limite:
        return frase
    meio = (inicio + fim) // 2
    a = max(0, meio - limite // 2)
    b = min(len(frase), a + limite)
    return frase[a:b].strip()


def resolver_tema(texto, tema):
    """Resolve UM tema no texto da página. Devolve:
      {"verdict": "sim"|"nao", "quote": frase,
       "marcador": o padrão que casou}
    ou None (silêncio: sem marcador inequívoco, ou conflito
    sim×nao na página — quem decide é o olho)."""
    regra = _REGRAS.get(tema)
    if regra is None or not texto:
        return None
    achados = []  # (verdict, quote, marcador)
    for frase in _frases(texto):
        if _INTERROGATIVA.search(frase):
            continue
        for verdict, padroes in (("nao", regra["nao"]),
                                 ("sim", regra["sim"])):
            for padrao in padroes:
                m = re.search(padrao, frase)
                if not m:
                    continue
                if regra["exige_termo"] and not any(
                        t in frase for t in regra["termos"]):
                    continue
                achados.append((verdict,
                                _recorte(frase, m.start(), m.end()),
                                padrao))
    if not achados:
        return None
    vereditos = {a[0] for a in achados}
    if len(vereditos) > 1:
        return None  # conflito sim x nao: ambíguo, o olho decide
    return {"verdict": achados[0][0], "quote": achados[0][1],
            "marcador": achados[0][2]}


def resolver(texto):
    """Resolve todos os temas no texto. Devolve a lista de
    {"tema", "verdict", "quote", "marcador"} — um item por tema
    resolvido, silêncio nos demais."""
    out = []
    for tema in _REGRAS:
        r = resolver_tema(texto, tema)
        if r is not None:
            out.append({"tema": tema, **r})
    return out


def ambiguos(texto):
    """Os temas MENCIONADOS sem marcador inequívoco (a página
    fala do tema mas não resolve): é a matéria da métrica de
    dúvidas do piloto — o texto viu o tema e ficou calado, como
    devia."""
    out = []
    for tema, regra in _REGRAS.items():
        if resolver_tema(texto, tema) is not None:
            continue
        if any(t in (texto or "") for t in regra["termos"]):
            out.append(tema)
    return out
