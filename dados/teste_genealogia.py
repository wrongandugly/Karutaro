#!/usr/bin/env python3
"""Testes offline do robô de genealogia (dados/genealogia.py)
e da análise de impacto (dados/impacto.py). Rede nunca; olho
nunca. Banco sintético mínimo que replica os formatos REAIS
das fontes (facts.json, onda do diretório, ficha da análise,
precos-varejo, benchmark/amostra, painel, validade, livro do
vigia), incluindo os casos de honestidade: fato sem origem
por campo gravado NÃO ganha ligação (contado com o motivo),
pergunta sem fato correspondente NÃO entra em impacto
nenhum, e sem sinal de mudança o relatório de impacto sai
vazio com a declaração.
Rodar: python3 -m dados.teste_genealogia (da raiz do repo).
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados import genealogia, impacto, qualidade  # noqa: E402

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def _grava(raiz, rel, obj):
    p = raiz / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(obj, str):
        p.write_text(obj, encoding="utf-8")
    else:
        p.write_text(json.dumps(obj, ensure_ascii=False),
                     encoding="utf-8")


def _grava_jsonl(raiz, rel, linhas):
    _grava(raiz, rel, "".join(
        json.dumps(l, ensure_ascii=False) + "\n" for l in linhas))


# --- o mini-grafo: 6 fatos, 3 fichas com fato, 1 ficha sem
# fato, 2 arquivos de estatística, 3 perguntas (1 órfã) ---
F1 = {"fato": "Lugar A — tatuagem: PODE (ver citação)",
      "categoria": "politica_local", "citacao": "タトゥー可",
      "fonte": "site oficial (a.jp)", "url": "https://a.jp/",
      "data_verificacao": "2026-12-01"}
F2 = {"fato": "Estação B — cachorro (pet): "
              "a fonte oficial não diz",
      "categoria": "nao_diz", "citacao": "",
      "fonte": "site oficial da estação (b.jp)",
      "url": "https://b.jp/", "data_verificacao": "2026-12-01"}
F3 = {"fato": "Cidade C — preço de arroz 5kg (kg) em "
              "outubro de 2026: ¥2,700",
      "categoria": "preco_datado", "citacao": "",
      "fonte": "e-Stat", "url": "",
      "data_verificacao": "2026-11-05"}
F4 = {"fato": "Hotel D — preço de hospedagem (mínimo por "
              "pessoa) em novembro de 2026: ¥6,800",
      "categoria": "preco_datado", "citacao": "",
      "fonte": "Jalan",
      "url": "https://www.jalan.net/ranking/x.html",
      "data_verificacao": "2026-11-20"}
F5 = {"fato": "Lugar Z — tatuagem: PODE (ver citação)",
      "categoria": "politica_local", "citacao": "x",
      "fonte": "site oficial (z.jp)", "url": "https://z.jp/",
      "data_verificacao": "2026-12-01"}
F6 = {"fato": "Lugar Y — preço de algo em algum dia: ¥100",
      "categoria": "preco_datado", "citacao": "",
      "fonte": "fonte solta", "url": "",
      "data_verificacao": "2026-12-01"}

Q1 = {"pergunta": "Pergunta 1?",
      "resposta_referencia": F1["fato"],
      "url": "https://a.jp/", "categoria": "politica_local"}
Q2 = {"pergunta": "Pergunta 2?",
      "resposta_referencia": F3["fato"], "url": "",
      "categoria": "preco_datado"}
Q3 = {"pergunta": "Pergunta 3?",
      "resposta_referencia": "Nada — nada: NADA",
      "url": "https://q.jp/", "categoria": "politica_local"}


def banco_sintetico(raiz, com_sinais=True):
    _grava_jsonl(raiz, "dados/dataset-v1.jsonl",
                 [F1, F2, F3, F4, F5, F6])
    _grava_jsonl(raiz, "dados/benchmark-v1.jsonl", [Q1, Q2, Q3])
    _grava_jsonl(raiz, "dados/amostra-50.jsonl", [Q1])
    _grava(raiz, "facts.json", [
        {"name": "Lugar A", "url": "https://a.jp/",
         "read_at": "2026-12-01T00:00:00+09:00",
         "answers": [{"criterion": "tattoo", "verdict": "sim",
                      "quote": "タトゥー可"}]},
        {"name": "Lugar Sem Fato", "url": "https://s.jp/",
         "read_at": "2026-12-01T00:00:00+09:00",
         "answers": []}])
    _grava(raiz, "diretorio/wave-teste.json", {
        "gerado_em": "2026-12-01",
        "stations": [{"name": "Estação B",
                      "source": "https://b.jp/",
                      "lido_em": "2026-12-01"}]})
    _grava(raiz, "analise/fatos/hoku/hotel-d.json", {
        "ota": {"jalan": {"nome": "Hotel D"},
                "rakuten": {"nome": ""}},
        "preco_min_pessoa": 6800,
        "gerado_em": "2026-11-20T00:00:00+09:00",
        "banda": {"fonte_url":
                  "https://www.jalan.net/ranking/x.html"},
        "preco_fonte": "Jalan"})
    _grava(raiz, "precos-varejo.json", [{
        "mes": "2026年10月", "area": "Cidade C",
        "fonte": "e-Stat", "coletado_em": "2026-11-05",
        "precos": [{"item": "arroz 5kg", "unidade": "kg",
                    "preco_yen": 2700}],
        "cidades": {}}])
    _grava(raiz, "dados/painel-qualidade.json", {
        "painel": "qualidade", "metricas": {
            "metrica_origem": {
                "rotulo": "Métrica da origem", "valor": 1,
                "fonte_arquivo": "facts.json",
                "data": "2026-12-02"},
            "metrica_derivada": {
                "rotulo": "Métrica derivada", "valor": 2,
                "fonte_arquivo": "dados/metricas.json",
                "data": "2026-12-02"}}})
    if com_sinais:
        _grava(raiz, "dados/validade.json", {
            "gerado_em": "2026-12-02T09:00:00+09:00",
            "referencia": "2026-12-02",
            "pct_dentro_da_validade": 100.0,
            "total_fatos": 6,
            "contagens": {"fresco": 6, "vencendo": 0,
                          "vencido": 0,
                          "sem_data_verificacao": 0},
            "por_categoria": {},
            "janelas_dias": {"preco_datado": 30},
            "deteccao_paginas": {"verificadas": 1,
                                 "alteradas": 1,
                                 "inalteradas": 0,
                                 "sem_cache": 0,
                                 "falha_busca": 0,
                                 "cap_excedido": 0},
            "fato_mais_antigo": {
                "fato": F4["fato"],
                "categoria": "preco_datado",
                "data_verificacao": "2026-11-20",
                "idade_dias": 12},
            "fila_revisita": [
                {"fato": F1["fato"], "url": "https://a.jp/",
                 "pagina_alterada": True},
                {"fato": F2["fato"], "url": "https://b.jp/",
                 "pagina_alterada": None}]})
        _grava(raiz, "changes.json", [{
            "name": "Lugar A", "url": "https://a.jp/",
            "at": "2026-11-28T13:48:18+09:00",
            "diffs": [{"criterion": "tatuagem",
                       "from": "nao_diz", "to": "sim"}]}])


def main():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        banco_sintetico(raiz)
        rel = genealogia.montar(raiz)
        ind = rel["indice"]
        cob = rel["cobertura"]

        # --- índice: ligações exatas por campo gravado ---
        a = ind["https://a.jp/"]
        ok(a["fatos"] == [F1["fato"]]
           and a["fichas"] == ["facts.json::Lugar A"]
           and a["perguntas_benchmark"] == ["Pergunta 1?"]
           and a["perguntas_amostra"] == ["Pergunta 1?"]
           and a["datasets"] == ["dados/amostra-50.jsonl",
                                 "dados/benchmark-v1.jsonl",
                                 "dados/dataset-v1.jsonl"]
           and a["metricas_painel"] == ["Métrica da origem"],
           "mini-grafo: a.jp liga fato, ficha, benchmark, "
           "amostra e métrica da origem — conjunto exato")
        b = ind["https://b.jp/"]
        ok(b["fatos"] == [F2["fato"]]
           and b["fichas"] == [
               "diretorio/wave-teste.json::Estação B"]
           and b["perguntas_benchmark"] == []
           and b["datasets"] == ["dados/dataset-v1.jsonl"],
           "mini-grafo: b.jp liga a estação da onda, sem "
           "pergunta nenhuma")
        j = ind["https://www.jalan.net/ranking/x.html"]
        ok(j["fatos"] == [F4["fato"]]
           and j["fichas"] == ["analise/fatos/hoku/hotel-d.json"],
           "mini-grafo: ficha de hotel casa pela reconstrução "
           "exata da linha (nome + período + preço)")

        # --- cobertura: a conta bate com a contagem manual ---
        ok(cob["total_fatos"] == 6
           and cob["fatos_com_cadeia_completa"] == 4
           and cob["cobertura_cadeia_pct"] == 66.7
           and cob["urls_indexadas"] == 4
           and cob["fichas_indexadas"] == 3
           and cob["fichas_lidas_sem_fato_no_dataset"] == 1,
           "cobertura: 4/6 fatos com cadeia (facts, onda, "
           "estatística reconstruída, hotel), 4 URLs com "
           "fato (incl. a do fato órfão), 3 fichas ligadas, "
           "1 ficha lida sem fato no dataset")

        # --- não-invenção: órfãos contados, nunca ligados ---
        ok(cob["fatos_sem_ligacao"] == 2
           and cob["sem_ligacao_por_motivo"] == {
               "url_sem_ficha": 1, "sem_url_sem_origem": 1}
           and ind["https://z.jp/"]["fatos"] == [F5["fato"]]
           and ind["https://z.jp/"]["fichas"] == []
           and all(F6["fato"] not in e["fatos"]
                   for e in ind.values()),
           "não-invenção: o fato órfão com url aparece sob a "
           "SUA url gravada, mas com fichas vazias (nenhuma "
           "origem inventada); o fato sem url e sem origem "
           "não entra em URL nenhuma — os dois contados com "
           "o motivo")
        pb = cob["perguntas_benchmark"]
        ok(pb["total"] == 3 and pb["ligadas"] == 2
           and pb["ligadas_a_fato_sem_url"] == 1
           and pb["sem_ligacao"] == 1
           and pb["sem_ligacao_lista"] == ["Pergunta 3?"]
           and all("Pergunta 3?" not in e["perguntas_benchmark"]
                   for e in ind.values()),
           "não-invenção: pergunta sem fato correspondente "
           "(resposta_referencia + url) não entra em URL "
           "nenhuma; pergunta de preço liga no fato sem url")

        # --- impacto: o conjunto exato do mini-grafo ---
        _grava(raiz, "dados/genealogia.json", rel)
        imp = impacto.montar(raiz)
        ok(imp["total_urls_impactadas"] == 1
           and imp["sinais"]["validade_paginas_alteradas"] == 1
           and imp["sinais"]["vigia_flips"] == 1,
           "impacto: 1 URL com sinal (validade + vigia); o "
           "item da fila com pagina_alterada null NÃO é sinal")
        bloco = imp["impactos"][0]
        ok(bloco["url"] == "https://a.jp/"
           and {s["origem"] for s in bloco["sinais"]}
           == {"validade", "vigia"}
           and bloco["fatos_da_pagina"] == [F1["fato"]]
           and bloco["fichas_que_usam"]
           == ["facts.json::Lugar A"]
           and bloco["avaliacoes_afetadas"]["benchmark"]
           == ["Pergunta 1?"]
           and bloco["avaliacoes_afetadas"]["amostra"]
           == ["Pergunta 1?"]
           and "Métrica derivada" in
           bloco["metricas_do_painel_a_reconstruir"]
           and len(bloco["relatorios_a_reconstruir"]) == 5,
           "impacto de a.jp: exatamente o fato, a ficha, as "
           "avaliações e as métricas derivadas do mini-grafo "
           "— nem a mais, nem a menos")
        imp2 = impacto.montar(
            raiz, urls_argumento=["https://b.jp/",
                                  "https://fora.jp/"])
        urls2 = {b2["url"] for b2 in imp2["impactos"]}
        fora = next(b2 for b2 in imp2["impactos"]
                    if b2["url"] == "https://fora.jp/")
        ok(urls2 == {"https://a.jp/", "https://b.jp/",
                     "https://fora.jp/"}
           and fora.get("no_indice") is True
           and fora["fatos_da_pagina"] == [],
           "impacto: URL por argumento entra; URL fora do "
           "índice sai declarada, com tudo vazio")

        # --- painel: métricas de genealogia com/sem o índice ---
        painel = qualidade.montar(raiz)
        mets = painel["metricas"]
        ok(mets["genealogia_cobertura_cadeia"]["valor"] == 66.7
           and mets["genealogia_urls_indexadas"]["valor"] == 4
           and mets["genealogia_fatos_sem_ligacao"]["valor"]
           == 2
           and qualidade.validar_painel(painel) == [],
           "painel: métricas de genealogia leem o índice com "
           "valor, fonte e data — portão passa")
        md = qualidade.renderizar_md(painel)
        ok("## Genealogia dos dados" in md
           and "URLs-fonte indexadas na genealogia" in md
           and "Fatos sem ligação na genealogia" in md,
           "painel: PAINEL.md renderiza a seção Genealogia "
           "dos dados com as 3 métricas")
        (raiz / "dados" / "genealogia.json").unlink()
        painel2 = qualidade.montar(raiz)
        mets2 = painel2["metricas"]
        ok(mets2["genealogia_cobertura_cadeia"].get("nao_diz")
           is True
           and mets2["genealogia_urls_indexadas"].get("nao_diz")
           is True
           and mets2["genealogia_fatos_sem_ligacao"].get(
               "nao_diz") is True
           and qualidade.validar_painel(painel2) == [],
           "painel: sem genealogia.json, as métricas de "
           "genealogia são NÃO DIZ declarado e o portão passa")

    # --- sem sinal nenhum: relatório vazio declarado ---
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        banco_sintetico(raiz, com_sinais=False)
        _grava(raiz, "dados/genealogia.json",
               genealogia.montar(raiz))
        imp = impacto.montar(raiz)
        ok(imp["total_urls_impactadas"] == 0
           and imp["impactos"] == []
           and imp["declaracao"]
           and "vazio" in imp["declaracao"],
           "sem sinal de mudança: relatório de impacto vazio "
           "com a declaração — impacto não se fabrica")

    print()
    if FALHAS:
        print(f"{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("TODOS OS TESTES DO ROBÔ DE GENEALOGIA PASSARAM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
