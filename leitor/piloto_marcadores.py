#!/usr/bin/env python3
"""PILOTO DE MARCADORES — a medição das regras candidatas
(2026-12-03): o programa くるま旅 (K1 lista oficial, K2
página própria) e o literal ペット同伴可 (P).

O plano (leitor/plano-piloto-marcadores.json) foi commitado
ANTES desta varredura, com o portão declarado: por
marcador, PASSA só com precisão de 100% na amostra
verificada (TODA ocorrência aceita é verificada à mão no
contexto; um falso positivo aceito reprova o marcador) e a
cadeia de citação completa conferindo verbatim ao vivo.

O que ele mede, em SOMBRA (nenhum fato muda, o hunter e as
ondas não são tocados):

  Corpus A (o repo): as citações guardadas das 549 fichas
  (diretorio/wave-*.json) e das 211 entregas do olho
  (results-*.json) — varredura completa das ocorrências
  dos dois marcadores no texto que a frota já leu.

  Corpus B (fresco): as páginas da camada oficial das
  entregas de 64 estações (8 províncias, a piscina
  conversível: car_sleep ou pet em nao_diz), buscadas ao
  vivo — as mesmas páginas que o olho leu, teto de 8 por
  estação.

  K1 (população): o nome+município das 549 estações casado
  com a lista oficial do programa (uma busca só).

Verificação manual: a varredura grava as ocorrências com
"verificacao_manual": null; o Jarbas confere CADA aceita
no contexto e grava o veredito em
leitor/verificacoes-piloto-marcadores.json
({id_ocorrencia: {"veredito": "confere"|"falso_positivo",
"nota": ...}}); a agregação (rodar de novo com o arquivo
presente) calcula a precisão e o portão. Sem verificação,
a precisão sai como null e o portão NÃO passa — piloto
sem conferência não promove nada.

Saída: leitor/relatorio-piloto-marcadores.json.
Rodar da raiz do repo:
    python3 -m leitor.piloto_marcadores
"""

import hashlib
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))

if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

from leitor import marcadores_novos as mn  # noqa: E402
from leitor import nucleo  # noqa: E402

PROVINCIAS_WAVE = ["akita", "aomori", "chiba", "fukushima",
                   "gifu", "gunma", "hokkaido", "ibaraki",
                   "iwate", "miyagi", "nagano", "niigata",
                   "saitama", "tochigi", "yamagata"]


def _oid(*partes):
    h = hashlib.sha256("\n".join(str(p) for p in partes)
                       .encode("utf-8")).hexdigest()
    return h[:16]


def carregar_fichas(base=BASE):
    """As 549 fichas montadas (diretorio/wave-*.json)."""
    fichas = []
    for prov in PROVINCIAS_WAVE:
        caminho = base / "diretorio" / f"wave-{prov}.json"
        if not caminho.exists():
            continue
        onda = json.loads(caminho.read_text(encoding="utf-8"))
        for s in onda.get("stations") or []:
            fichas.append({**s, "_provincia": prov})
    return fichas


def _textos_da_ficha(s):
    textos = []
    for campo in ("pet", "fechamento"):
        q = (s.get(campo) or {}).get("quote")
        if q:
            textos.append(q)
    for q in (s.get("quotes") or {}).values():
        if q:
            textos.append(q)
    return textos


def varrer_texto(texto, url, corpus, want, nome, out):
    """Roda os dois classificadores num texto e registra as
    ocorrências."""
    for marcador, fn in (("pet", mn.ocorrencias_pet),
                         ("kurumatabi", None)):
        if marcador == "pet":
            ocorrencias = fn(texto)
        else:
            ocorrencias = mn.ocorrencias_kurumatabi(texto, url)
        for o in ocorrencias:
            out.append({
                "id": _oid(corpus, want, url, marcador, o["frase"]),
                "corpus": corpus, "want_number": want,
                "estacao": nome, "url": url,
                "marcador": marcador,
                "classe": o["classe"], "motivo": o["motivo"],
                "frase": o["frase"],
                "verificacao_manual": None,
            })


