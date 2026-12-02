#!/usr/bin/env python3
"""Testes offline do painel de qualidade (dados/qualidade.py).
Rede nunca; olho nunca. Raiz sintética mínima que replica os
formatos REAIS das fontes do painel (métricas do empacotador,
resumo do benchmark, resumo do diretório + onda, resumo dos
difíceis, livro do laço, cesta, estado da análise), incluindo os
casos de honestidade: fonte que falta vira NÃO DIZ da métrica
(nunca número inventado) e métrica sem procedência derruba o
portão `validar_painel`.
Rodar: python3 -m dados.teste_qualidade (da raiz do repo).
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados import qualidade  # noqa: E402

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


def banco_sintetico(raiz):
    _grava(raiz, "dados/metricas.json", {
        "versao": "1.0", "total_fatos": 10,
        "com_citacao_verbatim": 6, "pct_com_citacao_verbatim": 60.0,
        "por_categoria": {
            "politica_local": {"total": 2, "com_citacao": 2,
                               "pct_com_citacao": 100.0},
            "nao_diz": {"total": 4, "com_citacao": 0,
                        "pct_com_citacao": 0.0}},
        "nao_diz": {"total": 4, "participacao_pct": 40.0,
                    "nota": "nota de teste do NÃO DIZ"},
        "por_fonte": {},
        "excluidos_sem_citacao": 1, "duplicadas_removidas": 0,
        "quarentena_nomes_lixo": {
            "linhas_excluidas": 3,
            "nomes": [{"nome": "403 Forbidden",
                       "motivo": "erro_http",
                       "fonte_arquivo": "facts.json"}]},
        "nota_geral": "nota geral de teste"})
    _grava(raiz, "dados/benchmark-resumo.json", {
        "alvo_total": 300, "total_geradas": 7, "falta_total": 293,
        "por_categoria": {
            "politica_local": {"alvo": 120, "geradas": 2,
                               "falta": 118}},
        "quarentena_nomes_lixo": {"linhas_ignoradas": 0,
                                  "nomes": []}})
    # B31: a data do CHANGELOG (geração) é DELIBERADAMENTE mais
    # nova que qualquer fato (maior data_verificacao = 2026-12-02):
    # se o painel datar as métricas pela corrida, elas saem com
    # 2026-12-05 e o teste abaixo pega o rejuvenescimento.
    _grava(raiz, "dados/CHANGELOG.md",
           "# Changelog\n\n## v1.0 — 2026-12-05\n\n- teste\n")
    linhas = [
        {"fato": "Lugar A — tatuagem: PODE",
         "categoria": "politica_local", "citacao": "タトゥー可",
         "fonte": "site oficial", "url": "https://example.jp/",
         "data_verificacao": "2026-12-01"},
        {"fato": "Lugar B — cachorro: a fonte oficial não diz",
         "categoria": "nao_diz", "citacao": "",
         "fonte": "site oficial", "url": "https://example.jp/",
         "data_verificacao": "2026-12-02"},
    ]
    _grava(raiz, "dados/dataset-v1.jsonl",
           "\n".join(json.dumps(l, ensure_ascii=False)
                     for l in linhas) + "\n")
    _grava(raiz, "dados/amostra-50.jsonl",
           json.dumps(linhas[0], ensure_ascii=False) + "\n")
    _grava(raiz, "diretorio/resumo.json", {
        "montadas": 5, "registro": 10, "pendentes": 1,
        "mescladas": 0, "por_pref": {"北海道": 5}})
    _grava(raiz, "diretorio/wave-teste.json", {
        "gerado_em": "2026-12-01", "stations": [
            {"name": "てすと", "lido_em": "2026-12-01"}]})
    _grava(raiz, "dificeis-resumo.json", {"corridas": [
        {"em": "2026-12-02T08:00:00+09:00", "lidas_ok": 3,
         "nao_diz_concluidas": 1, "estacionadas": 1,
         "estacionadas_por_motivo": {"ANEXO": 1},
         "pilha_total": 2, "pilha_por_motivo": {"ANEXO": 2},
         "refaz": False}]})
    _grava(raiz, "licoes/metricas.json", {
        "desde": "2026-12-01T21:34:46+09:00",
        "totais": {"reads_done": 50, "doubts_escalated": 25,
                   "invalidations": 0, "lessons_proposed": 10,
                   "lessons_promoted": 0, "lessons_rejected": 2,
                   "lessons_held_for_jarbas": 1},
        "por_corrida": [
            {"at": "2026-12-02T08:00:00+09:00", "run": "1",
             "divergencias": 5, "propostas_novas": 2,
             "reads_done": 50}]})
    _grava(raiz, "indice-vida.json", [{
        "coletado_em": "2026-11-29 13:52 JST",
        "arroz": {"semana": "2026-11-16/2026-11-22"},
        "combustivel_saitama": {"levantamento": "2026-11-24"},
        "indice": {"cesta": 100.0}}])
    _grava(raiz, "analise/estado/teste.json", {
        "feitos": {"a": {"em": "2026-12-02",
                         "pagina": "analise/paginas/a.html"}},
        "estacionados": {"b": {"em": "2026-12-02",
                               "motivo": "sem localizador"}},
        "excluidos": {}})


def main():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        banco_sintetico(raiz)
        painel = qualidade.montar(raiz)
        mets = painel["metricas"]

        ok(qualidade.validar_painel(painel) == [],
           "painel sintético passa no portão de procedência")
        ok(mets["dataset_total_fatos"]["valor"] == 10
           and mets["dataset_total_fatos"]["base"]
           ["linhas_no_arquivo_dataset"] == 2
           and mets["dataset_total_fatos"]["base"]
           ["confere_com_metricas"] is False,
           "total do dataset vem das métricas e a conferência "
           "com as linhas do arquivo vem aberta na base")
        ok(mets["citacao_cobertura"]["valor"] == 60.0
           and mets["citacao_por_categoria"]["valor"]
           ["nao_diz"] == 0.0,
           "cobertura de citação com a quebra por categoria")
        ok(mets["nao_diz_participacao"]["valor"] == 40.0,
           "participação do NÃO DIZ agregada")
        ok(mets["quarentena_nomes_lixo"]["valor"] == 3
           and mets["quarentena_nomes_lixo"]["base"]
           ["nomes_distintos"] == 1,
           "quarentena contada com nomes distintos na base")
        ok(mets["benchmark_perguntas"]["valor"] == 7
           and mets["benchmark_perguntas"]["base"]
           ["falta_total"] == 293,
           "benchmark com a falta declarada na base")
        ok(mets["fato_mais_recente"]["valor"] == "2026-12-02",
           "fato mais recente = maior data_verificacao do dataset")
        # B31: métricas do dataset/benchmark/amostra datadas pelo
        # frescor da fonte, com a data de geração carimbada à parte
        ok(mets["dataset_total_fatos"]["data"] == "2026-12-02"
           and mets["dataset_total_fatos"].get("gerado_em")
           == "2026-12-05"
           and mets["citacao_cobertura"]["data"] == "2026-12-02"
           and mets["benchmark_perguntas"]["data"] == "2026-12-02"
           and mets["benchmark_perguntas"].get("gerado_em")
           == "2026-12-05"
           and mets["amostra_perguntas"]["data"] == "2026-12-02",
           "B31: data da métrica = maior data_verificacao (não a "
           "data da corrida no CHANGELOG); CHANGELOG só como "
           "gerado_em, as duas datas visíveis")
        # B4: a nota das dúvidas declara a derivação verdadeira
        nota_d = mets["duvidas_por_100_leituras"].get("nota", "")
        ok("entregas distintas" in nota_d
           and "dedos distintos" in nota_d
           and "propostas.json" in nota_d,
           "B4: nota do painel declara a derivação real de "
           "reads (entregas distintas desde `desde`) e doubts "
           "(dedos distintos em propostas.json)")
        ok(mets["estacoes_cobertura"]["valor"] == 5
           and mets["estacoes_cobertura"]["base"]
           ["cobertura_pct"] == 50.0
           and mets["estacoes_cobertura"]["data"]
           == "2026-12-01",
           "cobertura de estações com % e data do lido_em")
        ok(mets["ultimo_turno_caca"]["valor"]["lidas_ok"] == 3
           and mets["pilha_dificeis"]["valor"] == 2,
           "último turno e pilha saem do resumo dos difíceis")
        ok(mets["duvidas_por_100_leituras"]["valor"] == 50.0
           and mets["duvidas_por_100_leituras"]["base"]
           ["doubts_escalated"] == 25,
           "dúvidas por 100 leituras derivada dos totais do "
           "livro, com a base aberta")
        ok(mets["licoes_estado"]["valor"]["promovidas"] == 0,
           "estado das lições agregado (promovida 0 é o portão)")
        ok(mets["cesta_ultima_coleta"]["valor"]
           == "2026-11-29 13:52 JST"
           and mets["cesta_ultima_coleta"]["data"]
           == "2026-11-29",
           "última coleta da cesta com data extraída")
        ok(mets["analise_paginas"]["valor"] == 1
           and mets["analise_paginas"]["base"]
           ["estacionadas"] == 1,
           "páginas da análise contadas dos estados")

        md = qualidade.renderizar_md(painel)
        ok("NÃO DIZ" in md and "403" not in md
           and "60.0" in md and "por categoria" in md,
           "PAINEL.md renderiza com a quebra honesta da citação")

        # fonte que falta -> NÃO DIZ da métrica, nunca invenção
        (raiz / "licoes" / "metricas.json").unlink()
        painel2 = qualidade.montar(raiz)
        mets2 = painel2["metricas"]
        ok(mets2["laco_leituras"].get("nao_diz") is True
           and mets2["duvidas_por_100_leituras"].get("nao_diz")
           is True
           and mets2["laco_leituras"]["valor"] is None,
           "sem o livro do laço, as métricas do laço viram "
           "NÃO DIZ declarado")
        ok(qualidade.validar_painel(painel2) == [],
           "NÃO DIZ declarado (fonte + motivo) passa no portão")

        # o portão barra métrica sem procedência
        ruim = {"metricas": {"x": {"rotulo": "X", "valor": 42,
                                   "fonte_arquivo": "",
                                   "data": None}}}
        ok(qualidade.validar_painel(ruim) != [],
           "portão barra métrica com valor e sem fonte/data")
        ruim2 = {"metricas": {"x": {"rotulo": "X", "valor": None,
                                    "nao_diz": True, "motivo": "",
                                    "fonte_arquivo":
                                        "dados/metricas.json",
                                    "data": None}}}
        ok(qualidade.validar_painel(ruim2) != [],
           "portão barra NÃO DIZ sem motivo")

    print()
    if FALHAS:
        print(f"{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("TODOS OS TESTES DO PAINEL DE QUALIDADE PASSARAM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
