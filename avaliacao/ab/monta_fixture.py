#!/usr/bin/env python3
"""Monta a amostra do A/B e o retrato (fixture) do Places — UMA vez,
localmente (ambiente do Jarbas, NÃO roda no GitHub Actions), pelo
conector Places do ambiente (local-search + places details
--summary). Determinístico: ordem por pergunta_id (sha1 da
pergunta, a mesma regra do corretor.py).

Critério declarado:
- Política: categoria politica_local (20) + nao_diz (10), temas
  pet/pernoite/criança/tatuagem (regra de palavra-chave sobre a
  pergunta), ordem por pergunta_id; entra quem tiver ficha no
  Places (regra de casamento abaixo); quem não tiver é logado em
  nao_encontrados e o próximo da fila entra.
- Controle: categoria fato_estacao com critério em
  {horário de funcionamento, funcionamento, fechamento,
  fechamento definitivo, banho no local, onsen no local}
  (serviço/horário/presença — o que uma ficha de Places costuma
  trazer), ordem por pergunta_id, 10 com ficha.
- Casamento: 1ª consulta = nome do lugar como está no benchmark;
  2ª (se preciso) = nome-núcleo (sem prefixo RVパーク*). Escolhe o
  1º resultado cujo nome normalizado contém o núcleo; senão o 1º
  resultado (match='aproximada'); sem resultados = não encontrado.
"""
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

LOCAL_SEARCH = "/opt/hatch/bin/local-search"
PLACES = "/opt/hatch/bin/places"
from datetime import datetime, timedelta, timezone
HOJE = datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")
RAIZ = Path(__file__).resolve().parents[2]
SAIDA = Path(__file__).resolve().parent

TEMAS = [
    ("tatuagem", ("tatuagem", "タトゥー")),
    ("pet", ("cachorro", "pet", "ペット", "cao")),
    ("pernoite", ("pernoite", "dormir no carro", "車中泊")),
    ("crianca", ("crianca", "子供")),
]
CRITERIOS_CONTROLE = {
    "horário de funcionamento", "funcionamento", "fechamento",
    "fechamento definitivo", "banho no local", "onsen no local",
}
QUOTAS = {"politica_local": 20, "nao_diz": 10}
N_CONTROLE = 10


def pid(pergunta):
    return "q_" + hashlib.sha1(pergunta.encode("utf-8")).hexdigest()[:10]


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s or "")
                   if unicodedata.category(c) != "Mn")


def tema_de(pergunta):
    p = sem_acento(pergunta).casefold()
    for nome, chaves in TEMAS:
        for k in chaves:
            if sem_acento(k).casefold() in p or k in pergunta:
                return nome
    return None


def criterio_de(ref):
    resto = ref.split(" — ", 1)[1] if " — " in ref else ref
    return resto.split(":")[0].strip()


def lugar_de(ref):
    return ref.split(" — ", 1)[0].strip()


def nucleo(lugar):
    n = lugar
    for pre in ("RVパークsmart", "RVパークライト", "RVパーク"):
        if n.startswith(pre):
            n = n[len(pre):].strip()
            break
    return n


def norm_nome(s):
    s = unicodedata.normalize("NFKC", s or "")
    return re.sub(r"[\s　]+", "", s).casefold()