def corpus_A(fichas, base=BASE):
    """A varredura do que a frota guardou: citações das
    fichas + citações das entregas."""
    out = []
    for s in fichas:
        for texto in _textos_da_ficha(s):
            varrer_texto(texto, s.get("source") or "",
                         "A-fichas", s.get("want_number"),
                         s.get("name"), out)
    import glob as _glob
    for caminho in sorted(_glob.glob(str(base / "results-*.json"))):
        entrega = json.loads(Path(caminho).read_text(
            encoding="utf-8"))
        for p in entrega.get("places") or []:
            for a in p.get("answers") or []:
                q = (a.get("quote") or "").strip()
                if q:
                    varrer_texto(q, p.get("url") or "",
                                 "A-entregas",
                                 entrega.get("want_number"),
                                 entrega.get("want_what"), out)
    return out


def corpus_B(plano, fichas_por_want, buscar_fn=nucleo.buscar,
             pausa=0.6):
    """A fatia fresca: as páginas oficiais das entregas da
    amostra, buscadas ao vivo."""
    out = []
    estacoes = []
    cache = {}
    for prov, wants in plano["corpus_B_fresco"]["wants"].items():
        for want in wants:
            caminho = BASE / f"results-{want}.json"
            entrega = json.loads(caminho.read_text(
                encoding="utf-8"))
            urls = []
            for p in entrega.get("places") or []:
                if p.get("layer") != "oficial":
                    continue
                for u in p.get("read_pages") or [p.get("url")]:
                    if u and u not in urls:
                        urls.append(u)
            urls = urls[:8]
            ficha = fichas_por_want.get(want) or {}
            registro = {
                "want_number": want, "provincia": prov,
                "nome": ficha.get("name") or entrega.get("want_what"),
                "car_sleep_ficha": ficha.get("shachuhaku"),
                "pet_ficha": (ficha.get("pet") or {}).get("verdict"),
                "paginas": len(urls), "buscadas": 0, "falhas": 0,
                "k2_aceita": False, "p_aceita": False,
            }
            antes = len(out)
            for url in urls:
                if url in cache:
                    texto = cache[url]
                else:
                    try:
                        texto = nucleo.texto_de(buscar_fn(url))
                        cache[url] = texto
                        registro["buscadas"] += 1
                        if buscar_fn is nucleo.buscar:
                            time.sleep(pausa)
                    except Exception:
                        registro["falhas"] += 1
                        cache[url] = None
                        texto = None
                if texto:
                    varrer_texto(texto, url, "B", want,
                                 registro["nome"], out)
            for o in out[antes:]:
                if o["classe"] in ("aceita", "aceita_condicional"):
                    if o["marcador"] == "kurumatabi":
                        registro["k2_aceita"] = True
                    else:
                        registro["p_aceita"] = True
            estacoes.append(registro)
    return out, estacoes


def medir_K1(fichas, texto_lista):
    """A população inteira contra a lista oficial, nas
    TRÊS versões da regra (a v1 do plano e os dois
    refinamentos que a verificação manual forçou — os
    números das três saem no relatório)."""
    resultados = []
    for s in fichas:
        chave = f"K1-{s.get('name')}|{s.get('muni')}"
        linha = {
            "chave": chave,
            "want_number": s.get("want_number"),
            "nome": s.get("name"), "muni": s.get("muni"),
            "provincia": s.get("_provincia"),
            "car_sleep_ficha": s.get("shachuhaku"),
            "verificacao_manual": None,
        }
        for versao, fn in (("v1", mn.casar_lista),
                           ("v2", mn.casar_lista_v2),
                           ("v3", mn.casar_lista_v3)):
            r = fn(s.get("name"), s.get("muni"), texto_lista)
            linha[versao] = {
                "estado": r["estado"],
                "entrada": r.get("entrada"),
                "homonimas": r.get("homonimas", 0),
                "candidatas": r.get("candidatas"),
            }
        resultados.append(linha)
    return resultados


