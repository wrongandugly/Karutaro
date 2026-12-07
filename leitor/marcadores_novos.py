#!/usr/bin/env python3
"""MARCADORES NOVOS — as regras CANDIDATAS do piloto de
marcadores (2026-12-03): o programa くるま旅 (JRVA) e o
marcador literal ペット同伴可.

Este módulo NÃO é produção: é o instrumento de medição do
piloto (leitor/piloto_marcadores.py). Única exceção, desde
2026-12-07: a K1-v3 foi PROMOVIDA — a regra oficial mora em
leitor/marcadores.py e o `casar_lista_v3` daqui delega pra
ela (a implementação medida fica guardada em
`_casar_lista_v3_medida`, de referência). Ele classifica
OCORRÊNCIAS dos dois marcadores em textos de páginas, com
guardas de contexto — a lição do arrumador e do piloto
anterior é que MENÇÃO NÃO É PROVA:

  - a frase-definição do programa (「くるま旅施設は、
    車中泊可能な駐車場です」) define o PROGRAMA; achada no
    site do programa ou numa página de terceiro, ela NÃO
    afirma que ESTA estação tem uma instalação — é o falso
    amigo que o piloto anterior quase promoveu (os 3 casos
    de Aomori nasceram da página de lista do kurumatabi.com,
    alcançada por um link genérico de 照合資料 no goodones,
    e as 3 estações NÃO estão na lista oficial);
  - pergunta de FAQ não é afirmação;
  - negação/suspensão no contexto mata a ocorrência;
  - menção a OUTRO lugar (vizinho, próximo, instalação de
    terceiro) não é fato desta estação.

Classificações devolvidas por ocorrência:
  aceita            -> a regra produziria o fato (vai pra
                       verificação manual do piloto: TODAS
                       as aceitas são conferidas à mão no
                       contexto antes de contar precisão)
  aceita_condicional-> (só pet) o sim vem com condição na
                       mesma frase (área, porte, coleira...);
                       a regra produziria sim COM a citação
                       inteira, condição visível
  rejeitada         -> com o motivo (definicao_generica,
                       interrogativa, negacao, suspensao,
                       outro_lugar, referencia, mencao,
                       pagina_do_programa)

E a regra K1 (lista oficial) é separada: casa o nome da
estação com uma ENTRADA da lista oficial do programa
(kurumatabi.com/rvpark/list.html), com desambiguação por
município/endereço — nome igual em lugar diferente NÃO
casa, e caso ambíguo é contado à parte, nunca aceito.
"""

import re

from . import nucleo

# ----------------------------------------------------------------
# Programa くるま旅 — o que a frase garante (fonte oficial)
# ----------------------------------------------------------------

PROGRAMA_URLS = (
    "https://www.kurumatabi.com/rvpark/",
    "https://www.kurumatabi.com/about/parkentry.html",
    "https://www.kurumatabi.com/about/",
)
LISTA_URL = "https://www.kurumatabi.com/rvpark/list.html"

# A frase-definição do programa, verbatim do site oficial
# (banner de kurumatabi.com, conferida ao vivo em 2026-12-03):
DEFINICAO_PROGRAMA = "くるま旅施設は、車中泊可能な駐車場です"
# A ressalva do próprio programa, verbatim:
RESSALVA_PROGRAMA = "休業中のくるま旅施設がございます"

_DOMINIO_PROGRAMA = "kurumatabi.com"

# ----------------------------------------------------------------
# Guardas compartilhadas
# ----------------------------------------------------------------

_INTERROGATIVA = re.compile(r"[？?]|ですか[。\s]|でしょうか[。\s]")
_NEGACAO = re.compile(
    r"では(ありません|ない)|ではございません|"
    r"不可|禁止|お断り|ご遠慮|できません|"
    r"現在は[^。]{0,12}(ありません|ない|終了|休止|休業)")