def busca(query):
    r = subprocess.run(
        [LOCAL_SEARCH, "--query", query, "--search-type", "known_place"],
        capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return []
    try:
        return json.loads(r.stdout).get("results", [])
    except ValueError:
        return []


def detalhes(ids):
    r = subprocess.run([PLACES, "details", *ids, "--summary"],
                       capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        raise RuntimeError(f"places details falhou: {r.stderr[:300]}")
    return json.loads(r.stdout)


def ficha_de(rec):
    d = rec.get("details", {})
    end = d.get("address", {}) or {}
    endereco = ", ".join(
        x for x in [end.get("streetaddress"), end.get("city"),
                    end.get("stateprovince"), end.get("postalcode"),
                    end.get("country")] if x)
    horarios = []
    for h in d.get("opening_hours", []) or []:
        horarios.append(
            f"{h.get('day_of_week')} {h.get('open_time')}-{h.get('close_time')}")
    rating = d.get("rating") or None
    return {
        "nome": d.get("name"),
        "endereco": endereco,
        "categorias": [c.get("display_name")
                       for c in d.get("categories", []) or []],
        "horarios": horarios,
        "status_abertura": d.get("opening_status"),
        "faixa_preco": d.get("price_level"),
        "avaliacao": ({"media": rating.get("avg_rating"),
                       "n": rating.get("num_rating")} if rating else None),
        "fechado_permanentemente": d.get("is_permanently_closed"),
        "fechado_temporariamente": d.get("is_temporarily_closed"),
    }


# Adjudicação humana dos casamentos aproximados (conferência do
# construtor sobre os pares lugar-do-benchmark x nome-no-Places):
# "confirmada" = mesmo lugar ou sub-local dele; "rejeitada" =
# lugar diferente ou incerto (vale como não encontrado). Sem
# entrada nesta tabela, casamento aproximado NÃO entra.
ADJ = {
 "Blume Messe Akita": "rejeitada",
 "☆ロマン街道しょさんべつ": "confirmada",
 "かわうち湖": "rejeitada",
 "さんさん南三陸": "rejeitada",
 "たのはた": "rejeitada",
 "みわ★ふるさと館　北斗星 （道の駅みわ）": "confirmada",
 "大胡ヴィレッジ": "rejeitada",
 "物産センター（道の駅かみこあに）": "rejeitada",
 "白沢高原温泉「望郷の湯」": "confirmada",
 "石川啄木記念館": "rejeitada",
 "芦北町立星野富弘美術館": "confirmada",
 "道の駅 森と湖の里ほろかない": "rejeitada",
 "道の駅「水紀行館」": "confirmada",
 "道の駅「石鳥谷」": "confirmada",
 "道の駅おおた": "rejeitada",
 "道の駅さんない　ウッディらんど": "confirmada",
 "道の駅そうべつ情報館アイ": "confirmada",
 "道の駅とわだ「とわだぴあ」": "rejeitada",
 "道の駅みさわ「斗南藩記念観光村」": "confirmada",
 "道の駅ゆ～さ浅虫": "confirmada",
 "さんない": "confirmada",
 "きらら２８９": "confirmada",
 "かなやま湖オートキャンプ場": "rejeitada",
 "道の駅 そうべつ情報館ｉ🍅（アイ）": "confirmada",
 "おがち": "rejeitada",
 "のだ": "rejeitada",
 "道の駅あに・マタギの里": "rejeitada",
 "道の駅東由利": "rejeitada",
 "森と湖の里ほろかない": "confirmada",
 "道の駅かづの あんとらあ": "rejeitada"
}
_cache_path = SAIDA / ".busca-cache.json"
CACHE = (json.loads(_cache_path.read_text(encoding="utf-8"))
         if _cache_path.exists() else {})


def busca_cache(query):
    if query not in CACHE:
        CACHE[query] = busca(query)
        _cache_path.write_text(json.dumps(CACHE, ensure_ascii=False),
                               encoding="utf-8")
    return CACHE[query]


def main():
    bench = [json.loads(l) for l in
             (RAIZ / "dados" / "benchmark-v1.jsonl")
             .read_text(encoding="utf-8").splitlines() if l.strip()]
    for r in bench:
        r["_pid"] = pid(r["pergunta"])

    politica = {}
    for cat in ("politica_local", "nao_diz"):
        cand = [r for r in bench if r["categoria"] == cat
                and tema_de(r["pergunta"])]
        cand.sort(key=lambda r: r["_pid"])
        politica[cat] = cand
    controle = [r for r in bench if r["categoria"] == "fato_estacao"
                and criterio_de(r["resposta_referencia"])
                in CRITERIOS_CONTROLE]
    controle.sort(key=lambda r: r["_pid"])

    selecionadas = []   # (row, grupo, tema_ou_criterio)
    nao_encontrados = []
    achados = {}        # pid -> (place_id, match, consulta)

    pendentes = []

    def tenta(row):
        lugar = lugar_de(row["resposta_referencia"])
        nuc = nucleo(lugar)
        for consulta in (lugar, nuc):
            res = busca_cache(consulta)
            if not res:
                continue
            for item in res:
                if norm_nome(nuc) and norm_nome(nuc) in norm_nome(
                        item.get("name", "")):
                    return item.get("place_id"), "nome", consulta
            # Sem casamento por nome: o 1º resultado só vale com
            # adjudicação humana registrada (conferência do
            # construtor: mesmo lugar ou sub-local dele = confirmada;
            # lugar diferente ou incerto = rejeitada = não achou).
            item = res[0]
            decisao = ADJ.get(lugar)
            if decisao == "confirmada":
                return (item.get("place_id"),
                        "aproximada_confirmada", consulta)
            if decisao == "rejeitada":
                return None, "rejeitada", consulta
            pendentes.append({"lugar": lugar,
                              "places": item.get("name")})
            return None, "pendente", consulta
        return None, None, None

    def preenche(cands, n, grupo, rotulo_fn):
        pegos = 0
        for row in cands:
            if pegos >= n:
                break
            place_id, match, consulta = tenta(row)
            if place_id is None:
                nao_encontrados.append({
                    "pergunta_id": row["_pid"],
                    "categoria": row["categoria"], "grupo": grupo,
                    "lugar": lugar_de(row["resposta_referencia"]),
                    "motivo": (match or "sem resultado no Places")})
                print(f"  NÃO ACHOU ({match}): "
                      f"{lugar_de(row['resposta_referencia'])}",
                      flush=True)
                continue
            achados[row["_pid"]] = (place_id, match, consulta)
            selecionadas.append((row, grupo, rotulo_fn(row)))
            pegos += 1
            print(f"  ok ({pegos}/{n}) {grupo}: "
                  f"{lugar_de(row['resposta_referencia'])} [{match}]",
                  flush=True)
        return pegos

    print("== política: politica_local ==")
    preenche(politica["politica_local"], QUOTAS["politica_local"],
             "politica", lambda r: tema_de(r["pergunta"]))
    print("== política: nao_diz ==")
    preenche(politica["nao_diz"], QUOTAS["nao_diz"],
             "politica", lambda r: tema_de(r["pergunta"]))
    print("== controle: fato_estacao ==")
    preenche(controle, N_CONTROLE, "controle",
             lambda r: criterio_de(r["resposta_referencia"]))

    ids = sorted({v[0] for v in achados.values()})
    print(f"buscando detalhes de {len(ids)} lugares...")
    det = {}
    for i in range(0, len(ids), 10):
        lote = ids[i:i + 10]
        det.update(detalhes(lote))
    fichas = {}
    for row, grupo, rot in selecionadas:
        place_id, match, consulta = achados[row["_pid"]]
        rec = det.get(place_id)
        if rec is None:
            nao_encontrados.append({
                "pergunta_id": row["_pid"], "categoria": row["categoria"],
                "grupo": grupo,
                "lugar": lugar_de(row["resposta_referencia"]),
                "motivo": "details sem registro"})
            continue
        f = ficha_de(rec)
        f["place_id"] = place_id
        f["match"] = match
        f["consulta"] = consulta
        fichas[row["_pid"]] = f

    amostra = {
        "experimento": "A/B contexto Places x Againdex (condição falseável nº 2)",
        "gerado_em": HOJE,
        "criterio": (
            "Benchmark Japan Ground Truth v1. Política: politica_local "
            "(20) + nao_diz (10), temas pet/pernoite/criança/tatuagem "
            "por palavra-chave na pergunta, ordem por pergunta_id "
            "(sha1). Controle: fato_estacao (10) com critério em "
            "{horário de funcionamento, funcionamento, fechamento, "
            "fechamento definitivo, banho no local, onsen no local}, "
            "ordem por pergunta_id. Nos dois grupos, entra quem tem "
            "ficha no Places (casamento por nome-núcleo; senão 1º "
            "resultado, marcado 'aproximada'); não encontrados são "
            "listados e substituídos pelo próximo da fila."),
        "perguntas": [{
            "pergunta_id": r["_pid"], "categoria": r["categoria"],
            "grupo": grupo, "rotulo": rot,
            "lugar": lugar_de(r["resposta_referencia"]),
            "pergunta": r["pergunta"],
            "resposta_referencia": r["resposta_referencia"],
            "citacao": r.get("citacao", ""), "fonte": r.get("fonte", ""),
            "url": r.get("url", ""),
            "data_verificacao": r.get("data_verificacao", ""),
        } for r, grupo, rot in selecionadas if r["_pid"] in fichas],
        "nao_encontrados": nao_encontrados,
    }
    fixture = {
        "fonte": "conector Places do ambiente (local-search + places "
                 "details --summary)",
        "buscado_em": HOJE,
        "nota": ("Conteúdo do Places NÃO é republicável: este fixture "
                 "é insumo interno do experimento. Os resultados "
                 "publicados são só placares. APAGAR este arquivo após "
                 "a análise (ver avaliacao/ab/README.md)."),
        "fichas": fichas,
    }
    (SAIDA / "fixture-places.json").write_text(
        json.dumps(fixture, ensure_ascii=False, indent=1), encoding="utf-8")
    (SAIDA / "amostra.json").write_text(
        json.dumps(amostra, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"amostra final: {len(amostra['perguntas'])} perguntas; "
          f"não encontrados: {len(nao_encontrados)}")
    vistos = set()
    for p in pendentes:
        if p["lugar"] not in vistos:
            vistos.add(p["lugar"])
            print(f"PENDENTE ADJUDICAÇÃO: {p['lugar']} -> {p['places']}")


if __name__ == "__main__":
    sys.exit(main())