def agregar(ocorrencias, estacoes_B, k1, plano, verificacoes):
    """A conta do piloto: precisão por marcador (sobre as
    verificações manuais), cobertura e o portão."""
    for o in ocorrencias:
        v = verificacoes.get(o["id"])
        if v:
            o["verificacao_manual"] = v
    for r in k1:
        v = verificacoes.get(r["chave"])
        if v:
            r["verificacao_manual"] = v

    def precisao(marcador, classes_aceitas, fonte):
        # ocorrências ÚNICAS: a mesma frase da mesma estação
        # aparece em mais de um registro (ficha + entrega +
        # fatia fresca) — precisão se mede sobre fatos
        # distintos, não sobre registros
        unicas = {}
        for o in fonte:
            if o.get("marcador", marcador) != marcador:
                continue
            if o["classe"] not in classes_aceitas:
                continue
            chave = (o["want_number"], o["frase"])
            if chave not in unicas or (
                    unicas[chave]["verificacao_manual"] is None
                    and o["verificacao_manual"]):
                unicas[chave] = o
        aceitas = list(unicas.values())
        verificadas = [o for o in aceitas
                       if o["verificacao_manual"]]
        falsos = [o for o in verificadas
                  if o["verificacao_manual"]["veredito"]
                  == "falso_positivo"]
        if not aceitas:
            return {"aceitas": 0, "verificadas": 0,
                    "falsos_positivos": 0, "precisao_pct": None,
                    "sem_aceitas": True}
        if len(verificadas) < len(aceitas):
            return {"aceitas": len(aceitas),
                    "verificadas": len(verificadas),
                    "falsos_positivos": len(falsos),
                    "precisao_pct": None,
                    "sem_verificacao_completa": True}
        return {"aceitas": len(aceitas),
                "verificadas": len(verificadas),
                "falsos_positivos": len(falsos),
                "precisao_pct": round(
                    100.0 * (len(verificadas) - len(falsos))
                    / len(verificadas), 1)}

    p_pet = precisao("pet", ("aceita", "aceita_condicional"),
                     ocorrencias)
    p_k2 = precisao("kurumatabi", ("aceita",), ocorrencias)

    def precisao_k1(versao):
        casa = [r for r in k1 if r[versao]["estado"] == "casa"]
        verif = [r for r in casa if r["verificacao_manual"]]
        falsos = [r for r in verif
                  if r["verificacao_manual"]["veredito"]
                  == "falso_positivo"]
        return {
            "aceitas": len(casa), "verificadas": len(verif),
            "falsos_positivos": len(falsos),
            "precisao_pct": (
                round(100.0 * (len(verif) - len(falsos))
                      / len(verif), 1) if verif
                and len(verif) == len(casa) else None),
            "ambiguos": len([r for r in k1
                             if r[versao]["estado"] == "ambiguo"]),
            "converte_exato": len(
                [r for r in casa
                 if r["car_sleep_ficha"] == "nao_diz"]),
        }

    p_k1 = {v: precisao_k1(v) for v in ("v1", "v2", "v3")}

    # cobertura
    pool_sleep = plano["cobertura"]["pool_car_sleep_nao_diz"]
    pool_pet = plano["cobertura"]["pool_pet_nao_diz"]
    amostra_sleep = [e for e in estacoes_B
                     if e["car_sleep_ficha"] == "nao_diz"]
    amostra_pet = [e for e in estacoes_B
                   if e["pet_ficha"] == "nao_diz"]
    k2_conv_amostra = len([e for e in amostra_sleep
                           if e["k2_aceita"]])
    p_conv_amostra = len([e for e in amostra_pet
                          if e["p_aceita"]])
    cobertura = {
        "K1": {"por_versao": {
                   v: {"converte_exato": p_k1[v]["converte_exato"],
                       "aceitas_total": p_k1[v]["aceitas"]}
                   for v in ("v1", "v2", "v3")},
               "pool": pool_sleep,
               "nota": "população inteira (549 fichas); "
                       "'converte' conta só as aceitas cuja "
                       "ficha está em nao_diz no esquema "
                       "explícito (as ondas de esquema rico "
                       "guardam o fato no campo rv_park)"},
        "K2": {"amostra_converte": k2_conv_amostra,
               "amostra_pool": len(amostra_sleep),
               "projecao_rotulada": (
                   round(pool_sleep * k2_conv_amostra
                         / len(amostra_sleep))
                   if amostra_sleep else None),
               "pool": pool_sleep,
               "nota": "PROJEÇÃO a partir da amostra B"},
        "P": {"amostra_converte": p_conv_amostra,
              "amostra_pool": len(amostra_pet),
              "projecao_rotulada": (
                  round(pool_pet * p_conv_amostra
                        / len(amostra_pet))
                  if amostra_pet else None),
              "pool": pool_pet,
              "nota": "PROJEÇÃO a partir da amostra B"},
    }

    def passa(p):
        return (p["precisao_pct"] is not None
                and p["precisao_pct"] >= plano["portao"]
                ["precisao_min_pct"]
                and not p.get("sem_aceitas"))

    vereditos = {
        "K1_lista_oficial": {
            "por_versao": {
                v: {"precisao": p_k1[v], "passa": passa(p_k1[v])
                    if p_k1[v]["aceitas"] else False}
                for v in ("v1", "v2", "v3")},
            "cadeia": "entrada da lista + definição do programa"},
        "K2_pagina_propria": {
            "precisao": p_k2, "passa": passa(p_k2),
            "cadeia": "frase da página + definição do programa"},
        "P_pet_literal": {
            "precisao": p_pet, "passa": passa(p_pet),
            "cadeia": "frase do marcador com guardas de contexto"},
    }
    return {"vereditos": vereditos, "cobertura": cobertura}


