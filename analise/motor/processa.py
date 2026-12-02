#!/usr/bin/env python3
"""Pipeline de UM lugar — compartilhado por todos os escritores.

Passos: buscar as páginas da OTA (Jalan primária, Rakuten
secundária) -> adaptar -> classificar pictogramas/rótulos pelo
dicionário -> pontuar pela rubrica -> montar texto-molde ->
renderizar a página. Devolve (fatos, scores, pagina_html) ou
levanta LugarEstacionado com o motivo (o escritor registra e
segue — skip-and-retry, como o resto da frota).
"""

from datetime import datetime
from zoneinfo import ZoneInfo

from . import (adapt_jalan, adapt_rakuten, busca, leitura, molde, picto,
               rubrica, texto)

HOJE = datetime.now(ZoneInfo("Asia/Tokyo")).strftime("%Y-%m-%d")


class LugarEstacionado(Exception):
    pass


def _buscar_pagina(url):
    try:
        return busca.buscar(url)
    except busca.BuscaFalhou as e:
        return {"erro": str(e), "url": url}


def _conta_rotulos_instalacao(texto):
    """B37 (visibilidade, NÃO parsing): quantos rótulos de
    instalação/banho/acesso do dicionário (picto.INSTALACAO)
    APARECEM no texto da página. Hoje picto.instalacao() nunca
    é chamado pelo parser — todo rótulo encontrado é, portanto,
    NÃO tratado; a contagem só torna a deriva visível no resumo
    da corrida. Não muda nenhum fato, escore ou página."""
    if not texto:
        return 0
    return sum(1 for rotulo in picto.INSTALACAO if rotulo in texto)


