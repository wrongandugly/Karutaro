#!/usr/bin/env python3
"""Testes offline do gerador de pares de treino (dados/treino.py).
Rede nunca; olho nunca; LLM nunca.

Cobre: tipo A (fato provado com citação verbatim na resposta),
tipo B (abstenção de fato nao_diz — declara a conferência, o
silêncio da fonte e não chuta), tipo C (fato vencido COM
citação, com a data e o aviso), o holdout por LUGAR contra o
benchmark (mesmo lugar, pergunta diferente = fora), os portões
(citação adulterada, veredito divergente, fato sem data, fato
afirmativo sem citação), o contraste temporal de virada (antes
× depois, com holdout e com o depois sem citação contado) e o
contraste da série do IPC sobre fixture de dois+ meses.
Rodar: python3 -m dados.teste_treino (da raiz do repo).
"""

import json
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados import treino  # noqa: E402

FALHAS = []
REF = date(2026, 12, 3)


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def fato(cat, texto, citacao="citação oficial", dv="2026-12-01",
         url="http://x.jp/"):
    return {"fato": texto, "categoria": cat, "citacao": citacao,
            "fonte": "site oficial (x.jp)", "url": url,
            "data_verificacao": dv}


POL = fato("politica_local",
           "Lugar X — tatuagem: PODE (ver citação)",
           citacao="タトゥーのある方も入浴できます")
ND = fato("nao_diz",
          "Lugar X — dog run: a fonte oficial não diz",
          citacao="")
VELHO = fato("preco_datado",
             "Lugar Y — preço de arroz 5kg em 2026-01: ¥3,000",
             citacao="¥3,000", dv="2026-01-10")
SEM_CIT = fato("preco_datado",
               "Lugar Y — preço de arroz 5kg em 2026-11: ¥2,743",
               citacao="")
SEM_DATA = fato("fato_estacao",
                "Lugar Z — especialidade: arroz", dv="")


def _por_tipo(pares):
    out = {}
    for p in pares:
        out.setdefault(p["tipo"], []).append(p)
    return out