def rodar(buscar_fn=nucleo.buscar):
    plano = json.loads(
        (BASE / "leitor" / "plano-piloto-marcadores.json")
        .read_text(encoding="utf-8"))
    fichas = carregar_fichas()
    fichas_por_want = {s.get("want_number"): s for s in fichas}
    ocorrencias = corpus_A(fichas)
    ocorrencias_B, estacoes_B = corpus_B(plano, fichas_por_want,
                                         buscar_fn)
    ocorrencias += ocorrencias_B
    texto_lista = nucleo.texto_de(buscar_fn(mn.LISTA_URL))
    k1 = medir_K1(fichas, texto_lista)
    verificacoes = {}
    caminho_v = BASE / "leitor" / "verificacoes-piloto-marcadores.json"
    if caminho_v.exists():
        verificacoes = json.loads(caminho_v.read_text(
            encoding="utf-8"))
    conta = agregar(ocorrencias, estacoes_B, k1, plano,
                    verificacoes)
    return {
        "gerado_em": datetime.now(JST).isoformat(
            timespec="seconds"),
        "plano": "leitor/plano-piloto-marcadores.json",
        "portao": plano["portao"],
        **conta,
        "ocorrencias": ocorrencias,
        "estacoes_B": estacoes_B,
        "K1": k1,
    }


def main():
    resultado = rodar()
    (BASE / "leitor" / "relatorio-piloto-marcadores.json")\
        .write_text(json.dumps(resultado, ensure_ascii=False,
                               indent=1) + "\n", encoding="utf-8")
    for nome, v in resultado["vereditos"].items():
        if "por_versao" in v:
            for versao, vv in v["por_versao"].items():
                p = vv["precisao"]
                print(f"{nome}/{versao}: aceitas {p['aceitas']} | "
                      f"verificadas {p['verificadas']} | "
                      f"falsos {p['falsos_positivos']} | "
                      f"precisão {p['precisao_pct']} | "
                      f"PASSA: {vv['passa']}")
            continue
        p = v["precisao"]
        print(f"{nome}: aceitas {p['aceitas']} | "
              f"verificadas {p['verificadas']} | "
              f"falsos {p['falsos_positivos']} | "
              f"precisão {p['precisao_pct']} | "
              f"PASSA: {v['passa']}")
    print(f"cobertura: {json.dumps(resultado['cobertura'], ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
