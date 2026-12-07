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

No fim do módulo mora a segunda regra de produção, de outra
natureza: a **K1-v3 do programa くるま旅 (JRVA)**, promovida
do piloto de marcadores em 2026-12-07 — ela não lê a página
da estação, casa o nome dela com a LISTA OFICIAL do programa.
Ver a seção própria abaixo.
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


# ----------------------------------------------------------------
# Regra K1-v3 — o programa くるま旅 (JRVA) pela LISTA OFICIAL.
# PROMOVIDA em 2026-12-07 (decisão do Fabricio): é a única
# regra do piloto de marcadores que passou no portão
# (precisão 100% na amostra verificada + cadeia de citação
# completa — leitor/PILOTO-MARCADORES.md). K1 v1/v2, K2 e P
# NÃO foram promovidos e seguem só no instrumento do piloto
# (leitor/marcadores_novos.py).
#
# Não é regra de página: casa o nome da estação com uma
# ENTRADA da lista oficial do programa
# (kurumatabi.com/rvpark/list.html), na forma restrita que a
# verificação manual validou — só a entrada que se nomeia
# '道の駅<nome da estação>' (a convenção do programa pras
# instalações DA estação), com o município confirmando e
# exatamente uma confirmada. As nomeadas pelo LUGAR
# （はしかみ, おだいとう, しもつま, おながわ) eram instalações
# de terceiros na mesma cidade; as de loja de conveniência
# idem — nome+município frouxo NÃO distingue esses casos.
# Ambíguo nunca é aceito.
#
# O fato que ela produz é "membro do programa くるま旅
# (JRVA)" — nunca um PODE seco de pernoite — com a cadeia de
# duas citações: a entrada da lista (o elo do fato) + a
# definição do programa (o elo da regra), com a ressalva de
# 休業 do próprio programa visível.
# ----------------------------------------------------------------

KURUMATABI_LISTA_URL = "https://www.kurumatabi.com/rvpark/list.html"
# A frase-definição do programa, verbatim do site oficial
# (banner de kurumatabi.com, conferida ao vivo em 2026-12-03):
KURUMATABI_DEFINICAO = (
    "くるま旅施設は、車中泊可能な駐車場です。"
    "キャンプ行為はできません。マナーを守ってご利用ください。")
# A ressalva do próprio programa, verbatim:
KURUMATABI_RESSALVA = "休業中のくるま旅施設がございます"

# Tipos de instalação que NÃO são a estação: o コンビニ
# RVパーク é o estacionamento de uma loja de conveniência
# que por acaso fica no mesmo município.
_KURUMATABI_TIPOS_NAO_ESTACAO = ("コンビニ", "ローソン")


def _norm_nome_kurumatabi(nome):
    """Normaliza um nome pra casar ficha x lista: tira os
    prefixos genéricos (道の駅, RVパーク) e espaços."""
    n = (nome or "").replace("　", "").replace(" ", "")
    for prefixo in ("道の駅", "RVパーク", "ＲＶパーク",
                    "rvパーク"):
        if n.startswith(prefixo):
            n = n[len(prefixo):]
    return n.strip("「」『』")


def entradas_lista_kurumatabi(texto_lista):
    """Extrai as entradas da lista oficial: pares
    (linha do nome da instalação, linha do endereço) na
    ordem do texto extraído da página da lista."""
    linhas = [l.strip() for l in (texto_lista or "").splitlines()
              if l.strip()]
    entradas = []
    for i, linha in enumerate(linhas):
        if "パーク" in linha or "くるま旅" in linha:
            endereco = ""
            for j in range(i + 1, min(i + 3, len(linhas))):
                if re.search(r"(都|道|府|県).*(市|町|村|区)", linhas[j]):
                    endereco = linhas[j]
                    break
            entradas.append({"instalacao": linha,
                             "endereco": endereco})
    return entradas


def casar_lista_kurumatabi_v3(nome_estacao, muni, texto_lista):
    """A regra K1-v3 PROMOVIDA (a especificação medida no
    piloto, byte a byte): só casa a entrada que se nomeia
    '道の駅<nome da estação>'; município confirma; mais de
    uma confirmada é ambíguo, nunca aceito. Devolve:
      {"estado": "casa", "entrada": {...}, "homonimas": n}
      {"estado": "ambiguo", "candidatas": [...]}
      {"estado": "fora"}"""
    alvo = _norm_nome_kurumatabi(nome_estacao)
    if not alvo:
        return {"estado": "fora"}
    # as candidatas nascem da FORMA do nome (a entrada se
    # nomeia '道の駅<nome>'), não de casamento frouxo — que
    # perde até nomes curtos embutidos (六合 em
    # '応徳温泉 道の駅六合')
    candidatas = [e for e in entradas_lista_kurumatabi(texto_lista)
                  if ("道の駅" + alvo)
                  in _norm_nome_kurumatabi(e["instalacao"])
                  and not any(t in e["instalacao"]
                              for t in _KURUMATABI_TIPOS_NAO_ESTACAO)]
    if not candidatas:
        return {"estado": "fora"}
    muni_norm = (muni or "").replace(" ", "").replace("　", "")
    confirmadas = [e for e in candidatas
                   if muni_norm and muni_norm in
                   e["endereco"].replace(" ", "")]
    if len(confirmadas) == 1:
        return {"estado": "casa", "entrada": confirmadas[0],
                "homonimas": len(candidatas) - 1}
    if len(confirmadas) > 1:
        return {"estado": "ambiguo", "candidatas": candidatas}
    return {"estado": "ambiguo", "candidatas": candidatas}


def fato_kurumatabi(nome_estacao, muni, texto_lista):
    """O fato que a K1-v3 produz quando casa — e SÓ quando
    casa (fora ou ambíguo devolvem None): "membro do
    programa くるま旅 (JRVA)", com a cadeia de duas citações
    e a ressalva do programa. Quem aplica o fato carimba a
    data da leitura da lista."""
    r = casar_lista_kurumatabi_v3(nome_estacao, muni, texto_lista)
    if r["estado"] != "casa":
        return None
    e = r["entrada"]
    entrada_txt = e["instalacao"]
    if e["endereco"]:
        entrada_txt += " — " + e["endereco"]
    return {
        "fato": "membro do programa くるま旅 (JRVA)",
        "regra": "K1-v3",
        "instalacao": e["instalacao"],
        "endereco": e["endereco"],
        "citacoes": [
            {"elo": "fato (a entrada da lista oficial)",
             "texto": entrada_txt,
             "fonte": KURUMATABI_LISTA_URL},
            {"elo": "regra (a definição do programa)",
             "texto": KURUMATABI_DEFINICAO,
             "fonte": "https://www.kurumatabi.com/"},
        ],
        "ressalva": KURUMATABI_RESSALVA,
    }
