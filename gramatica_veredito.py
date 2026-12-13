#!/usr/bin/env python3
"""Gramática japonesa de VEREDITO (Karutaro, fase 3 dos algoritmos
que substituem olhos, 2026-12-13).

Temas sensíveis: tatuagem, pernoite no carro, pet e day-use.
Meta declarada: ZERO falso PODE em tema sensível — dizer PODE
quando a frase julgada diz NÃO (ou não diz) é o erro que machuca
quem viaja; calar (NÃO DIZ) é o erro barato.

SUDACHI: avaliado e NÃO adotado nesta fase. A licença é limpa
(SudachiPy + SudachiDict, Apache-2.0), mas ele não está instalado
na frota e o dicionário core é uma dependência pesada (~70 MB de
download por corrida). A gramática aqui é regra própria, zero
dependência, determinística — âncora do tema + polaridade
(negação/condição/permissão) NA MESMA FRASE. Se um dia a
cobertura da regra própria travar, Sudachi entra como peça
Apache-2.0 registrada em PECAS-E-LICENCAS.md, não antes.

Defesas (todas obrigatórias):
1. ÂNCORA NA MESMA FRASE: polaridade sem âncora do tema na frase
   não julga nada (o 可 de 介助犬等は可 não libera o pet; o
   お断り do 水着 não fecha o day-use).
2. NEGAÇÃO ANTES DE PERMISSÃO: 不可 contém 可 — proibição
   ancorada é lida primeiro; permissão nunca nasce de negação.
3. CONDIÇÃO É CLASSE PRÓPRIA: シールで隠せば可 não é PODE livre,
   é PODE_COM_CONDICAO (adesivo/privativo/tamanho/trela/terraço).
   Cochilo （仮眠・休憩） também é classe própria
   (PODE_SO_COCHILO): não é pernoite.
4. CONFLITO CALA: frases do mesmo texto julgando oposto sem
   escopo que resolva (terraço × interior, privativo × grande)
   viram NÃO DIZ + divergência registrada — nunca PODE.
5. ESCOPO GENÉRICO CALA: frase sobre o mundo （各道の駅によっては
   車中泊を禁止している場合…) não julga ESTE lugar.
6. PROMOÇÃO POR TEMA, nunca da gramática inteira: cada tema tem
   enabled próprio em gramatica_veredito_estado.json, nascendo
   desligado. Só liga quem passar no portão
   (teste_gramatica_veredito.py --sombra): falso PODE ZERO no
   teste, concordância ≥98% (silêncio conta contra), amostra de
   teste ≥20 com ≥5 PODE e ≥5 NÃO julgados. Reprovado fica em
   sombra com o motivo gravado. ler() só responde tema promovido;
   julgar() é a leitura crua da sombra.
"""

import json
import re
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent
ESTADO_PATH = BASE / "gramatica_veredito_estado.json"

PODE = "PODE"
COND = "PODE_COM_CONDICAO"
COCHILO = "PODE_SO_COCHILO"
NAO = "NAO_PODE"
NAO_DIZ = "NAO_DIZ"

TEMAS = ("tatuagem", "pernoite", "pet", "day_use")


def _norm(texto):
    t = unicodedata.normalize("NFKC", texto or "")
    return re.sub(r"[ \t　]+", "", t)


def _frases(texto):
    partes = re.split(r"(?<=[。！？])|\n+", _norm(texto))
    return [p.strip("・●■☆※") for p in partes if p and p.strip()]


# Escopo genérico: a frase fala de lugares em geral, não deste.
_GENERICO = re.compile(
    r"によっては|場合がございます|場合があります|場合がある|"
    r"一般的に|各道の駅|多くの施設|施設によって|看板など")

_NEG = (r"不可|禁止|お断り|できません|いただけません|"
        r"ご遠慮|お控え|認めていません|認められていません|"
        r"入らせない|入れません|入場できません|NG")
_PERM = (r"可能|できます|いただけます|ご利用可|利用可|入浴可|"
         r"入館可|入場可|同伴可|(?<!不)可(?![否])|OK|大丈夫|"
         r"問題ありません|歓迎")


def _tem(padrao, frase):
    return re.search(padrao, frase) is not None


# ---------------- tatuagem ----------------
_TAT_ANCORA = r"タトゥー|入れ墨|入墨|刺青|イレズミ|いれずみ|TATTOO|tattoo"