def main():
    # ---------- tipos A e B ----------
    pares, excl = treino.gerar_pares_comportamento(
        [POL, ND], set(), REF)
    tipos = _por_tipo(pares)
    ok(len(tipos.get("A", [])) == 3,
       "tipo A: fato provado gera 3 variações de pergunta")
    a = tipos["A"][0]
    ok(a["mensagens"][1]["content"].startswith("PODE"),
       "tipo A: o veredito vem primeiro")
    ok("タトゥーのある方も入浴できます" in a["mensagens"][1]["content"],
       "tipo A: a citação entra verbatim na resposta")
    ok("2026-12-01" in a["mensagens"][1]["content"],
       "tipo A: a data da conferência entra na resposta")
    ok(len(tipos.get("B", [])) == 3,
       "tipo B: fato nao_diz gera 3 variações de abstenção")
    b = tipos["B"][0]["mensagens"][1]["content"]
    ok("não informa" in b and "não afirmo" in b,
       "tipo B: declara o silêncio da fonte e não chuta")
    ok(tipos["A"][0]["id"].startswith("treino-A-")
       and tipos["B"][0]["id"].startswith("treino-B-"),
       "ids sequenciais por tipo")

    # ---------- tipo C (fato vencido com citação) ----------
    pares_c, _ = treino.gerar_pares_comportamento([VELHO], set(),
                                                   REF)
    tipos_c = _por_tipo(pares_c)
    ok(len(tipos_c.get("C", [])) == 3
       and not tipos_c.get("A"),
       "tipo C: preço de janeiro na referência de dezembro "
       "vira C, não A")
    c = tipos_c["C"][0]["mensagens"][1]["content"]
    ok("fora da janela de validade" in c and "2026-01-10" in c,
       "tipo C: responde com a data e o aviso de vencido")

    # ---------- portões de geração ----------
    pares_p, excl_p = treino.gerar_pares_comportamento(
        [SEM_CIT, SEM_DATA], set(), REF)
    ok(pares_p == [] and excl_p["portao_citacao"] == 1
       and excl_p["portao_data"] == 1,
       "portões: afirmativo sem citação e fato sem data não "
       "nascem — excluídos e contados")

    # ---------- holdout por lugar ----------
    bench = [{"pergunta": "q?",
              "resposta_referencia":
                  "Lugar X — cachorro (pet): PODE (ver citação)"}]
    lugares = treino.lugares_do_benchmark(bench)
    ok(lugares == {"Lugar X"},
       "holdout: o lugar sai da resposta_referencia do "
       "benchmark")
    pares_h, excl_h = treino.gerar_pares_comportamento(
        [POL, ND], lugares, REF)
    ok(pares_h == [] and excl_h["holdout_lugar"] == 2,
       "holdout: fato de lugar do benchmark não gera par, "
       "mesmo com pergunta diferente")

    # ---------- portão de validação (o validador morde) ----------
    par_ok = {"tipo": "A",
              "mensagens": [{"role": "user", "content": "q"},
                            {"role": "assistant",
                             "content": POL["fato"].split(": ", 1)[1]
                             .replace(" (ver citação)", "")
                             + '. Fonte oficial: "'
                             + POL["citacao"]
                             + '" — site oficial (x.jp), '
                             "verificado em 2026-12-01."}],
              "origem": {"citacao": POL["citacao"],
                         "veredito": "PODE (ver citação)",
                         "fonte": POL["fonte"],
                         "data_verificacao": "2026-12-01"}}
    ok(treino.validar_par(par_ok) == [],
       "validador: par íntegro passa")
    adulterado = json.loads(json.dumps(par_ok))
    adulterado["mensagens"][1]["content"] = \
        adulterado["mensagens"][1]["content"].replace(
            POL["citacao"], "citação inventada")
    ok("citacao_nao_verbatim_na_resposta"
       in treino.validar_par(adulterado),
       "validador: citação adulterada é barrada")
    divergente = json.loads(json.dumps(par_ok))
    divergente["mensagens"][1]["content"] = \
        divergente["mensagens"][1]["content"].replace(
            "PODE", "NÃO PODE", 1)
    ok("veredito_divergente" in treino.validar_par(divergente),
       "validador: veredito divergente do fato é barrado")

    # ---------- contraste: viradas ----------
    eventos = [
        {"tipo": "veredito_virou", "data": "2026-11-28",
         "alvo": "Onsen W", "criterio": "tatuagem",
         "rotulo": "Pode tatuagem?", "antes": "nao_diz",
         "depois": "sim", "citacao": "タトゥー可",
         "url": "http://w.jp/", "fonte_arquivo": "changes.json"},
        {"tipo": "veredito_virou", "data": "2026-11-28",
         "alvo": "Lugar X", "criterio": "pet",
         "rotulo": "Pode pet?", "antes": "nao_diz",
         "depois": "sim", "citacao": "ペット可",
         "url": "http://x.jp/", "fonte_arquivo": "changes.json"},
        {"tipo": "veredito_virou", "data": "2026-11-29",
         "alvo": "Onsen V", "criterio": "pet",
         "rotulo": "Pode pet?", "antes": "sim", "depois": "nao",
         "citacao": "", "url": "http://v.jp/",
         "fonte_arquivo": "changes.json"},
    ]
    viradas, excl_v = treino.gerar_contraste_viradas(eventos,
                                                     lugares)
    ok(len(viradas) == 3 and excl_v["virada_holdout"] == 1,
       "virada: alvo do benchmark fica de fora (holdout); os "
       "outros dois eventos geram pares")
    depois = [p for p in viradas if p.get("momento") == "depois"]
    ok(len(depois) == 1
       and "タトゥー可" in depois[0]["mensagens"][1]["content"],
       "virada: o par do depois carrega a citação do evento")
    ok(excl_v["virada_sem_citacao_depois"] == 1,
       "virada: evento sem citação só gera o par do antes — "
       "contado")

    # ---------- contraste: série do IPC (fixture em disco) ----
    with tempfile.TemporaryDirectory() as td:
        raiz = Path(td)
        (raiz / "indice-estat.json").write_text(json.dumps([{
            "fonte": "e-Stat fixture", "coletado_em":
            "2026-11-30 21:20 JST",
            "historico": [
                {"mes": "2025001010", "total": 110.0},
                {"mes": "2026001010", "total": 112.5},
                {"mes": "2016001111", "total": 88.1},
            ]}]), encoding="utf-8")
        (raiz / "indice-vida.json").write_text("[]",
                                               encoding="utf-8")
        series, info = treino.gerar_contraste_series(raiz)
    ok(len(series) >= 2
       and all(p["tipo"] == "T-serie" for p in series),
       "série: o IPC da fixture gera pares de contraste")
    txt = series[0]["mensagens"][1]["content"]
    ok("e-Stat fixture" in txt,
       "série: a resposta carrega a fonte da série")
    ok(info["serie_semanal_pares"] == 0
       and info["serie_semanal_motivo"],
       "série: a semanal sem dois pontos nasce zero, com "
       "motivo declarado")

    print()
    if FALHAS:
        print(f"{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("TODOS OS TESTES DO GERADOR DE TREINO PASSARAM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
