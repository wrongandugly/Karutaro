#!/usr/bin/env python3
"""Testes offline do AGAINDEX Knowledge Graph
(dados/grafo.py). Rede nunca; olho nunca. Banco sintético
mínimo que replica os formatos REAIS das fontes (o mesmo
mini-banco da genealogia, estendido): 7 fatos, 4 fichas
com fato (duas com o MESMO nome gravado — "Lugar A" em
famílias diferentes), 3 perguntas (1 órfã), 3 eventos da
memória (1 sem fato correspondente). As verificações são
as da casa: vizinhos devolvem EXATAMENTE o conjunto
esperado por tipo de relação; as contagens batem com a
contagem manual; e a não-invenção — fato sem url NÃO
ganha aresta de fonte, lugares de mesmo nome NÃO se
fundem (nós distintos, contados), pergunta sem fato não
vira nó, evento sem fato não vira nó.
Rodar: python3 -m dados.teste_grafo (da raiz do repo).
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados import genealogia, grafo, qualidade  # noqa: E402
from dados.teste_genealogia import (F1, F2, F3, F4, F5, F6,  # noqa: E402
                                    Q1, Q2, banco_sintetico)

FALHAS = []

# fato da segunda ficha "Lugar A" (onda, outra família,
# outra URL): o mesmo nome gravado, outra identidade
F7 = {"fato": "Lugar A — banheiro: PODE (ver citação)",
      "categoria": "fato_estacao", "citacao": "トイレあり",
      "fonte": "site oficial da estação (a2.jp)",
      "url": "https://a2.jp/",
      "data_verificacao": "2026-12-01"}

E1 = {"data": "2026-11-28", "em": "2026-11-28T13:48:18+09:00",
      "tipo": "veredito_virou", "alvo": "Lugar A",
      "url": "https://a.jp/", "criterio": "tatuagem",
      "rotulo": "Pode tatuagem?", "antes": "nao_diz",
      "depois": "sim", "citacao": "タトゥー可",
      "fonte_arquivo": "changes.json"}
E2 = {"data": "2026-11-29", "em": "2026-11-29T10:00:00+09:00",
      "tipo": "veredito_virou", "alvo": "Lugar Inexistente",
      "url": "https://a.jp/", "criterio": "tatuagem",
      "rotulo": "Pode tatuagem?", "antes": "nao_diz",
      "depois": "sim", "citacao": "",
      "fonte_arquivo": "changes.json"}
E3 = {"data": "2026-11-30", "em": "2026-11-30T09:00:00+09:00",
      "tipo": "veredito_virou", "alvo": "Estação B",
      "url": "https://b.jp/", "criterio": "pet",
      "rotulo": "Pode cachorro (pet)?", "antes": "nao_diz",
      "depois": "nao", "citacao": "",
      "fonte_arquivo": "changes.json"}


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def _grava(raiz, rel, obj):
    p = raiz / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False),
                 encoding="utf-8")


def _acrescenta(raiz):
    """Estende o mini-banco da genealogia: +1 fato e a
    segunda ficha 'Lugar A' na onda, + os eventos."""
    linhas = [json.loads(l) for l in
              (raiz / "dados" / "dataset-v1.jsonl")
              .read_text(encoding="utf-8").splitlines()
              if l.strip()]
    linhas.append(F7)
    (raiz / "dados" / "dataset-v1.jsonl").write_text(
        "".join(json.dumps(l, ensure_ascii=False) + "\n"
                for l in linhas), encoding="utf-8")
    onda = json.loads((raiz / "diretorio" / "wave-teste.json")
                      .read_text(encoding="utf-8"))
    onda["stations"].append(
        {"name": "Lugar A", "source": "https://a2.jp/",
         "lido_em": "2026-12-01"})
    _grava(raiz, "diretorio/wave-teste.json", onda)
    _grava(raiz, "dados/memoria/eventos.json", {
        "robo": "memoria",
        "gerado_em": "2026-12-02T09:00:00+09:00",
        "total_eventos": 3, "eventos": [E1, E2, E3]})


def _rotulos(nos):
    return sorted(n["rotulo"] for n in nos)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        banco_sintetico(raiz)
        _acrescenta(raiz)
        _grava(raiz, "dados/genealogia.json",
               genealogia.montar(raiz))
        g = grafo.montar(raiz)
        r = g["resumo"]
        nos = {n["id"]: n for n in g["nos"]}

        # --- contagens: a conta bate com a contagem manual
        ok(r["nos_por_tipo"] == {
            "dataset": 3, "evento": 2, "fato": 7,
            "ficha": 4, "fonte": 5, "lugar": 4,
            "metrica": 1, "pergunta": 2}
           and r["total_nos"] == 28,
           "contagens: 28 nós (7 fatos, 5 fontes, 4 fichas, "
           "4 lugares, 3 datasets, 2 perguntas, 1 métrica, "
           "2 eventos) — a conta manual do mini-banco")
        ok(r["arestas_por_tipo"] == {
            "avaliado_por": 2, "extraido_de": 5,
            "incluido_em": 10, "medido_por": 1,
            "mudou_em": 2, "sobre": 4, "usado_em": 4}
           and r["total_arestas"] == 28,
           "contagens: 28 arestas por tipo — extraído 5 "
           "(só fato COM url), incluído 10 (7 dataset + 2 "
           "benchmark + 1 amostra), usado/sobre 4+4, "
           "avaliado 2, medido 1, mudou 2")
        ok(r["fatos_dataset_linhas"] == 7
           and r["fatos_no_grafo"] == 7
           and r["fatos_no_grafo_pct"] == 100.0
           and r["linhas_duplicadas_mesma_identidade"] == 0,
           "cobertura: 7/7 fatos do dataset no grafo "
           "(100%), nenhuma linha duplicada")

        # --- vizinhos exatos por tipo de relação ---
        f1 = grafo.id_fato(F1["fato"], F1["url"])
        blocos = grafo.vizinhos(g, "https://a.jp/")
        ok(len(blocos) == 1
           and blocos[0]["no"]["tipo"] == "fonte"
           and _rotulos(blocos[0]["grupos"]["extraido_de"]
                        ["saida"]) == [F1["fato"]],
           "vizinhos da fonte a.jp: exatamente o fato F1 "
           "em extraido_de")
        b1 = grafo.vizinhos(g, f1)[0]["grupos"]
        ok(_rotulos(b1["extraido_de"]["entrada"])
           == ["https://a.jp/"]
           and _rotulos(b1["usado_em"]["saida"])
           == ["Lugar A"]
           and _rotulos(b1["sobre"]["entrada"])
           == ["Lugar A"]
           and _rotulos(b1["incluido_em"]["saida"]) == [
               "dados/amostra-50.jsonl",
               "dados/benchmark-v1.jsonl",
               "dados/dataset-v1.jsonl"]
           and _rotulos(b1["avaliado_por"]["saida"])
           == ["Pergunta 1?"]
           and _rotulos(b1["medido_por"]["saida"])
           == ["Métrica da origem"]
           and len(b1["mudou_em"]["saida"]) == 1
           and b1["mudou_em"]["saida"][0]["tipo"]
           == "evento",
           "vizinhos de F1: fonte, ficha, lugar, os 3 "
           "datasets, a pergunta, a métrica da origem e o "
           "evento — conjunto exato por tipo")

        # --- não-invenção ---
        f6 = grafo.id_fato(F6["fato"], F6["url"])
        b6 = grafo.vizinhos(g, f6)[0]["grupos"]
        ok(set(b6) == {"incluido_em"}
           and _rotulos(b6["incluido_em"]["saida"])
           == ["dados/dataset-v1.jsonl"],
           "não-invenção: o fato sem url e sem origem só "
           "tem a aresta do dataset — NENHUMA aresta de "
           "fonte, ficha, lugar ou pergunta inventada")
        f3 = grafo.id_fato(F3["fato"], F3["url"])
        b3 = grafo.vizinhos(g, f3)[0]["grupos"]
        ok("extraido_de" not in b3
           and _rotulos(b3["avaliado_por"]["saida"])
           == ["Pergunta 2?"]
           and _rotulos(b3["incluido_em"]["saida"]) == [
               "dados/benchmark-v1.jsonl",
               "dados/dataset-v1.jsonl"],
           "não-invenção: o fato de estatística (sem url) "
           "liga na pergunta e nos datasets pelo par "
           "gravado, mas não ganha fonte")
        ok(grafo._resolver(g, "Pergunta 3?") == []
           and all(n["rotulo"] != "Pergunta 3?"
                   for n in g["nos"]),
           "não-invenção: a pergunta órfã (sem fato "
           "correspondente) NÃO vira nó")

        # --- identidade não resolvida: mesmo nome, sem fusão
        blocos_a = grafo.vizinhos(g, "Lugar A")
        ok(len(blocos_a) == 2
           and {b["no"]["id"] for b in blocos_a} == {
               "lugar:facts.json::Lugar A",
               "lugar:diretorio/wave-teste.json::Lugar A"}
           and sorted(
               _rotulos(b["grupos"]["sobre"]["saida"])[0]
               for b in blocos_a) == sorted(
                   [F1["fato"], F7["fato"]]),
           "não-fusão: 'Lugar A' resolve para DOIS nós de "
           "lugar distintos (facts.json e onda), cada um "
           "com o seu fato — nomes iguais NÃO se fundem")
        nr = r["nao_resolvidos"]
        ok(nr["por_motivo"] == {
            "evento_sem_fato": 1,
            "lugar_mesmo_nome_nao_fundido": 2,
            "pergunta_sem_fato": 1,
            "sem_url_sem_origem": 1,
            "url_sem_ficha": 1}
           and nr["total_registros"] == 6
           and nr["lugares_mesmo_nome"] == [{
               "nome": "Lugar A",
               "fichas": ["diretorio/wave-teste.json::"
                          "Lugar A",
                          "facts.json::Lugar A"]}]
           and nr["perguntas_sem_fato"] == ["Pergunta 3?"],
           "não resolvidos contados com o motivo: 2 da "
           "genealogia (sem origem/sem ficha), 2 lugares "
           "de mesmo nome não fundidos, 1 pergunta órfã, "
           "1 evento sem fato")

        # --- impacto em linguagem de grafo (delegado) ---
        res = grafo.impacto_grafo(raiz, "https://a.jp/", g)
        alc = res["alcance_grafo"]
        ok(res["fonte_no_grafo"]["rotulo"] == "https://a.jp/"
           and _rotulos(alc["fatos"]) == [F1["fato"]]
           and _rotulos(alc["fichas"]) == ["Lugar A"]
           and _rotulos(alc["perguntas"]) == ["Pergunta 1?"]
           and _rotulos(alc["lugares"]) == ["Lugar A"]
           and res["impacto"]["fatos_da_pagina"]
           == [F1["fato"]]
           and "dados.impacto" in res["delegado"],
           "impacto_grafo: a travessia da fonte alcança "
           "fato/ficha/lugar/pergunta exatos e o bloco de "
           "impacto vem DELEGADO de dados.impacto")

        # --- GRAFO.md: a janela humana ---
        md = grafo.renderizar_md(g)
        ok("AGAINDEX Knowledge Graph" in md
           and "Nós:** 28" in md
           and "Fora da v1" in md
           and "Lugar A" in md,
           "GRAFO.md: tamanho, centros e limites "
           "declarados renderizam")

        # --- painel: métricas do grafo com/sem grafo.json
        _grava(raiz, "dados/grafo.json", g)
        painel = qualidade.montar(raiz)
        mets = painel["metricas"]
        ok(mets["grafo_nos"]["valor"] == 28
           and mets["grafo_arestas"]["valor"] == 28
           and mets["grafo_fatos_pct"]["valor"] == 100.0
           and qualidade.validar_painel(painel) == [],
           "painel: métricas do grafo leem grafo.json com "
           "valor, fonte e data — portão passa")
        md_p = qualidade.renderizar_md(painel)
        ok("## AGAINDEX Knowledge Graph" in md_p
           and "Nós no AGAINDEX Knowledge Graph" in md_p,
           "painel: PAINEL.md renderiza a seção AGAINDEX "
           "Knowledge Graph com as 3 métricas")
        (raiz / "dados" / "grafo.json").unlink()
        painel2 = qualidade.montar(raiz)
        mets2 = painel2["metricas"]
        ok(mets2["grafo_nos"].get("nao_diz") is True
           and mets2["grafo_arestas"].get("nao_diz") is True
           and mets2["grafo_fatos_pct"].get("nao_diz")
           is True
           and qualidade.validar_painel(painel2) == [],
           "painel: sem grafo.json, as métricas do grafo "
           "são NÃO DIZ declarado e o portão passa")

    print()
    if FALHAS:
        print(f"{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("TODOS OS TESTES DO AGAINDEX KNOWLEDGE GRAPH "
          "PASSARAM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
