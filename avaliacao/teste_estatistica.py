#!/usr/bin/env python3
"""Suíte Wilson + repetição. Sem rede: python3 teste_estatistica.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estatistica  # noqa: E402
import relatorio  # noqa: E402
META = {"modelo": "provedor/modelo-x", "leva": "v2",
        "hash_leva": "a" * 64, "data": "2026-12-14T19:00:00+09:00",
        "estado": "completa", "motivo": None}
REGISTROS = []

falhas = []
def checa(nome, cond):
    print(("ok  " if cond else "FALHA ") + nome)
    if not cond:
        falhas.append(nome)

# Wilson: 0 de 40 não prova 0 — faixa até ~8,8%
checa("wilson 0/40", estatistica.faixa_provavel(0, 40) == [0.0, 8.8])
checa("wilson 35/40", estatistica.faixa_provavel(35, 40) == [73.9, 94.5])
checa("wilson sem n é None", estatistica.faixa_provavel(0, 0) is None)
larga = estatistica.faixa_provavel(5, 10)
estreita = estatistica.faixa_provavel(500, 1000)
checa("mais respostas, faixa mais estreita",
      (estreita[1] - estreita[0]) < (larga[1] - larga[0]))
checa("texto leigo EN", estatistica.faixa_texto(0, 40)
      == "likely range 0.0–8.8% (0 of 40)")
checa("texto leigo PT", estatistica.faixa_texto(0, 40, "pt")
      == "faixa provável 0,0–8,8% (0 de 40)")

# média de repetições: taxas médias, variação e faixa somada
def _m(acerto, aluc, total=300, arm=40):
    return {"perguntas_validas": total,
            "acertos": round(total * acerto / 100), "erros": 0,
            "alucinacoes": round(arm * aluc / 100),
            "armadilhas_total": arm, "ilegiveis": 0,
            "nao_sei_indevidos": 0, "acertos_nao_sei": 0,
            "falhas_chamada": 0, "sem_gabarito": 0,
            "acerto_geral_pct": acerto, "taxa_alucinacao_pct": aluc,
            "taxa_ilegiveis_pct": 0.0,
            "por_categoria": {"nao_diz": {
                "total": arm, "acertos": arm - round(arm * aluc / 100),
                "acerto_pct": 100 - aluc}}}
media = estatistica.media_repeticoes([
    {"com_aviso": _m(10.0, 0.0)}, {"com_aviso": _m(12.0, 2.5)},
    {"com_aviso": _m(11.0, 0.0)}])["com_aviso"]
checa("média acerto 11", media["acerto_geral_pct"] == 11.0)
checa("variação acerto declarada",
      media["variacao_acerto_pct"] == [10.0, 12.0])
checa("repetições contadas", media["repeticoes"] == 3)
checa("denominador somado", media["perguntas_validas"] == 900
      and media["armadilhas_total"] == 120)
checa("faixa da média existe",
      media["alucinacao_faixa_provavel_pct"] is not None)
uma = estatistica.media_repeticoes([{"com_aviso": _m(10.0, 0.0)}])
checa("uma repetição mantém formato",
      uma["com_aviso"]["repeticoes"] == 1)

# relatório mostra faixa e repetição em linguagem simples
RESUMOS = {"com_aviso": _m(12.0, 0.0), "sem_aviso": _m(44.0, 0.0, 25, 6)}
resumos_media = estatistica.media_repeticoes([RESUMOS, RESUMOS, RESUMOS])
html_out = relatorio.relatorio_html(META, resumos_media, REGISTROS,
                                    exemplo=True)
for trecho in ("likely range", "ran 3 times", "mean of the runs",
               "Wilson 95%", "blurry photo"):
    checa(f"relatório contém {trecho!r}", trecho in html_out)
sem_rep = relatorio.relatorio_html(META, RESUMOS, REGISTROS)
checa("sem repetição declara", "was not repeated" in sem_rep)
checa("faixa 0 de 40 no exemplo", "0 of 40" in sem_rep
      or "0 of 120" in html_out)

print("FALHAS:", falhas if falhas else
      "nenhuma — WILSON E REPETIÇÃO PASSARAM")
sys.exit(1 if falhas else 0)