def _tatuagem_frase(f):
    if not _tem(_TAT_ANCORA, f):
        return None
    # condição: adesivo/cobrir — exige VERBO de cobrir. O substantivo
    # シール sozinho pode ser item da lista de proibidos
    # (入れ墨・タトゥー・タトゥーシール…固くお断り): isso é NÃO.
    if _tem(r"(シール|カバー)[^。]{0,10}?(隠|覆|貼)|"
            r"(隠|覆)(して|せば|せる|っていただければ|っていただく)|"
            r"シール等で|カバーシール[^。]{0,10}?隠", f) and \
            _tem(_PERM + r"|お願い|ください|入浴|利用|入館", f):
        if _tem(r"シール(も|等も|でも)?(不可|禁止|お断り)", f):
            return (NAO, "proibido")
        return (COND, "adesivo")
    # condição: só no privativo
    if _tem(r"貸切|家族風呂|個室|プライベート", f) and \
            _tem(_PERM + r"|のみ|だけ", f):
        return (COND, "so_no_privativo")
    # condição: tamanho
    if _tem(r"掌|手のひら|ワンポイント|小さい|小さな", f) and \
            _tem(_PERM, f):
        return (COND, "tamanho")
    if _tem(_NEG + r"|×", f):
        return (NAO, "proibido")
    if _tem(r"制限(は|も)?(ございません|ありません|なし|ない)|"
            r"特に制限", f):
        return (PODE, "livre")
    if _tem(_PERM, f) and not _tem(r"ただし|場合|限り|条件", f):
        return (PODE, "livre")
    return None


# ---------------- pernoite no carro ----------------
def _pernoite_frase(f):
    if _GENERICO.search(f) and not _tem(r"RVパーク|当駅|当施設|当館", f):
        return None
    ancora = _tem(r"車中泊|仮眠|宿泊|キャンプ泊|RVパーク|RVPark|"
                  r"くるま旅|車中での|夜間駐車", f)
    if not ancora:
        return None
    # proibição ancorada (pernoite/宿泊目的/camp)
    if _tem(r"(車中泊|キャンプ泊|宿泊目的|宿泊を目的|泊まること|"
            r"車中での宿泊)[^。]{0,14}?"
            r"(禁止|不可|できません|お断り|ご遠慮|遠慮|お控え|"
            r"避ける|認めていません|やめて)", f) or \
       _tem(r"車中泊(は|を)?(禁止|不可)", f) or \
       _tem(r"宿泊目的でのご利用はご遠慮", f):
        # cochilo liberado na mesma frase resolve pra cochilo
        if _tem(r"仮眠|休憩", f) and _tem(r"できます|可能|(?<!不)可", f):
            return (COCHILO, "so_cochilo")
        return (NAO, "proibido")
    if _tem(r"RVパーク(は|が)?(ございません|ありません|なし|無し)", f):
        return (NAO, "sem_rv_park")
    # permissão de pernoite
    if _tem(r"車中泊(が|は|も)?(可能|できる|できます|(?<!不)可|OK|"
            r"専用|用|サイト|スペース|エリア|サービス)", f) or \
       _tem(r"車中泊可能な", f) or \
       _tem(r"車中泊の可否[^。]{0,12}?(基本的には)?(?<!不)可", f) or \
       _tem(r"車中での(休憩・)?宿泊[^。]{0,10}?(いただけます|できます|可能)", f) or \
       _tem(r"クルマに宿泊する", f):
        return (PODE, "carro")
    # RVパーク presente (instalação de pernoite por definição),
    # sem negação: preço/reserva/電源/あり/併設 ou nome próprio
    if _tem(r"RVパーク|RVPark", f) and not _tem(_NEG, f):
        return (PODE, "rv_park")
    if _tem(r"くるま旅施設", f):
        return (PODE, "carro")
    # cochilo: 仮眠・休憩 liberado não é pernoite
    if _tem(r"仮眠|休憩", f) and \
            _tem(r"できます|可能|(?<!不)可|スペース|エリア|専用", f):
        return (COCHILO, "so_cochilo")
    return None


# ---------------- pet ----------------
def _pet_frase(f):
    if _tem(r"介助犬|盲導犬|補助犬|聴導犬", f) and \
            not _tem(r"ペット|愛犬|ドッグラン", f):
        return None
    ancora = _tem(r"ペット|愛犬|ドッグラン|ドックラン|犬|ワンちゃん|"
                  r"わんちゃん|同伴", f)
    if not ancora:
        return None
    # exceção de cão-guia não libera pet: negação manda
    if _tem(r"(ペット|犬|愛犬)[^。]{0,16}?"
            r"(不可|禁止|×|できません|お断り|ご遠慮|入らせない|"
            r"入れません|同伴不可|入場できません)", f) or \
       _tem(r"ペット同伴×|ペット同伴不可|同伴をご遠慮", f):
        # escopo que resolve: terraço/área externa liberada
        if _tem(r"テラス|屋外|敷地内|ドッグラン", f) and \
                _tem(r"できる|できます|可能|(?<!不)可|ございます|あります", f) \
                and _tem(r"テラス|屋外", f):
            return (COND, "so_area_externa")
        return (NAO, "proibido")
    if _tem(r"(愛犬広場|ドッグラン)[^。]{0,32}?(中止|休止|廃止|"
            r"ございません|ありません)", f):
        return (NAO, "sem_area")
    # condição: trela/caixa/tamanho
    if _tem(r"リード|ケージ|キャリー|小型犬|抱っこ|マナーパンツ", f) and \
            _tem(r"同伴|入場|入店|一緒|利用|連れ|繋いで|つないで|"
                 r"専用|可能|(?<!不)可", f):
        return (COND, "com_condicao")
    if _tem(r"(ペット|愛犬|犬|ワンちゃん|わんちゃん)[^。]{0,12}?"
            r"(同伴可|同伴可能|入場可|入店可|(?<!不)可|OK|"
            r"一緒に|と一緒|連れて)", f) and \
            not _tem(_NEG, f):
        return (PODE, "pet")
    # ドッグラン presente sem negação = área de cachorro existe
    if _tem(r"ドッグラン|ドックラン", f) and not _tem(_NEG + r"|中止", f):
        return (PODE, "dogrun")
    if _tem(r"(ペット|愛犬)と[^。]{0,14}?(できる|できます|楽しめ|"
            r"過ごせ|お食事|食事)", f) and not _tem(_NEG, f):
        return (PODE, "pet")
    if _tem(r"愛犬と|犬と一緒|愛犬家", f) and \
            _tem(r"楽しめ|過ごすこと|一緒", f):
        return (PODE, "pet")
    return None


