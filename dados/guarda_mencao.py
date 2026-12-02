#!/usr/bin/env python3
"""GUARDA_MENCAO — a guarda "menção ≠ prova" do braço de dados.

Lição de 2026-12-02 (o laço de lições, licoes/): das ~71 dúvidas
registradas em licoes/propostas.json, a família dominante (~59) é
uma só — o olho tratou MENÇÃO SOLTA como PROVA: o termo genérico de
categoria ("温泉施設") numa lista, texto regional/turístico da
cidade, a instalação VIZINHA, "acesso a X", a tabela de preços de
OUTRO serviço, a menção genérica da camada irmã. A lição de texto
do Shibu falhou o gabarito 5 vezes — lição de texto não segura;
guarda determinística segura. Esta é a guarda, no molde da
guarda de nomes (dados/nomes.py): módulo puro, sem IA/olho, que
qualquer peça pode importar e aplicar ANTES de aceitar um
veredito afirmativo.

Pergunta que a guarda responde: a citação VINCULA o fato a ESTE
lugar/atividade, com dado operacional (a regra daquela atividade,
o preço quando o critério pede preço, o horário), ou é só uma
menção solta? Menção solta não derruba pra "não" — derruba pra
NÃO DIZ, que é a doutrina da casa: sem prova vinculada, o robô
não chuta nem pra um lado nem pro outro.

Contrato:
    guarda_mencao(veredito, citacao, tipo, criterio="") ->
        (decisao, motivo)
    decisao: "ACEITA" ou "DERRUBA_PRA_NAO_DIZ"
    motivo:  código da razão (None quando ACEITA por prova;
             ver MOTIVOS abaixo). Em ACEITA sem prova avaliada
             (veredito fora de escopo), motivo="fora_de_escopo".

    veredito: "sim"/"PODE" (o caso da guarda); "nao" só é
        avaliado em critério de fechamento, onde os dois lados
        afirmam um fato (fechada × aberta) — espelha a régua que
        o hunter.py já aplica em _fechamento_guard.
    citacao:  o trecho citado INTEIRO. A busca roda no trecho
        completo, segmento a segmento — NUNCA só nas linhas
        numeradas do recorte (o erro inverso, família C6 do
        laço: prova real fora do excerto numerado — ex. o preço
        do Kuni, a温泉併設 do Towawa — CONTA como prova; a
        guarda não pode fabricar NÃO DIZ onde há dado).
    tipo:     "existencia" | "permissao" | "preco"
        (aceita os aliases existence/permission/price-bearing).
        "preco" = critério que pede preço junto (ex. o onsen do
        plano michi: "入浴施設はありますか？料金はいくらですか？").
    criterio: id do critério (onsen, dog, car_sleep, tatuagem,
        crianca, closed/fechamento...) — escolhe o vocabulário
        de termos do serviço e os serviços-irmãos conhecidos.

MOTIVOS (códigos de derrubada):
    sem_citacao               veredito sem citação nenhuma
    termo_generico            só o termo de categoria, sozinho/
                              em lista ("温泉施設" e nada mais)
    mencao_sem_preco          critério pede preço, a citação
                              menciona o serviço mas não traz
                              preço nenhum vinculado
    preco_sem_servico         há preço, mas o serviço do
                              critério não aparece (tabela de
                              outro serviço)
    servico_irmao             só o serviço-irmão aparece
                              (足湯 não é 温泉； irmão não prova)
    texto_regional            texto da cidade/região, não
                              deste lugar ("…できる町です")
    acesso_a_outro_lugar      "acesso a X" — proximidade não é
                              presença ("温泉郷へのアクセス")
    instalacao_vizinha        a instalação nomeada é a vizinha,
                              sem dado operacional deste lugar
    regra_de_outro_criterio   a regra citada é de outra
                              atividade (宿泊不可 citado pra
                              onsen; 登山 citado pra cachorro)
    lista_outros_servicos     lista de instalações sem o
                              serviço do critério
    sem_mencao_ao_criterio    nenhum termo do critério no trecho
    recomendacao_sem_regra    texto promocional ("おすすめ")
                              sem regra da atividade
    mencao_sem_regra          critério de permissão sem a frase
                              da regra (possível/proibido/área
                              designada) na mesma frase do termo
    mencao_sem_dado_operacional  termo presente, mas nenhum
                              dado operacional o vincula ao lugar
    aviso_sem_dado_operacional   aviso ("営業時間変更のお知らせ")
                              sem horário nem estado no trecho
    fechamento_sem_prova_total   "fechada" sem a frase do
                              fechamento total (régua do hunter)

Determinístico, zero IA/olho. NÃO está ligado ao hunter.py nem
a workflow nenhum (2026-12-02): nasce provado offline contra o
livro de dúvidas; a ligação é decisão separada do Fabricio.
"""

