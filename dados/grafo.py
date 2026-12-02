#!/usr/bin/env python3
"""AGAINDEX KNOWLEDGE GRAPH — Peça 9 do braço de dados.

O grafo de conhecimento da Againdex: em vez de registros
separados, ENTIDADES ligadas — lugares, fontes, fatos,
fichas, conjuntos, perguntas, métricas e eventos — para
que uma alteração numa entidade possa ser rastreada pela
rede inteira (pesquisa, comparação e consulta por IA).

O grafo é uma CAMADA DERIVADA, regenerada a cada corrida
sobre a genealogia (peça 7) + a memória (peça 8) + o
dataset: a verdade continua nas fichas e no dataset; o
grafo é o mapa, nunca um segundo banco editado à mão.
Ele NÃO edita fato, ficha ou os índices de origem — só lê
e exporta:
  - dados/grafo.json — {nos, arestas, resumo, centros};
  - dados/GRAFO.md — o resumo legível: tamanhos, os
    maiores centros (fontes e lugares mais conectados) e
    os limites declarados. É a primeira janela humana
    do grafo.

IDENTIDADE DE ENTIDADE — só pelas chaves gravadas que a
genealogia já usa:
  - fato: o par (fato, url) da linha do dataset (é a
    chave que a genealogia usa; o id do nó é um hash
    curto determinístico desse par);
  - fonte: a URL exata gravada na linha;
  - ficha: o id que a genealogia atribui (facts.json::
    <nome>, diretorio/<onda>::<nome>, caminho da ficha
    da análise);
  - lugar: a ficha que a genealogia resolveu — um lugar
    por ficha que reivindica fato. Dois registros com o
    MESMO nome gravado em fichas diferentes NÃO se
    fundem (fundir seria palpite de identidade): viram
    nós de lugar distintos, contados como não resolvidos
    com o motivo — a identidade geográfica completa é
    do robô geográfico, fora da v1;
  - pergunta: o texto da pergunta (a chave que o gerador
    e a genealogia usam); a amostra é subconjunto do
    benchmark, então a pergunta é um nó só;
  - métrica: a chave do painel; evento: os campos
    gravados do evento da memória (em+tipo+url+critério
    +alvo).

ARESTA SÓ COM REGISTRO (a regra de ouro da genealogia,
herdada sem afrouxar): aresta sem campo gravado NÃO
existe. Nada de aresta por semelhança de nome,
proximidade ou inferência:
  - fonte → fato (extraido_de): o campo url da linha;
  - fato → ficha (usado_em): a reivindicação da
    genealogia (url + nome, ou a reconstrução exata);
  - fato → dataset (incluido_em): a linha está no
    dataset; benchmark/amostra quando uma pergunta
    daqueles conjuntos liga no fato pelo par
    (resposta_referencia, url);
  - fato → pergunta (avaliado_por): o mesmo par;
  - fato → métrica (medido_por): quando a genealogia
    ligou a métrica à página do fato E o fonte_arquivo
    da métrica é um arquivo-origem daquele fato;
  - fato → evento (mudou_em): o evento da memória com
    url igual à do fato E alvo igual ao nome gravado
    no prefixo do fato ("<nome> — ...") — igualdade de
    campo, a mesma granularidade que o impacto usa;
  - lugar → fato (sobre): a ficha do lugar reivindica
    o fato.
Fato sem url NÃO ganha aresta de fonte; pergunta sem
fato NÃO vira nó (contada como não resolvida); ficha
sem fato no dataset NÃO vira nó (contada, como na
genealogia); evento sem fato ligado NÃO vira nó
(contado); métrica que a genealogia não ligou a fato
nenhum NÃO vira nó (as agregadas do braço aparecem no
relatório de impacto como "a reconstruir", não aqui).

Consultas (funções + CLI):
  - vizinhos(entidade): tudo que se conecta a um nó —
    por id do nó, por URL de fonte ou por nome de lugar
    resolvido — agrupado por tipo de relação e direção;
  - impacto_grafo(url): o impacto de uma fonte em
    linguagem de grafo (a travessia a partir do nó da
    fonte) + o bloco do relatório de impacto, DELEGADO
    a dados.impacto (que já resolve os sinais e as 5
    perguntas — aqui não se duplica aquela lógica).

Zero chamada de IA/olho: código determinístico puro.
Rodar: python3 -m dados.grafo (da raiz do repo, depois
de genealogia + memória). Consultar:
python3 -m dados.grafo vizinhos <id|URL|nome do lugar>
python3 -m dados.grafo impacto <URL-fonte>
"""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dados import genealogia, impacto
from dados.nomes import nome_lixo

