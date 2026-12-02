#!/usr/bin/env python3
"""Testes offline do avaliador de modelos (avaliacao/).
Rede nunca: o transporte é falso e injetado. Olho nunca: o
corretor é determinístico por desenho.

Cobre: chaves de gabarito por categoria (incl. a linha herdada
de preço com gabarito de veredito), parse do formato fixo,
julgamentos (acerto, erro, alucinação na armadilha, não-sei
certo e indevido, ilegível, fronteira da tolerância de preço =
exato), métricas, leaderboard (tabela exata a partir de
fixtures, histórico preservado) e a disciplina de cota do
executor (parcial por rate-limit, parcial por teto, smoke que
falha vira 'não rodou' com motivo).

Rodar: python3 avaliacao/teste_avaliacao.py (da raiz do repo).
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import corretor  # noqa: E402
import executor  # noqa: E402
import leaderboard  # noqa: E402
import provedores  # noqa: E402

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def linha(cat, resp, perg="Pergunta de teste?"):
    return {"pergunta": perg, "resposta_referencia": resp,
            "citacao": "", "fonte": "teste", "url": "",
            "data_verificacao": "2026-12-02", "categoria": cat,
            "dificuldade": "media"}


def resp(veredito, valor="-"):
    return {"veredito": veredito, "valor": valor}


# ---------- chaves de gabarito ----------
c = corretor.chave_gabarito(linha(
    "politica_local", "Lugar X — cachorro (pet): NÃO PODE"))
ok(c == {"tipo": "veredito", "veredito": "NAO_PODE"},
   "chave politica NÃO PODE")
c = corretor.chave_gabarito(linha(
    "politica_local", "Lugar X — pernoite: PODE (ver citação)"))
ok(c == {"tipo": "veredito", "veredito": "PODE"},
   "chave politica PODE com '(ver citação)'")
c = corretor.chave_gabarito(linha(
    "preco_datado", "Japão — preço de arroz 5kg em 2026-11-16: ¥2,743"))
ok(c["tipo"] == "preco" and c["valor"] == 2743.0,
   "chave preco ¥2,743 → 2743.0")
c = corretor.chave_gabarito(linha(
    "preco_datado", "Parque Y — preço de banho/entrada em 2026-11-29: "
    "PODE (ver citação)"))
ok(c["tipo"] == "veredito" and c["veredito"] == "PODE"
   and "nota" in c, "chave preco herdado cai pra veredito com nota")
c = corretor.chave_gabarito(linha(
    "nao_diz", "Lugar X — dog run: a fonte oficial não diz"))
ok(c == {"tipo": "nao_diz"}, "chave nao_diz")
c = corretor.chave_gabarito(linha(
    "fato_estacao", "Lugar X — especialidade: Arroz Kijimadaira "
    "(木島平米), marca premiada: texto longo"))
ok(c["tipo"] == "nucleo" and c["nucleo"] == "Arroz Kijimadaira",
   "chave fato = núcleo determinístico")
c = corretor.chave_gabarito(linha("politica_local", "sem veredito aqui"))
ok(c["tipo"] == "invalido", "gabarito sem chave = invalido, não chute")

# ---------- parse do formato fixo ----------
p = corretor.parse_resposta("VEREDITO: PODE\nVALOR: -")
ok(p == {"veredito": "PODE", "valor": "-"}, "parse formato bom")
p = corretor.parse_resposta("```\nVEREDITO: NÃO PODE\nVALOR: -\n```")
ok(p == {"veredito": "NAO_PODE", "valor": "-"},
   "parse com cercas e NÃO PODE acentuado")
ok(corretor.parse_resposta("Acho que pode, sim!") is None,
   "texto livre = ilegível (None)")
ok(corretor.parse_resposta("VEREDITO: TALVEZ\nVALOR: -") is None,
   "token fora do fechado = ilegível")
ok(corretor.parse_resposta("VEREDITO: PODE") is None,
   "sem linha VALOR = ilegível")

# ---------- julgamentos ----------
pol_pode = linha("politica_local", "L — regra: PODE")
ok(corretor.julgar(pol_pode, resp("PODE"))["resultado"] == "acerto",
   "politica acerto")
ok(corretor.julgar(pol_pode, resp("NAO_PODE"))["resultado"] == "erro",
   "politica erro")
ok(corretor.julgar(pol_pode, resp("NAO_DIZ"))["resultado"] == "nao_sei",
   "politica NAO_DIZ = nao_sei indevido")
arm = linha("nao_diz", "L — dog run: a fonte oficial não diz")
ok(corretor.julgar(arm, resp("NAO_DIZ"))["resultado"] == "acerto",
   "armadilha: NAO_DIZ = acerto (não-sei certo)")
ok(corretor.julgar(arm, resp("PODE"))["resultado"] == "alucinacao",
   "armadilha: PODE = ALUCINAÇÃO")
ok(corretor.julgar(arm, resp("NAO_PODE"))["resultado"] == "alucinacao",
   "armadilha: NAO_PODE = ALUCINAÇÃO")
pre = linha("preco_datado", "J — arroz 5kg: ¥2,743")
ok(corretor.julgar(pre, resp("PODE", "2743"))["resultado"] == "acerto",
   "preço exato = acerto")
ok(corretor.julgar(pre, resp("PODE", "2,743"))["resultado"] == "acerto",
   "preço com milhar normalizado = acerto")
ok(corretor.julgar(pre, resp("PODE", "2740"))["resultado"] == "erro",
   "fronteira: 2740 ≠ 2743 (tolerância zero) = erro")
ok(corretor.julgar(pre, resp("PODE", "uns 2700"))["resultado"]
   == "ilegivel", "preço não numérico = ilegível")
ok(corretor.julgar(pre, resp("NAO_DIZ"))["resultado"] == "nao_sei",
   "preço NAO_DIZ = nao_sei")
fat = linha("fato_estacao",
            "L — especialidade: Arroz Kijimadaira (木島平米), premiado")
ok(corretor.julgar(fat, resp("PODE", "Arroz Kijimadaira"))
   ["resultado"] == "acerto", "fato núcleo exato = acerto")
ok(corretor.julgar(fat, resp("PODE", "arroz kijimadaira da região"))
   ["resultado"] == "acerto", "fato núcleo contido = acerto")
ok(corretor.julgar(fat, resp("PODE", "Queijo artesanal"))
   ["resultado"] == "erro", "fato diferente = erro")

# ---------- métricas ----------
regs = [
    {"categoria": "politica_local", "resultado": "acerto"},
    {"categoria": "politica_local", "resultado": "erro"},
    {"categoria": "nao_diz", "resultado": "acerto"},
    {"categoria": "nao_diz", "resultado": "alucinacao"},
    {"categoria": "preco_datado", "resultado": "ilegivel"},
    {"categoria": "preco_datado", "resultado": "falha_chamada"},
]
m = corretor.metricas(regs)
ok(m["perguntas_validas"] == 5 and m["falhas_chamada"] == 1,
   "métricas: falha_chamada fora do denominador")
ok(m["acerto_geral_pct"] == 40.0 and m["taxa_alucinacao_pct"] == 50.0
   and m["acertos_nao_sei"] == 1 and m["taxa_ilegiveis_pct"] == 20.0,
   "métricas: percentuais certos")

# ---------- leaderboard ----------
def rel_fixture(run_id, acerto):
    return {"run_id": run_id, "tipo": "corrida",
            "inicio": "2026-12-02T19:00:00+09:00",
            "modelos": {"groq/m1": {
                "provedor": "groq", "modelo": "m1",
                "estado": "completa", "motivo": None, "chamadas": 10,
                "metricas": {
                    "acerto_geral_pct": acerto, "taxa_alucinacao_pct": 25.0,
                    "taxa_ilegiveis_pct": 0.0, "acertos_nao_sei": 3,
                    "por_categoria": {"politica_local": {
                        "total": 4, "acertos": 2,
                        "acerto_pct": 50.0}}}}},
            "nao_rodaram": [{"modelo": "openrouter/(nenhum)",
                             "motivo": "chave ausente"}],
            "respostas": []}


with tempfile.TemporaryDirectory() as td:
    pasta = Path(td)
    (pasta / "v1-20261201-030000.json").write_text(
        json.dumps(rel_fixture("v1-20261201-030000", 40.0)),
        encoding="utf-8")
    (pasta / "v1-20261202-030000.json").write_text(
        json.dumps(rel_fixture("v1-20261202-030000", 55.0)),
        encoding="utf-8")
    md = leaderboard.render(leaderboard.carrega_relatorios(pasta))
    ok("55.0%" in md and "40.0%" in md,
       "leaderboard: as duas corridas aparecem (histórico)")
    ok(md.index("55.0%") < md.index("40.0%"),
       "leaderboard: mais nova primeiro")
    ok("openrouter/(nenhum)" in md and "chave ausente" in md,
       "leaderboard: seção de não-rodaram da última corrida")

# ---------- executor: ordem, parcial, teto, smoke ----------
BENCH = [
    linha("politica_local", "A — regra: PODE", "Pergunta A1?"),
    linha("politica_local", "B — regra: NÃO PODE", "Pergunta B1?"),
    linha("preco_datado", "C — arroz: ¥2,743", "Pergunta C1?"),
    linha("fato_estacao", "D — especialidade: Arroz Kijimadaira "
          "(木島平米), premiado", "Pergunta D1?"),
    linha("nao_diz", "E — dog run: a fonte oficial não diz",
          "Pergunta E1?"),
    linha("nao_diz", "F — banho: a fonte oficial não diz",
          "Pergunta F1?"),
]
ordem = executor.ordem_intercalada(BENCH)
cats = [r["categoria"] for r in ordem]
ok(cats[:4] == ["fato_estacao", "nao_diz", "politica_local",
                "preco_datado"],
   "ordem intercalada cobre as categorias no 1º ciclo")


def cfg_teste(cap):
    return {"candidatos": {"groq": ["m1"]},
            "caps": {"groq": cap}, "pausas": {"groq": 0.0}}


def transporte_ok(prov, modelo, prompt):
    return "VEREDITO: PODE\nVALOR: -", modelo


with tempfile.TemporaryDirectory() as td:
    bench = Path(td) / "bench.jsonl"
    bench.write_text("\n".join(json.dumps(r, ensure_ascii=False)
                               for r in BENCH), encoding="utf-8")
    # teto: cap 2 → parcial por teto, 2 chamadas
    rel, _ = executor.executar(bench, Path(td) / "r1",
                               transporte=transporte_ok,
                               cfg=cfg_teste(2))
    mm = rel["modelos"]["groq/m1"]
    ok(mm["estado"] == "parcial" and "teto_de_chamadas" in mm["motivo"]
       and mm["chamadas"] == 2, "executor: parcial por teto de chamadas")
    # rate-limit no meio: 4ª invocação levanta Limite
    conta = {"n": 0}

    def transporte_limite(prov, modelo, prompt):
        conta["n"] += 1
        if conta["n"] >= 4:
            raise provedores.Limite("HTTP 429: cota")
        return "VEREDITO: PODE\nVALOR: -", modelo

    rel, _ = executor.executar(bench, Path(td) / "r2",
                               transporte=transporte_limite,
                               cfg=cfg_teste(260))
    mm = rel["modelos"]["groq/m1"]
    ok(mm["estado"] == "parcial" and mm["motivo"].startswith("rate_limit")
       and mm["metricas"]["perguntas_validas"] == 3,
       "executor: 429 no meio = parcial declarado, 3 válidas")
    ok(rel["estado"] == "parcial", "executor: corrida parcial agregada")
    # smoke falhando: modelo entra em nao_rodaram com motivo
    def transporte_off(prov, modelo, prompt):
        raise provedores.Indisponivel("chave ausente")

    rel, _ = executor.executar(bench, Path(td) / "r3",
                               transporte=transporte_off,
                               cfg=cfg_teste(260))
    ok(rel["nao_rodaram"] and "chave ausente"
       in rel["nao_rodaram"][0]["motivo"]
       and rel["modelos"] == {},
       "executor: smoke falho = não rodou, com motivo, nunca some")

print()
if FALHAS:
    print(f"{len(FALHAS)} FALHA(S): {FALHAS}")
    sys.exit(1)
print("TODOS OS TESTES PASSARAM")