import re
import unicodedata

ACEITA = "ACEITA"
DERRUBA = "DERRUBA_PRA_NAO_DIZ"

_TIPOS = {
    "existencia": "existencia", "existence": "existencia",
    "existência": "existencia",
    "permissao": "permissao", "permission": "permissao",
    "permissão": "permissao",
    "preco": "preco", "price": "preco", "price-bearing": "preco",
    "preço": "preco",
}

_AFIRMATIVO = {"sim", "pode", "yes", "true", "s"}
_NEGATIVO = {"nao", "não", "nao_pode", "não_pode", "no"}

# Vocabulário por critério: os termos que NOMEIAM o serviço.
_TERMOS = {
    "onsen": ("温泉", "入浴", "浴場", "大浴場", "露天風呂", "内湯",
              "外湯", "日帰り入浴", "日帰り温泉", "貸切風呂", "浴室"),
    "banho": ("温泉", "入浴", "浴場", "大浴場", "露天風呂", "内湯",
              "外湯", "日帰り入浴", "日帰り温泉", "貸切風呂", "浴室"),
    "dog": ("ドッグラン", "犬の入場", "ペット入場", "犬同伴",
            "ペット同伴", "犬連れ", "ペット連れ", "犬の同伴"),
    "car_sleep": ("車中泊",),
    "pernoite": ("車中泊",),
    "tatuagem": ("タトゥー", "刺青", "入れ墨"),
    "crianca": ("子供", "子ども", "お子様", "小学生", "幼児"),
    "crianca_preco": ("子供", "子ども", "お子様", "小学生", "幼児"),
}
# Serviços-irmãos: parentes que NÃO provam o critério.
_IRMAOS = {
    "onsen": ("足湯",),
    "banho": ("足湯",),
    "dog": ("登山",),
}
# Regras de OUTROS critérios que costumam ser citadas por engano,
# por critério-alvo: (marcador na citação, leitura)
_OUTRO_CRITERIO = {
    "onsen": ("宿泊は不可", "宿泊不可", "避難目的以外での宿泊"),
    "banho": ("宿泊は不可", "宿泊不可", "避難目的以外での宿泊"),
    "dog": ("登山はご遠慮", "登山は不可"),
}

# Marcas de moldura (frames) que desvinculam a menção do lugar.
_RE_ACESSO = re.compile(r"へのアクセス|アクセスも最適|アクセスに便利|"
                        r"アクセスが便利|アクセス良好")
_RE_VIZINHO = re.compile(r"近隣施設|近くの|近隣の|周辺施設|周辺の温泉")
_RE_REGIONAL = re.compile(r"町です|市です|地域|温泉郷|一帯")
_RE_REGIONAL_FORTE = re.compile(r"湧いており|巡るという楽しみ方|"
                                r"といわれる|と言われる")
_RE_RECOMENDACAO = re.compile(r"おすすめ|オススメ|人気の|話題の")

# Dado operacional genérico.
_RE_PRECO = re.compile(r"\d[\d,]*\s*円|無料")
_RE_HORA = re.compile(r"\d{1,2}\s*[:：]\s*\d{2}")
_RE_OPERACIONAL = re.compile(
    r"営業時間|営業は|受付時間|受付は|定休日|休館日|休業|"
    r"があります|あります|完備|備えられ|併設する|併設の|"
    r"ご利用いただけます|利用可能|入浴可能|入浴できます")