# ---------------- day-use ----------------
def _day_use_frase(f):
    if _tem(r"宿泊者(様)?専用|ご宿泊者(様)?(専用|のみ|だけ)|"
            r"宿泊のお客様(のみ|だけ|専用)", f):
        return (NAO, "so_hospede")
    if not _tem(r"日帰り|立ち寄り湯|外来入浴|宿泊以外|宿泊者以外", f):
        return None
    # proibição colada na âncora (o お断り do 水着 não fecha o
    # day-use: distância curta entre âncora e negação)
    if _tem(r"(水着|ドライスーツ|等)での日帰り", f):
        return (PODE, "day_use")
    if _tem(r"(日帰り入浴|日帰り利用|日帰り温泉|日帰り)"
            r"(は|を|のご利用は|の利用は|でのご利用は)?"
            r"(不可|できません|行っておりません|"
            r"受け付けておりません|お断り|ございません|"
            r"ありません|なし)", f) or \
       _tem(r"日帰り[^。]{0,6}?(不可|禁止)", f):
        return (NAO, "sem_day_use")
    if _tem(r"日帰り(温泉|入浴|利用|プラン|湯|客|の方)|"
            r"立ち寄り湯|外来入浴", f):
        return (PODE, "day_use")
    if _tem(r"日帰り", f) and _tem(_PERM + r"|受付|営業|料金", f):
        return (PODE, "day_use")
    return None


_JUIZES = {
    "tatuagem": _tatuagem_frase,
    "pernoite": _pernoite_frase,
    "pet": _pet_frase,
    "day_use": _day_use_frase,
}


def julgar(tema, texto):
    """Leitura crua (sombra): {veredito, banda, frase, divergencia}.
    Frase é a citação que sustenta; sem frase ancorada, NÃO DIZ."""
    juiz = _JUIZES[tema]
    achados = []
    for f in _frases(texto):
        r = juiz(f)
        if r:
            achados.append((r[0], r[1], f))
    if not achados:
        return {"veredito": NAO_DIZ, "banda": None, "frase": None,
                "divergencia": False}
    vereditos = {a[0] for a in achados}
    # condição/cochilo convive com proibição do caso geral:
    # é a leitura fina, não conflito (adesivo × proibido,
    # cochilo × pernoite proibido, terraço × interior)
    if COND in vereditos and vereditos <= {COND, NAO, PODE}:
        a = next(a for a in achados if a[0] == COND)
        return {"veredito": COND, "banda": a[1], "frase": a[2],
                "divergencia": NAO in vereditos}
    if COCHILO in vereditos and vereditos <= {COCHILO, NAO}:
        a = next(a for a in achados if a[0] == COCHILO)
        return {"veredito": COCHILO, "banda": a[1], "frase": a[2],
                "divergencia": NAO in vereditos}
    if vereditos == {NAO, PODE} and tema == "pet":
        ext = [a for a in achados if a[0] == PODE and
               _tem(r"テラス|屋外|敷地", a[2])]
        if ext:
            return {"veredito": COND, "banda": "so_area_externa",
                    "frase": ext[0][2], "divergencia": True}
    if len(vereditos) == 1:
        a = achados[0]
        return {"veredito": a[0], "banda": a[1], "frase": a[2],
                "divergencia": False}
    # conflito sem escopo que resolva: cala, nunca PODE
    return {"veredito": NAO_DIZ, "banda": None,
            "frase": achados[0][2], "divergencia": True,
            "conflito": sorted(vereditos)}


def _estado():
    try:
        return json.loads(ESTADO_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {"temas": {}}


def ler(tema, texto):
    """Leitura promovida: só responde tema com enabled no estado;
    tema em sombra cala (NÃO DIZ) mesmo que julgar() saiba."""
    temas = _estado().get("temas") or {}
    if not (temas.get(tema) or {}).get("enabled"):
        return {"veredito": NAO_DIZ, "banda": None, "frase": None,
                "divergencia": False, "sombra": True}
    return julgar(tema, texto)
