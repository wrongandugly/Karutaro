# -*- coding: utf-8 -*-
"""
banhos/confianca.py — regras de confiança dos dados de banhos
(decisão do Fabricio, 2026-12-14, após auditoria das 118 fichas).

Quatro defeitos corrigidos na origem, regra pura e compartilhada
entre leitor (ficha nasce certa), montagem (página nunca mostra
o defeito) e a correção das fichas já gravadas:

1. PREÇO POR CONTEXTO — taxa noturna (深夜料金), ingresso de
   esqui (リフト券) e preço de outro serviço/membro (打席・会員)
   nunca viram "adulto". Cada contexto tem campo próprio dentro
   do fato de preço (`precos_contexto`), com a mesma citação.
2. SELO [AGREGADOR] — portal que lista muitas casas (turismo,
   guia, associação de área) não é OFICIAL. OFICIAL é só o site
   da própria casa ou órgão público; SEGUNDO A FONTE é fonte
   pública nomeada que não é agregador.
3. DAY-USE SÓ COM PROVA — PODE só quando o trecho citado afirma
   (frase, horário, tarifa, aviso a cliente de day-use). Título
   de página e rótulo solto (日帰り入浴 sozinho) viram NÃO DIZ,
   com a citação preservada na ficha.
4. DIVERGÊNCIA NOMEIA O CAMPO — quem lê sabe em qual campo não
   confiar (a montagem usa NOMES_CAMPO).
"""
import re
from urllib.parse import urlparse

CAMADA_OFICIAL = "OFICIAL"
CAMADA_SECUNDARIA = "SEGUNDO_A_FONTE"
CAMADA_AGREGADOR = "AGREGADOR"

# Registro de agregadores: host -> nome público da fonte.
# Classificação domínio a domínio (2026-12-14): portal de
# turismo/guia/associação de área que lista muitas casas.
# Domínio novo de portal entra aqui, nunca como OFICIAL.
AGREGADORES = {
    "yuru-to.net": "ゆる～と (yuru-to.net)",
    "niigata-kankou.or.jp": "にいがた観光ナビ（新潟県観光協会）",
    "db.go-nagano.net": "Go NAGANO（長野県公式観光サイト）",
    "www.e-yuzawa.gr.jp": "越後湯沢観光ナビ",
    "www.tokamachishikankou.jp": "十日町市観光協会",
    "shirahone.org": "白骨温泉公式サイト",
    "myokotourism.jp": "妙高市観光協会 (myokotourism.jp)",
    "www.ina-city-kankou.co.jp": "伊那市観光協会",
    "www.info-yamanouchi.net": "山ノ内町観光情報 (info-yamanouchi.net)",
    "www.komatsuguide.jp": "小松ガイド (komatsuguide.jp)",
    "shimosuwaonsen.jp": "下諏訪温泉 (shimosuwaonsen.jp)",
    "koguriyamaguide.com": "小栗山ガイド (koguriyamaguide.com)",
    "kitagassanso.navishonai.jp": "庄内観光ナビ (navishonai.jp)",
}

NOMES_CAMPO = {
    "day_use": "day-use",
    "horario_day_use": "horário do day-use",
    "preco_adulto": "preço do adulto",
    "tatuagem": "tatuagem",
    "banho_privativo": "banho privativo",
}

# Marcadores de contexto de preço que NÃO é entrada de adulto.
# Ordem importa: o primeiro que casar no trecho decide o campo.
CONTEXTOS_PRECO = (
    ("taxa_noturna", ("深夜料金", "深夜")),
    ("ingresso_esqui", ("リフト券", "リフト料金")),
    ("outro_servico", ("打席", "レンタル料金", "貸出料金")),
)

# Marcadores que só valem colados no valor: "大人850円（入湯税150円
# 含む）" é entrada com imposto dentro; "入湯税大人150円" é só o
# imposto. Idem escalda-pés: "足湯利用料 大人100円" não é entrada
# (defeito 2026-12-22, zaospa: ¥100 de 足湯 virou adulto e travou
# o leitor; 入湯税 ¥150 idem em 8 fichas).
CONTEXTOS_PRECO_COLADOS = (
    ("imposto_banho", ("入湯税",)),
    ("escalda_pes", ("足湯",)),
)


def host_de(url):
    return urlparse(url or "").netloc.lower()


def nome_agregador(url):
    return AGREGADORES.get(host_de(url))


def camada_do_fato(fato):
    """Camada honesta de um fato já gravado: agregador nunca se
    disfarça de OFICIAL nem de SEGUNDO A FONTE."""
    if not fato:
        return None
    if nome_agregador(fato.get("url")):
        return CAMADA_AGREGADOR
    return fato.get("camada")


def contexto_preco(trecho, valor=None):
    """Contexto do preço citado: 'entrada' ou o campo próprio
    (taxa_noturna / ingresso_esqui / outro_servico). Preço de
    membro (会員) também não é entrada do público."""
    t = trecho or ""
    for nome, marcadores in CONTEXTOS_PRECO:
        if any(m in t for m in marcadores):
            return nome
    if valor is not None:
        for m in re.finditer(rf"(?:{valor:,}|{valor})\s*円", t):
            # só o trecho desde o preço anterior: marcador de
            # outro preço não contamina este
            janela = t[max(0, m.start() - 25):m.start()].rsplit("円", 1)[-1]
            for nome, marcadores in CONTEXTOS_PRECO_COLADOS:
                if any(mk in janela for mk in marcadores):
                    return nome
    if valor is not None and "会員" in t:
        m = re.search(rf"{valor:,}\s*円\s*[（(][^）)]*会員", t) or \
            re.search(rf"{valor}\s*円\s*[（(][^）)]*会員", t)
        if m:
            return "outro_servico"
    return "entrada"