# Regra de permissão: a frase da regra, na MESMA frase do termo.
_RE_REGRA = re.compile(
    r"可能|できます|いただけます|許可|認められて|ＯＫ|OK|"
    r"ご遠慮|禁止|不可|区画が設けられ|区画が設けられて|"
    r"専用区画|専用スペース|専用エリア|カバーシール|料金")
# Fechamento (espelho das marcas do hunter.py).
_FECHAMENTO_TOTAL = ("全館休業", "全館休館", "休館", "閉館", "閉店",
                     "営業終了", "廃業", "臨時休業", "長期休業",
                     "リニューアル休業", "休業中", "閉鎖")
_ABERTO_MARCAS = ("年中無休", "営業中", "通常営業")


def _norm(s):
    return unicodedata.normalize("NFKC", s or "")


def segmentos(trecho):
    """O trecho INTEIRO em segmentos (frases/linhas), com o
    prefixo de numeração do recorte ("12: ", "12：") removido.
    A prova pode estar em qualquer segmento — numerado ou não
    (família C6: nunca olhar só as linhas com número)."""
    txt = _norm(trecho)
    partes = re.split(r"[\n。；;]+", txt)
    out = []
    for p in partes:
        p = re.sub(r"^\s*\d+\s*[:：.、\)]\s*", "", p).strip()
        if p:
            out.append(p)
    return out


def _temos(trecho, termos):
    return [t for t in termos if t in trecho]


def _generico_sozinho(trecho, termos):
    """True se, tirando os termos do serviço e pontuação, quase
    nada sobra — o 'termo de categoria numa lista' clássico."""
    resto = trecho
    for t in sorted(termos, key=len, reverse=True):
        resto = resto.replace(t, "")
    resto = re.sub(r"[\s、,・:：/／\-—–|｜]+", "", resto)
    return len(resto) <= 4


def _moldura(trecho, criterio):
    """A moldura desvinculante dominante do trecho, se houver."""
    if _RE_ACESSO.search(trecho):
        return "acesso_a_outro_lugar"
    if _RE_VIZINHO.search(trecho):
        return "instalacao_vizinha"
    if _RE_REGIONAL.search(trecho) and _RE_REGIONAL_FORTE.search(trecho):
        return "texto_regional"
    outro = _OUTRO_CRITERIO.get(criterio, ())
    if any(m in trecho for m in outro):
        return "regra_de_outro_criterio"
    return None


def _guarda_fechamento(veredito, trecho):
    """Critério de fechamento: os dois lados afirmam fato.
    'sim' (fechada) exige a frase do fechamento total; 'nao'
    (aberta) exige dado de funcionamento — aviso solto não é
    dado (espelha _fechamento_guard do hunter.py)."""
    if veredito in _AFIRMATIVO:
        if any(m in trecho for m in _FECHAMENTO_TOTAL):
            return ACEITA, None
        return DERRUBA, "fechamento_sem_prova_total"
    if any(m in trecho for m in _ABERTO_MARCAS):
        return ACEITA, None
    if _RE_HORA.search(trecho) and (
            "営業" in trecho or "時間" in trecho
            or trecho.count(":") >= 2 or "24時間" in trecho):
        # tabela de horários da própria casa (com ou sem o
        # rótulo 営業時間) é dado operacional de funcionamento
        return ACEITA, None
    if "休館日" in trecho or "定休日" in trecho:
        # o dia de folga regular nomeado (lugar que nomeia a
        # folga está funcionando)
        return ACEITA, None
    if "お知らせ" in trecho or "営業時間" in trecho:
        return DERRUBA, "aviso_sem_dado_operacional"
    return DERRUBA, "mencao_sem_dado_operacional"