_SUSPENSAO = re.compile(r"休業中|休止中|一時休止|営業を休止|現在[^。]{0,8}休")
_OUTRO_LUGAR = re.compile(
    r"隣接|隣の|近くの|近隣の|車で\s*[0-9０-９]+\s*分|"
    r"周辺の|向かいの|隣に")
_REFERENCIA = re.compile(r"照合資料|一覧はこちら|詳しくは|リンク")


def _frases(texto):
    return nucleo.frases(texto)


def _janela(texto, termo, raio=160):
    """A janela de contexto em volta da PRIMEIRA ocorrência
    do termo (pra citação e pra verificação manual)."""
    i = (texto or "").find(termo)
    if i < 0:
        return ""
    a = max(0, i - raio)
    b = min(len(texto), i + len(termo) + raio)
    return texto[a:b].strip()


# ----------------------------------------------------------------
# Marcador P — ペット同伴可 literal
# ----------------------------------------------------------------

_PET_PADRAO = re.compile(r"ペット同伴\s*(可|ＯＫ|OK)")
_PET_CONDICAO = re.compile(
    r"ただし|のみ|だけ|エリア|区域|小型犬|中型犬|大型犬|"
    r"ケージ|リード|場合|限り|テラス|屋外|ドッグラン")


def ocorrencias_pet(texto):
    """Todas as ocorrências do marcador literal no texto,
    classificadas. Devolve lista de
    {frase, classe, motivo}."""
    out = []
    for frase in _frases(texto):
        m = _PET_PADRAO.search(frase)
        if not m:
            continue
        if _INTERROGATIVA.search(frase):
            out.append({"frase": frase, "classe": "rejeitada",
                        "motivo": "interrogativa"})
            continue
        # negação DESTE marcador na frase (o marcador existe
        # mas a frase o nega ou o restringe a outro sujeito)
        resto = frase[m.end():]
        if re.search(r"では(ありません|ない)|ではございません",
                     resto) or "同伴可の施設では" in frase:
            out.append({"frase": frase, "classe": "rejeitada",
                        "motivo": "negacao"})
            continue
        if _OUTRO_LUGAR.search(frase):
            out.append({"frase": frase, "classe": "rejeitada",
                        "motivo": "outro_lugar"})
            continue
        if _PET_CONDICAO.search(frase):
            out.append({"frase": frase,
                        "classe": "aceita_condicional",
                        "motivo": "condicao_na_frase"})
            continue
        out.append({"frase": frase, "classe": "aceita",
                    "motivo": "marcador_literal"})
    return out


# ----------------------------------------------------------------
# Marcador K — くるま旅 / RVパーク na página
# ----------------------------------------------------------------

_K_TERMOS = ("くるま旅", "RVパーク", "ＲＶパーク")
_K_EXISTENCIA = re.compile(
    r"(くるま旅施設|くるま旅パーク|RVパーク|ＲＶパーク)"
    r"(が|も|を)?\s*(あります|ございます|併設|設置|完備|"
    r"ご利用いただけます|利用できます|オープン|開設)")
_K_NOMEADO = re.compile(
    r"(RVパーク|ＲＶパーク|くるま旅施設)\s*"
    r"[「『]?\s*道の駅")


def _eh_definicao(frase):
    return DEFINICAO_PROGRAMA in frase.replace(" ", "")


