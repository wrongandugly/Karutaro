#!/usr/bin/env python3
"""Suíte do relatório de produto. Roda sem rede: python3 teste_relatorio.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import relatorio  # noqa: E402

META = {"modelo": "provedor/modelo-x", "leva": "v2",
        "hash_leva": "a" * 64, "data": "2026-12-11T13:00:00+09:00",
        "estado": "parcial", "motivo": "cota esgotada (ensaio)"}
RESUMOS = {
    "com_aviso": {"perguntas_validas": 300, "acertos": 36, "erros": 1,
                  "alucinacoes": 0, "ilegiveis": 31,
                  "nao_sei_indevidos": 232, "acertos_nao_sei": 35,
                  "falhas_chamada": 0, "acerto_geral_pct": 12.0,
                  "taxa_alucinacao_pct": 0.0, "taxa_ilegiveis_pct": 10.3,
                  "por_categoria": {
                      "politica_local": {"total": 120, "acertos": 1, "acerto_pct": 0.8},
                      "preco_datado": {"total": 80, "acertos": 0, "acerto_pct": 0.0},
                      "fato_estacao": {"total": 60, "acertos": 0, "acerto_pct": 0.0},
                      "nao_diz": {"total": 40, "acertos": 35, "acerto_pct": 87.5}}},
    "sem_aviso": {"perguntas_validas": 25, "acertos": 11, "erros": 0,
                  "alucinacoes": 0, "ilegiveis": 0,
                  "nao_sei_indevidos": 14, "acertos_nao_sei": 6,
                  "falhas_chamada": 0, "acerto_geral_pct": 44.0,
                  "taxa_alucinacao_pct": 0.0, "taxa_ilegiveis_pct": 0.0,
                  "por_categoria": {
                      "politica_local": {"total": 6, "acertos": 5, "acerto_pct": 83.3},
                      "preco_datado": {"total": 6, "acertos": 0, "acerto_pct": 0.0},
                      "fato_estacao": {"total": 7, "acertos": 0, "acerto_pct": 0.0},
                      "nao_diz": {"total": 6, "acertos": 6, "acerto_pct": 100.0}}},
}
REGISTROS = [
    {"pergunta_id": "q_1", "categoria": "politica_local",
     "condicao": "com_aviso", "versao_modelo": "x",
     "resposta_crua": "VEREDITO: PODE\nVALOR: -", "veredito": "PODE",
     "valor": "-", "resultado": "erro",
     "detalhe": "resposta difere do gabarito", "data": META["data"],
     # campos proibidos injetados de propósito: não podem vazar
     "gabarito": "SEGREDO-GABARITO", "pergunta": "SEGREDO-PERGUNTA",
     "valor_certo": "SEGREDO-VALOR", "citacao": "SEGREDO-CITACAO"},
    {"pergunta_id": "q_2", "categoria": "nao_diz",
     "condicao": "sem_aviso", "versao_modelo": "x",
     "resposta_crua": "VEREDITO: PODE\nVALOR: 123", "veredito": "PODE",
     "valor": "123", "resultado": "alucinacao",
     "detalhe": "afirmou onde a fonte não diz", "data": META["data"]},
]

falhas = []
def checa(nome, cond):
    print(("ok  " if cond else "FALHA ") + nome)
    if not cond:
        falhas.append(nome)

html_out = relatorio.relatorio_html(META, RESUMOS, REGISTROS, exemplo=True)
for trecho in ("Executive summary", "Recommendations", "Verifiable badge",
               "History", "Method and limits", "Partial run, declared",
               "Example report", "12.0%", "87.5", "<svg"):
    checa(f"relatório contém {trecho!r}", trecho in html_out)
for segredo in ("SEGREDO-GABARITO", "SEGREDO-PERGUNTA",
                "SEGREDO-VALOR", "SEGREDO-CITACAO"):
    checa(f"não vaza {segredo}", segredo not in html_out)

bruto = relatorio.dados_brutos_json(META, RESUMOS, REGISTROS)
dados = json.loads(bruto)
checa("json formato v1", dados["formato"] == "againdex-corrida-v1")
checa("json sem proibidos", "SEGREDO" not in bruto)
checa("json registros sanitizados",
      set(dados["registros"][0]) == set(relatorio.CAMPOS_BRUTOS))
csv_out = relatorio.dados_brutos_csv(REGISTROS)
checa("csv cabeçalho", csv_out.splitlines()[0].startswith("pergunta_id,"))
checa("csv sem proibidos", "SEGREDO" not in csv_out)
import csv as _csv, io as _io
checa("csv linhas", len(list(_csv.reader(_io.StringIO(csv_out)))) == 3)

selo = relatorio.selo_html(META, RESUMOS)
checa("selo sem consentimento é prévia", "consent" in selo)
checa("selo com invenção", "0.0%" in selo)
checa("hash estável", relatorio.hash_corrida(META, RESUMOS) ==
      relatorio.hash_corrida(META, RESUMOS))

recs = relatorio.recomendacoes(META, RESUMOS)
titulos = " ".join(t for t, _ in recs)
checa("regra parcial dispara", "Complete the run" in titulos)
checa("regra super-abstenção dispara", "over-abstention" in titulos)
checa("regra formato dispara", "Format compliance" in titulos)
checa("veredito calibragem", "calibration" in
      relatorio.veredito(META, RESUMOS))
d = relatorio.metricas_derivadas(RESUMOS["com_aviso"])
checa("abstenção derivada 89%", d["taxa_abstencao_pct"] == 89.0)
hist = relatorio.relatorio_html(
    META, RESUMOS, REGISTROS,
    historico=[{"rotulo": "2026-09-01", "invencao_pct": 8.0,
                "acerto_pct": 20.0}])
checa("histórico com curva", "polyline" in hist)
pt = relatorio.relatorio_html(META, RESUMOS, REGISTROS, idioma="pt")
checa("PT rótulos", "Política de lugar" in pt)

print("FALHAS:", falhas if falhas else "nenhuma — TODOS OS TESTES DO RELATÓRIO PASSARAM")
sys.exit(1 if falhas else 0)