_ROTULOS_DAY_USE = {
    "日帰り入浴", "日帰り温泉", "日帰りプラン", "立ち寄り湯",
    "日帰り利用", "日帰り入浴のご案内", "日帰り温泉のご案内",
    "日帰り入浴検索", "天然日帰り温泉", "癒やしの日帰り温泉",
    "おすすめ日帰り温泉", "日帰り温泉を",
}


def _sem_enfeite(t):
    return re.sub(r"[\s■□○〇●※【】《》・\-–—~〜]+", "", t or "")


def day_use_substantivo(trecho):
    """O trecho citado AFIRMA day-use? Título de página (com ｜
    ou 【公式】...｜) e rótulo solto não contam. Conta: horário,
    tarifa, aviso a cliente de day-use, frase de uso ou
    descrição da casa como instalação de day-use."""
    t = (trecho or "").strip()
    if not t:
        return False
    if "日帰り" not in t and "立ち寄り" not in t:
        return False
    if re.search(r"(できますか|ますか|ですか)\s*[？?]", t):
        return False  # pergunta de FAQ não é regra
    if _sem_enfeite(t) in {_sem_enfeite(r) for r in _ROTULOS_DAY_USE}:
        return False
    if "検索" in t or "おすすめ" in t:
        return False  # navegação / lista de recomendação
    if "数が日本一" in t or "2箇所しか" in t:
        return False  # frase sobre a província, não sobre a casa
    if ("｜" in t or "|" in t) and not re.search(
            r"(です。|ます。|ください|下さい)", t):
        return False  # título de página
    if re.search(r"\d{1,2}[:：]\d{2}", t):
        return True
    if "円" in t or "料金" in t or "営業時間" in t:
        return True
    if any(k in t for k in (
            "ご利用いただけ", "ご利用ください", "ご利用下さい",
            "お立ち寄りください", "お立ち寄り下さい",
            "入浴できます", "お楽しみください", "お楽しみ下さい",
            "お客様へ", "お客様は", "お客様も", "お客様が",
            "変更のお知らせ", "営業時間が変わります",
            "予約不要", "親しまれ", "備えた", "誕生")):
        return True
    if re.search(r"(です。|ます。|ください。|下さい。|である。)$", t):
        return True
    if any(k in t for k in ("日帰り温泉入浴施設", "日帰り入浴施設",
                            "日帰り温泉施設")) and "｜" not in t \
            and "|" not in t:
        return True
    return False


def corrigir_ficha(ficha):
    """Aplica as regras a uma ficha gravada, no lugar. Devolve
    a lista de mudanças — vazia se já estava certa. Nada é
    apagado: citação, fonte e data ficam; o que muda é
    veredito/camada/campo que a prova sustenta."""
    mudancas = []
    campos = ficha.get("ficha") or {}

    # 1. preço por contexto
    preco = campos.get("preco_adulto") or {}
    if preco.get("veredito") == "PODE" and preco.get("valor"):
        ctx = contexto_preco(preco.get("trecho"), preco["valor"])
        if ctx != "entrada":
            extras = dict(preco.get("precos_contexto") or {})
            extras[ctx] = {
                "valor": preco["valor"], "trecho": preco.get("trecho"),
                "casamento": preco.get("casamento"),
                "url": preco.get("url"), "fonte": preco.get("fonte"),
                "data": preco.get("data"),
                "camada": camada_do_fato(preco)}
            campos["preco_adulto"] = {
                "valor": None, "veredito": "NAO_DIZ",
                "fonte": preco.get("fonte"), "url": preco.get("url"),
                "trecho": None, "casamento": None,
                "data": preco.get("data"), "fonte_unica": True,
                "camada": camada_do_fato(preco),
                "precos_contexto": extras,
                "nota_confianca": (
                    f"preço citado era {ctx}, não entrada de adulto "
                    "(correção 2026-12-14)")}
            mudancas.append(f"preco_adulto->{ctx}")

    # 2. selo AGREGADOR
    for nome, fato in campos.items():
        if not fato:
            continue
        nome_agr = nome_agregador(fato.get("url"))
        if nome_agr and fato.get("camada") != CAMADA_AGREGADOR:
            fato["camada"] = CAMADA_AGREGADOR
            if fato.get("fonte") in (None, "site oficial"):
                fato["fonte"] = nome_agr
            mudancas.append(f"{nome}:camada=AGREGADOR")

    # 3. day-use só com prova substantiva
    du = campos.get("day_use") or {}
    if du.get("veredito") == "PODE" and not day_use_substantivo(
            du.get("trecho")):
        du["valor"] = None
        du["veredito"] = "NAO_DIZ"
        du["nota_confianca"] = (
            "trecho citado é título/rótulo, não afirma day-use "
            "(correção 2026-12-14)")
        mudancas.append("day_use:PODE->NAO_DIZ")

    return mudancas