def ocorrencias_kurumatabi(texto, url=""):
    """Todas as ocorrências dos termos do programa no
    texto, classificadas. `url` é a página de onde o texto
    veio: página do próprio programa NUNCA é evidência de
    estação (é a fonte da REGRA, não do fato)."""
    out = []
    dominio = ""
    if url:
        dominio = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
    for frase in _frases(texto):
        if not any(t in frase for t in _K_TERMOS):
            continue
        base = {"frase": frase}
        if dominio.endswith(_DOMINIO_PROGRAMA):
            out.append({**base, "classe": "rejeitada",
                        "motivo": "pagina_do_programa"})
            continue
        if _eh_definicao(frase):
            out.append({**base, "classe": "rejeitada",
                        "motivo": "definicao_generica"})
            continue
        if _INTERROGATIVA.search(frase):
            out.append({**base, "classe": "rejeitada",
                        "motivo": "interrogativa"})
            continue
        if _SUSPENSAO.search(frase):
            out.append({**base, "classe": "rejeitada",
                        "motivo": "suspensao"})
            continue
        if _OUTRO_LUGAR.search(frase):
            out.append({**base, "classe": "rejeitada",
                        "motivo": "outro_lugar"})
            continue
        if _REFERENCIA.search(frase) and not _K_EXISTENCIA.search(frase):
            out.append({**base, "classe": "rejeitada",
                        "motivo": "referencia"})
            continue
        if _K_EXISTENCIA.search(frase) or _K_NOMEADO.search(frase):
            out.append({**base, "classe": "aceita",
                        "motivo": "existencia_na_pagina"})
            continue
        out.append({**base, "classe": "rejeitada",
                    "motivo": "mencao"})
    return out


# ----------------------------------------------------------------
# Regra K1 — a lista oficial do programa
# ----------------------------------------------------------------

def _norm_nome(nome):
    """Normaliza um nome pra casar ficha x lista: tira os
    prefixos genéricos (道の駅, RVパーク) e espaços."""
    n = (nome or "").replace("　", "").replace(" ", "")
    for prefixo in ("道の駅", "RVパーク", "ＲＶパーク",
                    "rvパーク"):
        if n.startswith(prefixo):
            n = n[len(prefixo):]
    return n.strip("「」『』")


def entradas_da_lista(texto_lista):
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


def casar_lista(nome_estacao, muni, texto_lista):
    """Casa UMA estação com a lista oficial. Devolve:
      {"estado": "casa", "entrada": {...}} — nome casou E o
        município da ficha aparece no endereço da entrada;
      {"estado": "ambiguo", "candidatas": [...]} — o nome
        casou em entradas de lugares diferentes;
      {"estado": "fora"} — sem casamento.
    Nome igual em lugar diferente NUNCA vira 'casa'."""
    alvo = _norm_nome(nome_estacao)
    if not alvo or len(alvo) < 2:
        return {"estado": "fora"}
    candidatas = []
    for e in entradas_da_lista(texto_lista):
        nome_entrada = _norm_nome(e["instalacao"])
        # a instalação da lista pode ser 'RVパーク 道の駅X'
        # ou 'RVパーク <nome próprio>'; casa se o nome da
        # estação é o miolo do nome da entrada
        miolo = nome_entrada
        for prefixo in ("道の駅",):
            if miolo.startswith(prefixo):
                miolo = miolo[len(prefixo):]
        if alvo == miolo or (len(alvo) >= 3 and alvo in nome_entrada):
            candidatas.append(e)
    if not candidatas:
        return {"estado": "fora"}
    muni_norm = (muni or "").replace(" ", "").replace("　", "")
    confirmadas = [e for e in candidatas
                   if muni_norm and muni_norm in
                   e["endereco"].replace(" ", "")]
    if len(confirmadas) == 1 and len(candidatas) == 1:
        return {"estado": "casa", "entrada": confirmadas[0]}
    if len(confirmadas) == 1 and len(candidatas) > 1:
        # outras candidatas com o mesmo nome são de OUTROS
        # lugares; a do município certo é a estação — mas o
        # piloto registra a ambiguidade nominal à parte
        return {"estado": "casa", "entrada": confirmadas[0],
                "homonimas": len(candidatas) - 1}
    if len(candidatas) >= 1:
        return {"estado": "ambiguo", "candidatas": candidatas}
    return {"estado": "fora"}


# Tipos de instalação que NÃO são a estação: o コンビニ
# RVパーク é o estacionamento de uma loja de conveniência
# (ローソン etc.) que por acaso fica no mesmo município —
# a medição da v1 achou 4 desses entre 14 casamentos
# （とみうら, 三本木, ちちぶ, みなの), todos falsos positivos
# pra regra 'a estação tem a instalação'.
_TIPOS_NAO_ESTACAO = ("コンビニ", "ローソン")