def processar(lugar, ficha, modo, rankings, areas_rakuten, conjunto=None):
    """rankings: cache {url: itens} de rankings do Jalan já
    buscados na corrida; areas_rakuten: idem {area: itens};
    conjunto: resumos comparáveis dos OUTROS lugares já gravados
    pelo mesmo escritor (motor.leitura.resumo_de_auditoria) —
    é dele que a NOSSA LEITURA tira posição e normas; sem
    conjunto, a leitura usa só a banda da área e a própria ficha."""
    fatos = {"jalan": None, "rakuten": None, "desconhecidos": [],
             "vias": {}}
    erros = []
    jalan_id = lugar.get("jalan_id")
    rakuten_id = lugar.get("rakuten_id")
    texto_jalan = ""
    if jalan_id:
        url = f"https://www.jalan.net/yad{jalan_id}/"
        res = _buscar_pagina(url)
        if "erro" in res:
            erros.append(f"jalan: {res['erro']}")
        else:
            fatos["jalan"] = adapt_jalan.parse_propriedade(res["texto"])
            fatos["vias"]["jalan"] = res["via"]
            texto_jalan = res["texto"]
    if rakuten_id:
        url = f"https://travel.rakuten.co.jp/HOTEL/{rakuten_id}/"
        res = _buscar_pagina(url)
        if "erro" in res:
            erros.append(f"rakuten: {res['erro']}")
        else:
            fatos["rakuten"] = adapt_rakuten.parse_propriedade(res["texto"])
            fatos["vias"]["rakuten"] = res["via"]
    # B10: nome colhido que é página de erro/lixo ESTACIONA o
    # lugar ANTES de qualquer pontuação/publicação — foi assim
    # que o título-erro do Jalan virou "nome" do Shinyu e do
    # jalan-301467, com página publicada e escore calculado.
    for fonte_ota in ("jalan", "rakuten"):
        nome_colhido = (fatos.get(fonte_ota) or {}).get("nome")
        if nome_colhido:
            motivo_nome = busca.nome_suspeito(nome_colhido)
            if motivo_nome:
                raise LugarEstacionado(
                    f"nome OTA ({fonte_ota}) é página de erro/lixo "
                    f"({motivo_nome}): {nome_colhido!r}")
    if not fatos["jalan"] and not fatos["rakuten"]:
        if not jalan_id and not rakuten_id:
            raise LugarEstacionado("sem localizador OTA (v1: descoberta manual pendente)")
        raise LugarEstacionado("fetch OTA falhou: " + "; ".join(erros))
    j = fatos["jalan"] or {}
    r = fatos["rakuten"] or {}
    # pictogramas/rótulos -> fatos canônicos (+ desconhecidos)
    if j.get("amenidades_brutas"):
        canon, desc = picto.classificar_amenidades(j["amenidades_brutas"])
        fatos["amenidades_canonicas"] = canon
        fatos["desconhecidos"] += [
            {"rotulo": d, "fonte": "jalan", "lugar": lugar["id"]} for d in desc]
    # sinais derivados verificáveis
    fatos["cultural"] = ("登録有形文化財" in texto_jalan) or None
    fatos["higaeri"] = r.get("higaeri")
    fatos["tem_daiyokujo"] = ("大浴場" in texto_jalan) or None
    fatos["cafe_incluso"] = (("朝食付き" in texto_jalan)
                             or ("朝食付プラン" in texto_jalan)) or None
    # preço + banda da área
    banda = None
    preco, preco_fonte = None, None
    banda_url = lugar.get("banda_url")
    if banda_url:
        if banda_url not in rankings:
            res = _buscar_pagina(banda_url)
            rankings[banda_url] = (adapt_jalan.parse_ranking(res["texto"])
                                   if "erro" not in res else [])
        itens = rankings[banda_url]
        banda = rubrica.mediana_banda(itens)
        if banda:
            banda["fonte_url"] = banda_url
        if jalan_id:
            meu = next((i for i in itens if i["jalan_id"] == jalan_id), None)
            if meu and meu.get("preco_min_pessoa"):
                preco = meu["preco_min_pessoa"]
                preco_fonte = "じゃらんnet 売上ランキング（エリア）"
    area_r = lugar.get("rakuten_area")
    if area_r and rakuten_id:
        if area_r not in areas_rakuten:
            url = f"https://travel.rakuten.co.jp/onsen/nagano/{area_r}.html"
            res = _buscar_pagina(url)
            areas_rakuten[area_r] = (adapt_rakuten.parse_area(res["texto"])
                                     if "erro" not in res else {})
        meu = areas_rakuten[area_r].get(rakuten_id)
        if meu:
            if r.get("avaliacao") is None and meu.get("avaliacao"):
                r["avaliacao"] = meu["avaliacao"]
                r["avaliacoes_n"] = meu["avaliacoes_n"]
            if preco is None and meu.get("preco_min_taxa_incl"):
                preco = meu["preco_min_taxa_incl"]
                preco_fonte = "楽天トラベル エリア一覧（最安・税込）"
    fatos["preco_min_pessoa"] = preco
    fatos["preco_fonte"] = preco_fonte
    # rubrica + texto + página
    if modo == "hotel":
        scores = rubrica.pontuar_hotel(fatos, banda, ficha)
        rubrica_titulo = "ホテル rubrica（立地・部屋・朝食・価格）"
    else:
        scores = rubrica.pontuar_hospedagem(ficha, fatos, banda)
        rubrica_titulo = "宿・湯 rubrica（湯・タトゥー・家族・価格）"
    paragrafos = texto.montar(lugar, ficha, fatos, scores, banda)
    itens_leitura = leitura.gerar(lugar, ficha, fatos, scores, banda,
                                  conjunto, modo)
    urls = {"jalan": f"https://www.jalan.net/yad{jalan_id}/" if jalan_id else None,
            "rakuten": (f"https://travel.rakuten.co.jp/HOTEL/{rakuten_id}/"
                        if rakuten_id else None),
            "agregados": []}
    if fatos["jalan"]:
        urls["agregados"].append(("じゃらん", fatos["jalan"], urls["jalan"]))
    if fatos["rakuten"]:
        urls["agregados"].append(("楽天トラベル", fatos["rakuten"], urls["rakuten"]))
    pagina = molde.renderizar(lugar, ficha, fatos, scores, paragrafos,
                              banda, HOJE, urls, rubrica_titulo,
                              leitura_html=leitura.html(itens_leitura))
    auditoria = {
        "id": lugar["id"], "gerado_em": HOJE, "modo": modo,
        "ficha": ficha, "ota": {"jalan": fatos["jalan"],
                                "rakuten": fatos["rakuten"]},
        "amenidades_canonicas": fatos.get("amenidades_canonicas"),
        "preco_min_pessoa": preco, "preco_fonte": preco_fonte,
        "banda": banda, "scores": scores, "leitura": itens_leitura,
        "desconhecidos": fatos["desconhecidos"], "vias": fatos["vias"],
        "fontes": [u for u in (urls["jalan"], urls["rakuten"], banda_url) if u],
        # B37: visibilidade da deriva do dicionário (só contagem;
        # não alimenta fato, escore nem texto da página).
        "visibilidade": {
            "rotulos_instalacao_encontrados_nao_tratados":
                _conta_rotulos_instalacao(texto_jalan),
            "picto_desconhecidos": len(fatos["desconhecidos"]),
        },
    }
    return auditoria, pagina