def guarda_mencao(veredito, citacao, tipo, criterio=""):
    """Ver docstring do módulo. Devolve (decisao, motivo)."""
    v = _norm(veredito).strip().lower()
    tipo = _TIPOS.get(_norm(tipo).strip().lower(), "existencia")
    criterio = (criterio or "").strip().lower()
    trecho = _norm(citacao)
    segs = segmentos(trecho)

    if criterio in ("closed", "fechamento", "fechada"):
        if not trecho.strip():
            return DERRUBA, "sem_citacao"
        if v in _AFIRMATIVO or v in _NEGATIVO:
            return _guarda_fechamento(v, trecho)
        return ACEITA, "fora_de_escopo"

    # Veredito sem citação nenhuma não se sustenta em critério
    # nenhum (a coleira clássica: sem quote, sem veredito).
    if not trecho.strip():
        if v in _AFIRMATIVO or v in _NEGATIVO:
            return DERRUBA, "sem_citacao"
        return ACEITA, "fora_de_escopo"
    # A guarda julga a afirmação (sim/PODE); o resto não é dela.
    if v not in _AFIRMATIVO:
        return ACEITA, "fora_de_escopo"

    termos = _TERMOS.get(criterio, ())
    irmaos = _IRMAOS.get(criterio, ())
    achados = _temos(trecho, termos)
    irmaos_achados = _temos(trecho, irmaos)
    tem_preco = bool(_RE_PRECO.search(trecho))
    tem_operacional = bool(_RE_OPERACIONAL.search(trecho)) \
        or bool(_RE_HORA.search(trecho)) or tem_preco
    moldura = _moldura(trecho, criterio)

    # --- critério que pede preço: serviço + preço vinculados ---
    if tipo == "preco":
        if achados and tem_preco:
            return ACEITA, None
        if not achados and irmaos_achados:
            return DERRUBA, "servico_irmao"
        if tem_preco and not achados:
            return DERRUBA, "preco_sem_servico"
        if moldura:
            return DERRUBA, moldura
        if not achados:
            return DERRUBA, "lista_outros_servicos" \
                if ("：" in trecho or ":" in trecho or "、" in trecho) \
                else "sem_mencao_ao_criterio"
        if _generico_sozinho(trecho, termos):
            return DERRUBA, "termo_generico"
        return DERRUBA, "mencao_sem_preco"

    # --- permissão: a frase da regra, na frase do termo ---
    if tipo == "permissao":
        for s in segs:
            if _temos(s, termos) and _RE_REGRA.search(s):
                return ACEITA, None
        if not achados and irmaos_achados:
            return DERRUBA, "servico_irmao"
        if moldura:
            return DERRUBA, moldura
        if not achados:
            outro = _OUTRO_CRITERIO.get(criterio, ())
            if any(m in trecho for m in outro):
                return DERRUBA, "regra_de_outro_criterio"
            return DERRUBA, "sem_mencao_ao_criterio"
        if _RE_RECOMENDACAO.search(trecho):
            return DERRUBA, "recomendacao_sem_regra"
        if _generico_sozinho(trecho, termos):
            return DERRUBA, "termo_generico"
        return DERRUBA, "mencao_sem_regra"

    # --- existência: termo + dado operacional no trecho inteiro ---
    if achados and tem_operacional:
        return ACEITA, None
    if not achados and irmaos_achados:
        # Irmão COM dado operacional próprio não prova o
        # critério (営業 doドッグラン prova oドッグラン — que
        # É o termo do critério dog; 足湯 não prova温泉).
        return DERRUBA, "servico_irmao"
    if moldura:
        return DERRUBA, moldura
    if not achados:
        outro = _OUTRO_CRITERIO.get(criterio, ())
        if any(m in trecho for m in outro):
            return DERRUBA, "regra_de_outro_criterio"
        return DERRUBA, "lista_outros_servicos" \
            if ("：" in trecho or ":" in trecho or "、" in trecho) \
            else "sem_mencao_ao_criterio"
    if _generico_sozinho(trecho, termos):
        return DERRUBA, "termo_generico"
    return DERRUBA, "mencao_sem_dado_operacional"


def avaliar(veredito, citacao, tipo, criterio=""):
    """A mesma guarda, em dict — pra quem registra a decisão."""
    decisao, motivo = guarda_mencao(veredito, citacao, tipo,
                                    criterio)
    return {"decisao": decisao, "motivo": motivo,
            "derruba": decisao == DERRUBA}