JST = timezone(timedelta(hours=9))

DATASET = "dados/dataset-v1.jsonl"
BENCHMARK = "dados/benchmark-v1.jsonl"
AMOSTRA = "dados/amostra-50.jsonl"

MOTIVOS = {
    "lugar_mesmo_nome_nao_fundido": (
        "nós de lugar com o mesmo nome gravado vindos de "
        "fichas distintas (famílias diferentes): NÃO "
        "fundidos na v1 — fundir seria palpite de "
        "identidade; a identidade geográfica completa é "
        "do robô geográfico"),
    "pergunta_sem_fato": (
        "pergunta cujo par (resposta_referencia, url) não "
        "casa com nenhum fato do dataset — não vira nó, "
        "como a genealogia já contava"),
    "evento_sem_fato": (
        "evento da memória cuja (url + alvo) não casa com "
        "nenhum fato do dataset — não vira nó"),
}


# ---------- leitura tolerante ----------

def _ler_json(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _ler_jsonl(caminho):
    try:
        return [json.loads(l) for l in
                Path(caminho).read_text(
                    encoding="utf-8").splitlines() if l.strip()]
    except (OSError, ValueError):
        return None


# ---------- identidade (chaves gravadas, nunca palpite) --

def _hash(*partes):
    h = hashlib.sha256(
        "\x00".join(partes).encode("utf-8")).hexdigest()
    return h[:16]


def id_fato(fato, url):
    """A identidade do fato é o par (fato, url) — a chave
    que a genealogia usa; o id do nó é o hash curto dela."""
    return f"fato:{_hash(fato, url or '')}"


def id_pergunta(texto):
    return f"pergunta:{_hash(texto)}"


def id_evento(ev):
    return "evento:" + _hash(ev.get("em") or "",
                             ev.get("tipo") or "",
                             ev.get("url") or "",
                             ev.get("criterio") or "",
                             ev.get("alvo") or "")


def _prefixo(fato_texto):
    """O nome gravado no prefixo do fato ("<nome> — ..."):
    é como o empacotador grava o lugar na própria linha."""
    return (fato_texto or "").split(" — ")[0].strip()


# ---------- origens por fato (as reivindicações da genealogia)

def _origens_por_fato(linhas, fontes):
    """Reaproveita as tabelas de reivindicação da
    genealogia (dados.genealogia._reivindicacoes) — a
    MESMA regra de campo gravado, sem reimplementar a
    regra: devolve (origens, fichas_todas, nome_por_ficha)
    com origens[(fato, url)] = {"fichas": [...],
    "arquivos": [...]}."""
    prefixos, exatos, fichas_todas = \
        genealogia._reivindicacoes(fontes)
    por_url_prefixo = {}
    for url, prefixo, fid, _arquivo in prefixos:
        por_url_prefixo.setdefault(url, []).append(
            (prefixo, fid))
    nome_por_ficha = {}
    for _url, prefixo, fid, _arquivo in prefixos:
        nome_por_ficha.setdefault(
            fid, prefixo[:-len(" — ")] if prefixo.endswith(
                " — ") else prefixo)
    for rel, d in fontes.get("analise") or []:
        if rel in nome_por_ficha:
            continue
        ota = d.get("ota") or {}
        for k in ("jalan", "rakuten"):
            n = ((ota.get(k) or {}).get("nome") or "").strip()
            if n and not nome_lixo(n):
                nome_por_ficha[rel] = n
                break
    origens = {}
    for l in linhas:
        fato = l["fato"]
        url = l.get("url") or ""
        chave = (fato, url)
        if chave in origens:
            continue
        o = set(exatos.get(fato) or ())
        if url:
            for prefixo, fid in por_url_prefixo.get(url, []):
                if fato.startswith(prefixo):
                    o.add(f"ficha:{fid}")
        origens[chave] = {
            "fichas": sorted(x[len("ficha:"):] for x in o
                             if x.startswith("ficha:")),
            "arquivos": sorted(x[len("arquivo:"):] for x in o
                               if x.startswith("arquivo:"))}
    return origens, fichas_todas, nome_por_ficha


# ---------- montagem ----------

def montar(raiz):
    """Monta o AGAINDEX Knowledge Graph do banco sob
    `raiz` (camada derivada: genealogia + memória +
    dataset, sem editar nada)."""
    raiz = Path(raiz)
    linhas = _ler_jsonl(raiz / DATASET)
    if linhas is None:
        raise ValueError("dados/dataset-v1.jsonl ilegível")
    gen = _ler_json(raiz / "dados" / "genealogia.json")
    if gen is None:
        raise ValueError(
            "dados/genealogia.json não encontrado — rode "
            "dados.genealogia antes do grafo")
    perguntas_b = _ler_jsonl(raiz / BENCHMARK) or []
    perguntas_a = _ler_jsonl(raiz / AMOSTRA) or []
    painel = _ler_json(raiz / "dados" / "painel-qualidade.json")
    mem_e = _ler_json(raiz / "dados" / "memoria" / "eventos.json")
    eventos = (mem_e or {}).get("eventos") or []
    fontes, _lidas = genealogia._carregar_fontes(raiz)
    origens, fichas_todas, nome_por_ficha = \
        _origens_por_fato(linhas, fontes)
    gen_indice = gen.get("indice") or {}
    gen_cob = gen.get("cobertura") or {}

    nos = {}
    arestas = set()

    def no(id_, tipo, rotulo, origem_arquivo):
        if id_ not in nos:
            nos[id_] = {"id": id_, "tipo": tipo,
                        "rotulo": rotulo,
                        "origem_arquivo": origem_arquivo}
        return id_

    def aresta(de, para, tipo):
        arestas.add((de, para, tipo))

    # --- fatos (identidade distinta; linha duplicada conta)
    identidades = {}
    for l in linhas:
        identidades.setdefault(
            (l["fato"], l.get("url") or ""), l)
    duplicadas = len(linhas) - len(identidades)
    for (fato, url) in identidades:
        no(id_fato(fato, url), "fato", fato, DATASET)
        aresta(id_fato(fato, url),
               no(DATASET, "dataset", DATASET, DATASET),
               "incluido_em")
        if url:
            aresta(no(url, "fonte", url, DATASET),
                   id_fato(fato, url), "extraido_de")

    # --- perguntas (benchmark + amostra; órfã não vira nó)
    conjuntos_da_pergunta = {}
    for conjunto, perguntas in (("benchmark", perguntas_b),
                                ("amostra", perguntas_a)):
        for q in perguntas:
            conjuntos_da_pergunta.setdefault(
                q.get("pergunta"), set()).add(conjunto)
    perguntas_orfas = []
    for conjunto, perguntas in (("benchmark", perguntas_b),
                                ("amostra", perguntas_a)):
        arq = BENCHMARK if conjunto == "benchmark" else AMOSTRA
        for q in perguntas:
            chave = (q.get("resposta_referencia"),
                     q.get("url") or "")
            if chave not in identidades:
                if q.get("pergunta") not in perguntas_orfas:
                    perguntas_orfas.append(q.get("pergunta"))
                continue
            f_id = id_fato(*chave)
            p_id = no(
                id_pergunta(q.get("pergunta")), "pergunta",
                q.get("pergunta"),
                BENCHMARK if "benchmark" in
                conjuntos_da_pergunta[q.get("pergunta")]
                else AMOSTRA)
            aresta(f_id, p_id, "avaliado_por")
            aresta(f_id, no(arq, "dataset", arq, arq),
                   "incluido_em")

    # --- fichas e lugares (só ficha que reivindica fato)
    fichas_com_fato = sorted({
        fid for o in origens.values() for fid in o["fichas"]})
    for fid in fichas_com_fato:
        arquivo = fichas_todas.get(fid, "")
        nome = nome_por_ficha.get(fid) or fid
        no(fid, "ficha", nome, arquivo)
        no(f"lugar:{fid}", "lugar", nome, arquivo)
    for (fato, url), o in origens.items():
        f_id = id_fato(fato, url)
        for fid in o["fichas"]:
            aresta(f_id, fid, "usado_em")
            aresta(f"lugar:{fid}", f_id, "sobre")

    # --- métricas (só a que a genealogia ligou a um fato)
    metricas_painel = ((painel or {}).get("metricas") or {})
    por_rotulo = {}
    for chave_m, m in metricas_painel.items():
        if isinstance(m, dict) and m.get("rotulo"):
            por_rotulo[m["rotulo"]] = (
                chave_m, m.get("fonte_arquivo"))
    metricas_ligadas = set()
    for (fato, url), o in origens.items():
        if not url:
            continue
        entrada = gen_indice.get(url) or {}
        arquivos_do_fato = set(o["arquivos"]) | {
            fichas_todas[f] for f in o["fichas"]
            if f in fichas_todas}
        for rotulo in entrada.get("metricas_painel") or []:
            lig = por_rotulo.get(rotulo)
            if lig and lig[1] in arquivos_do_fato:
                chave_m, _fonte_m = lig
                m_id = no(f"metrica:{chave_m}", "metrica",
                          rotulo,
                          "dados/painel-qualidade.json")
                aresta(id_fato(fato, url), m_id, "medido_por")
                metricas_ligadas.add(chave_m)

    # --- eventos (só o que casa com fato por url + alvo)
    eventos_ligados = 0
    for ev in eventos:
        alvo = (ev.get("alvo") or "").strip()
        url_ev = ev.get("url") or ""
        if not alvo or not url_ev:
            continue
        alvos = [id_fato(f, u) for (f, u) in identidades
                 if u == url_ev and _prefixo(f) == alvo]
        if not alvos:
            continue
        e_id = no(id_evento(ev), "evento",
                  f"{ev.get('tipo')} — {alvo} "
                  f"({ev.get('criterio')}) em "
                  f"{ev.get('data')}",
                  ev.get("fonte_arquivo")
                  or "dados/memoria/eventos.json")
        eventos_ligados += 1
        for f_id in alvos:
            aresta(f_id, e_id, "mudou_em")

    # --- não resolvidos: contados com o motivo, nunca
    # fundidos nem ligados por palpite ---
    nomes_lugar = defaultdict(list)
    for fid in fichas_com_fato:
        nomes_lugar[nome_por_ficha.get(fid) or fid].append(fid)
    grupos_mesmo_nome = [
        {"nome": nome, "fichas": sorted(fids)}
        for nome, fids in sorted(nomes_lugar.items())
        if len(fids) > 1]
    n_lugares_envolvidos = sum(len(g["fichas"])
                               for g in grupos_mesmo_nome)
    sem_ligacao = gen.get("sem_ligacao") or []
    por_motivo = Counter(s.get("motivo") for s in sem_ligacao)
    if n_lugares_envolvidos:
        por_motivo["lugar_mesmo_nome_nao_fundido"] = \
            n_lugares_envolvidos
    if perguntas_orfas:
        por_motivo["pergunta_sem_fato"] = len(perguntas_orfas)
    eventos_sem_fato = len(eventos) - eventos_ligados
    if eventos_sem_fato:
        por_motivo["evento_sem_fato"] = eventos_sem_fato

    # --- centros (maiores hubs por grau gravado) ---
    grau_fonte = Counter()
    grau_lugar = Counter()
    for de, para, tipo in arestas:
        if tipo == "extraido_de":
            grau_fonte[de] += 1
        elif tipo == "sobre":
            grau_lugar[de] += 1
    centros = {
        "fontes": [{"url": nos[i]["rotulo"], "fatos": n}
                   for i, n in grau_fonte.most_common(10)],
        "lugares": [{"lugar": nos[i]["rotulo"],
                     "ficha": i[len("lugar:"):], "fatos": n}
                    for i, n in grau_lugar.most_common(10)]}

    nos_lista = sorted(nos.values(),
                       key=lambda n: (n["tipo"], n["id"]))
    arestas_lista = [
        {"de": de, "para": para, "tipo": tipo}
        for de, para, tipo in sorted(
            arestas, key=lambda a: (a[2], a[0], a[1]))]
    total_fatos = len(identidades)
    resumo = {
        "total_nos": len(nos_lista),
        "total_arestas": len(arestas_lista),
        "nos_por_tipo": dict(sorted(Counter(
            n["tipo"] for n in nos_lista).items())),
        "arestas_por_tipo": dict(sorted(Counter(
            a["tipo"] for a in arestas_lista).items())),
        "fatos_dataset_linhas": len(linhas),
        "fatos_distintos": total_fatos,
        "fatos_no_grafo": total_fatos,
        "linhas_duplicadas_mesma_identidade": duplicadas,
        "fatos_no_grafo_pct": (
            round(100.0 * total_fatos / len(linhas), 1)
            if linhas else None),
        "fichas_com_fato": len(fichas_com_fato),
        "fichas_lidas_sem_fato_no_dataset":
            gen_cob.get("fichas_lidas_sem_fato_no_dataset"),
        "metricas_ligadas_a_fatos": len(metricas_ligadas),
        "eventos_lidos": len(eventos),
        "eventos_ligados": eventos_ligados,
        "nao_resolvidos": {
            "total_registros": sum(por_motivo.values()),
            "por_motivo": dict(sorted(por_motivo.items())),
            "lugares_mesmo_nome": grupos_mesmo_nome,
            "perguntas_sem_fato": perguntas_orfas},
    }
    return {
        "robo": "grafo",
        "nome": "AGAINDEX Knowledge Graph",
        "versao": "1",
        "gerado_em": datetime.now(JST).isoformat(
            timespec="seconds"),
        "regra": (
            "Camada DERIVADA sobre genealogia + memória + "
            "dataset — a verdade continua nas fichas e no "
            "dataset; o grafo é o mapa, regenerado, nunca "
            "editado à mão. Identidade só por chave gravada "
            "(fato = par (fato, url); fonte = URL exata; "
            "ficha/lugar = o id que a genealogia resolveu; "
            "pergunta = o texto). Aresta só com registro: "
            "nada de ligar ou fundir por semelhança de nome, "
            "proximidade ou inferência — o que não casa por "
            "campo gravado fica fora da aresta e contado em "
            "nao_resolvidos, com o motivo."),
        "fontes_lidas": [
            {"arquivo": DATASET, "itens": len(linhas)},
            {"arquivo": BENCHMARK, "itens": len(perguntas_b)},
            {"arquivo": AMOSTRA, "itens": len(perguntas_a)},
            {"arquivo": "dados/genealogia.json",
             "itens": len(gen_indice)},
            {"arquivo": "dados/painel-qualidade.json",
             "itens": len(metricas_painel)},
            {"arquivo": "dados/memoria/eventos.json",
             "itens": len(eventos)}],
        "motivos_nao_resolvidos": MOTIVOS,
        "resumo": resumo,
        "centros": centros,
        "nos": nos_lista,
        "arestas": arestas_lista,
    }


# ---------- consultas ----------

def _adjacencia(grafo):
    nos = {n["id"]: n for n in grafo["nos"]}
    adj = defaultdict(list)
    for a in grafo["arestas"]:
        adj[a["de"]].append(("saida", a["tipo"], a["para"]))
        adj[a["para"]].append(("entrada", a["tipo"], a["de"]))
    return nos, adj


def _resolver(grafo, entidade):
    """Resolve a entidade consultada: id exato do nó,
    URL de fonte, nome de lugar, ou o texto exato de um
    fato/pergunta. Devolve a lista de nós candidatos
    (mais de um quando lugares distintos têm o mesmo
    nome gravado — declarados, nunca fundidos)."""
    nos, _adj = _adjacencia(grafo)
    if entidade in nos:
        return [nos[entidade]]
    achados = [n for n in grafo["nos"]
               if n["tipo"] == "fonte"
               and n["rotulo"] == entidade]
    if achados:
        return achados
    achados = [n for n in grafo["nos"]
               if n["tipo"] == "lugar"
               and n["rotulo"] == entidade]
    if achados:
        return achados
    return [n for n in grafo["nos"]
            if n["rotulo"] == entidade]


def vizinhos(grafo, entidade):
    """Tudo que se conecta à entidade, agrupado por tipo
    de relação e direção. Devolve uma lista de blocos
    (um por nó resolvido — nome de lugar repetido em
    fichas distintas devolve um bloco por nó)."""
    nos, adj = _adjacencia(grafo)
    blocos = []
    for alvo in _resolver(grafo, entidade):
        grupos = {}
        for direcao, tipo, outro in adj.get(alvo["id"], []):
            g = grupos.setdefault(
                tipo, {"saida": [], "entrada": []})
            g[direcao].append(nos[outro])
        for g in grupos.values():
            g["saida"].sort(key=lambda n: n["id"])
            g["entrada"].sort(key=lambda n: n["id"])
        blocos.append({"no": alvo, "grupos": grupos})
    return blocos


def impacto_grafo(raiz, url, grafo=None):
    """O impacto de uma fonte em linguagem de grafo: a
    travessia a partir do nó da fonte (fatos extraídos e
    tudo que deles se alcança) + o bloco do relatório de
    impacto DELEGADO a dados.impacto (sinais gravados e
    as 5 perguntas — lógica dele, não duplicada aqui)."""
    raiz = Path(raiz)
    if grafo is None:
        grafo = montar(raiz)
    rel = impacto.montar(raiz, urls_argumento=[url])
    bloco = next((b for b in rel["impactos"]
                  if b["url"] == url), None)
    nos, adj = _adjacencia(grafo)
    alcance = {"fatos": [], "fichas": [], "datasets": [],
               "perguntas": [], "metricas": [],
               "eventos": [], "lugares": []}
    fonte = next((n for n in grafo["nos"]
                  if n["tipo"] == "fonte"
                  and n["rotulo"] == url), None)
    if fonte is not None:
        fatos = sorted(
            outro for direcao, tipo, outro
            in adj.get(fonte["id"], [])
            if tipo == "extraido_de" and direcao == "saida")
        alcance["fatos"] = [nos[i] for i in fatos]
        vistos = defaultdict(set)
        for f_id in fatos:
            for direcao, tipo, outro in adj.get(f_id, []):
                if direcao == "saida" and tipo == "usado_em":
                    vistos["fichas"].add(outro)
                elif direcao == "saida" and \
                        tipo == "incluido_em":
                    vistos["datasets"].add(outro)
                elif direcao == "saida" and \
                        tipo == "avaliado_por":
                    vistos["perguntas"].add(outro)
                elif direcao == "saida" and \
                        tipo == "medido_por":
                    vistos["metricas"].add(outro)
                elif direcao == "saida" and \
                        tipo == "mudou_em":
                    vistos["eventos"].add(outro)
                elif direcao == "entrada" and tipo == "sobre":
                    vistos["lugares"].add(outro)
        for campo, ids in vistos.items():
            alcance[campo] = [nos[i] for i in sorted(ids)]
    return {
        "url": url,
        "fonte_no_grafo": fonte,
        "alcance_grafo": alcance,
        "impacto": bloco,
        "delegado": (
            "o bloco 'impacto' é de dados.impacto "
            "(sinais gravados + índice de genealogia) — "
            "delegado, não duplicado; 'alcance_grafo' é a "
            "travessia deste grafo a partir do nó da "
            "fonte."),
    }


# ---------- GRAFO.md (a janela humana) ----------

def renderizar_md(grafo):
    r = grafo["resumo"]
    nr = r["nao_resolvidos"]
    out = ["# AGAINDEX Knowledge Graph — a janela humana",
           "",
           f"Gerado em {grafo['gerado_em']} por "
           "dados/grafo.py. Camada DERIVADA sobre a "
           "genealogia + a memória + o dataset: a verdade "
           "continua nas fichas e no dataset — o grafo é "
           "o mapa das entidades e das relações gravadas "
           "entre elas, regenerado a cada corrida, nunca "
           "editado à mão.",
           "",
           "## Tamanho",
           "",
           f"- **Nós:** {r['total_nos']} — " + "; ".join(
               f"{t}: {n}" for t, n in
               r["nos_por_tipo"].items()),
           f"- **Arestas:** {r['total_arestas']} — " + "; ".join(
               f"{t}: {n}" for t, n in
               r["arestas_por_tipo"].items()),
           f"- **Fatos do dataset no grafo:** "
           f"{r['fatos_no_grafo']} de "
           f"{r['fatos_dataset_linhas']} linhas "
           f"({r['fatos_no_grafo_pct']}%) — identidades "
           f"distintas (fato, url); "
           f"{r['linhas_duplicadas_mesma_identidade']} "
           "linha(s) duplicada(s) da mesma identidade, "
           "contadas, viram um nó só.",
           "",
           "## Maiores centros — fontes (fatos extraídos)",
           ""]
    for c in grafo["centros"]["fontes"]:
        out.append(f"- {c['fatos']} fatos — {c['url']}")
    out += ["", "## Maiores centros — lugares (fatos sobre)",
            ""]
    for c in grafo["centros"]["lugares"]:
        out.append(f"- {c['fatos']} fatos — {c['lugar']} "
                   f"({c['ficha']})")
    out += ["", "## Cobertura e limites declarados", "",
            f"- **Não resolvidos:** {nr['total_registros']} "
            "registro(s) — " + "; ".join(
                f"{m}: {n}" for m, n in
                nr["por_motivo"].items()) + ". Nada foi "
            "fundido ou ligado por palpite: identidade "
            "não resolvida vira nó separado e conta, com "
            "o motivo.",
            f"- **Fichas lidas sem fato no dataset:** "
            f"{r['fichas_lidas_sem_fato_no_dataset']} — "
            "não viram nó (contadas na genealogia).",
            f"- **Métricas ligadas a fatos:** "
            f"{r['metricas_ligadas_a_fatos']} — métrica "
            "só vira nó/aresta quando a genealogia a liga "
            "a uma página por campo gravado; as métricas "
            "agregadas do braço aparecem no relatório de "
            "impacto como 'a reconstruir', não como aresta.",
            f"- **Eventos ligados a fatos:** "
            f"{r['eventos_ligados']} de "
            f"{r['eventos_lidos']} — evento casa com o "
            "fato por (url + nome gravado no prefixo); o "
            "resto é memória sem fato correspondente no "
            "dataset de hoje.",
            "- **Fora da v1 (declarado, não fingido):** "
            "identidade geográfica completa (o mesmo lugar "
            "em famílias diferentes continua como nós "
            "distintos), distâncias e arestas entre "
            "lugares — é o robô geográfico, peça futura.",
            "",
            "## Como consultar",
            "",
            "`python3 -m dados.grafo vizinhos <id do nó | "
            "URL da fonte | nome do lugar>` — tudo que se "
            "conecta à entidade, por tipo de relação.",
            "",
            "`python3 -m dados.grafo impacto <URL-fonte>` "
            "— o impacto da fonte em linguagem de grafo + "
            "o relatório de impacto da genealogia.",
            ""]
    return "\n".join(out)


# ---------- CLI ----------

def _imprime_vizinhos(blocos):
    if not blocos:
        print("GRAFO: entidade não encontrada no grafo "
              "(nem por id, nem por URL de fonte, nem por "
              "nome de lugar/fato/pergunta gravado).")
        return
    for b in blocos:
        n = b["no"]
        print(f"{n['tipo']}: {n['rotulo']}  [{n['id']}]")
        for tipo, g in sorted(b["grupos"].items()):
            for direcao in ("saida", "entrada"):
                for outro in g[direcao]:
                    seta = "→" if direcao == "saida" else "←"
                    print(f"  {tipo} {seta} {outro['tipo']}: "
                          f"{outro['rotulo']}")


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="AGAINDEX Knowledge Graph (camada "
                    "derivada)")
    sub = ap.add_subparsers(dest="cmd")
    p_v = sub.add_parser("vizinhos")
    p_v.add_argument("entidade")
    p_i = sub.add_parser("impacto")
    p_i.add_argument("url")
    args = ap.parse_args(argv)
    base = Path(__file__).resolve().parent
    raiz = base.parent
    try:
        if args.cmd == "vizinhos":
            _imprime_vizinhos(vizinhos(montar(raiz),
                                       args.entidade))
            return 0
        if args.cmd == "impacto":
            res = impacto_grafo(raiz, args.url)
            print(json.dumps(res, ensure_ascii=False,
                             indent=1))
            return 0
        grafo = montar(raiz)
    except (OSError, ValueError) as e:
        print(f"GRAFO: entrada ilegível: {e}")
        return 1
    (base / "grafo.json").write_text(
        json.dumps(grafo, ensure_ascii=False, indent=1),
        encoding="utf-8")
    (base / "GRAFO.md").write_text(
        renderizar_md(grafo), encoding="utf-8")
    r = grafo["resumo"]
    print(f"GRAFO OK: {r['total_nos']} nós "
          f"{r['nos_por_tipo']} · {r['total_arestas']} "
          f"arestas {r['arestas_por_tipo']} · fatos no "
          f"grafo {r['fatos_no_grafo']}/"
          f"{r['fatos_dataset_linhas']} "
          f"({r['fatos_no_grafo_pct']}%) · não resolvidos "
          f"{r['nao_resolvidos']['total_registros']} "
          f"{r['nao_resolvidos']['por_motivo']} — "
          "grafo.json + GRAFO.md gravados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