def _candidatas(nome_estacao, texto_lista, filtrar_tipos):
    alvo = _norm_nome(nome_estacao)
    if not alvo or len(alvo) < 2:
        return alvo, []
    candidatas = []
    for e in entradas_da_lista(texto_lista):
        if filtrar_tipos and any(
                t in e["instalacao"] for t in _TIPOS_NAO_ESTACAO):
            continue
        nome_entrada = _norm_nome(e["instalacao"])
        miolo = nome_entrada
        if miolo.startswith("道の駅"):
            miolo = miolo[len("道の駅"):]
        if alvo == miolo or (len(alvo) >= 3
                             and alvo in nome_entrada):
            candidatas.append(e)
    return alvo, candidatas


def casar_lista_v2(nome_estacao, muni, texto_lista):
    """A regra K1 REFINADA pela medição da v1 (o refinamento
    e o motivo ficam declarados no relatório do piloto):
      - entradas de estacionamento de loja de conveniência
        ficam FORA (não são a estação);
      - quando várias candidatas confirmam no município
        （猪苗代 tinha 4), a que se nomeia '道の駅<nome>' é
        a da estação; sem exatamente uma, é ambíguo.
    O resto é a v1: nome + município, ambíguo nunca aceita."""
    alvo, candidatas = _candidatas(nome_estacao, texto_lista,
                                   filtrar_tipos=True)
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
        da_estacao = [e for e in confirmadas
                      if ("道の駅" + alvo)
                      in _norm_nome(e["instalacao"])]
        if len(da_estacao) == 1:
            return {"estado": "casa", "entrada": da_estacao[0],
                    "homonimas": len(candidatas) - 1,
                    "desambiguacao": "nome 道の駅<nome>"}
        return {"estado": "ambiguo", "candidatas": candidatas}
    return {"estado": "ambiguo", "candidatas": candidatas}


def casar_lista_v3(nome_estacao, muni, texto_lista):
    """A regra K1 RESTRITA à forma que a verificação manual
    da v1/v2 validou: só casa a entrada que se nomeia
    '道の駅<nome da estação>' — a convenção do próprio
    programa pras instalações DA estação (as nomeadas pelo
    LUGAR — はしかみ, おだいとう, しもつま, おながわ —
    eram instalações de terceiros na mesma cidade, e as de
    loja de conveniência idem). Município confirma; mais
    de uma confirmada é ambíguo, nunca aceito.

    PROMOVIDA em 2026-12-07: a regra oficial mora em
    leitor/marcadores.py (casar_lista_kurumatabi_v3 +
    fato_kurumatabi). Esta função DELEGA pra lá — o piloto
    mede a mesma regra que a produção usa, sem segunda
    cópia pra derivar."""
    from . import marcadores
    return marcadores.casar_lista_kurumatabi_v3(
        nome_estacao, muni, texto_lista)


def _casar_lista_v3_medida(nome_estacao, muni, texto_lista):
    """A implementação como foi MEDIDA no piloto (2026-12-03),
    guardada de referência histórica. Não é mais executada:
    quem roda é a cópia promovida em leitor/marcadores.py,
    via a delegação acima."""
    alvo = _norm_nome(nome_estacao)
    if not alvo:
        return {"estado": "fora"}
    # as candidatas da v3 nascem da FORMA do nome (a entrada
    # se nomeia '道の駅<nome>'), não do casamento frouxo da
    # v1 — que perde até nomes curtos embutidos (六合 em
    # '応徳温泉 道の駅六合')
    candidatas = [e for e in entradas_da_lista(texto_lista)
                  if ("道の駅" + alvo)
                  in _norm_nome(e["instalacao"])
                  and not any(t in e["instalacao"]
                              for t in _TIPOS_NAO_ESTACAO)]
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
