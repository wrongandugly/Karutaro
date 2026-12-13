#!/usr/bin/env python3
"""Regressão da limpeza do quadro (2026-12-14, auditoria aprovada).

Trava as regras de quadro.py: vitrine só com pedido de pessoa,
fila de estações no bastidor com nome próprio, teste da frota
arquivado com selo, produto expira em 14 dias pra aba Encerradas,
duplicatas da fila consolidadas com contador — e nada apagado.
Roda sozinho (python3 teste_quadro.py), sem rede e sem tocar nos
arquivos do repo: o vigia descobre esta suíte pelo nome teste_*.
"""
import copy
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quadro

# Exposição D: vitrine sem teto e sem data de visita
_item_pub = quadro._item({
    "number": 999, "what": "Warner", "kind": "fato",
    "ceiling": 200000,
    "details": "Vou visitar na semana de 1 a 7 de dezembro de "
               "2026. Criterios: horarios e precos."})
assert _item_pub["ceiling"] is None, _item_pub
assert "visitar" not in _item_pub["details"], _item_pub
assert "Criterios" in _item_pub["details"], _item_pub

JST = timezone(timedelta(hours=9))
AGORA = datetime(2026, 12, 14, 0, 35, tzinfo=JST)
FALHAS = []


def check(nome, cond, detalhe=""):
    print(("ok  " if cond else "FALHA ") + nome +
          (f" — {detalhe}" if detalhe and not cond else ""))
    if not cond:
        FALHAS.append(nome)


def estacao(numero, nome="道の駅 テスト (奈良県奈良県)"):
    return {"number": numero, "what": nome, "kind": "fato",
            "active": True, "ceiling": None, "deadline": None,
            "posted_at": "2026-12-07T10:59:41+09:00",
            "details": "Onda do robô — estação de estrada (道の駅).",
            "note": "onda-robo-auto · montador · 奈良県"}


def produto(numero, posted, active=True):
    return {"number": numero, "what": f"produto {numero}",
            "kind": "produto", "active": active, "ceiling": 5000,
            "details": "", "deadline": None, "posted_at": posted,
            "via": "site", "pedido_id": f"p{numero}"}


wants = [
    # QUERO Nº 2: teste da frota de 24/11, ativo havia 19 dias
    {"number": 2, "what": "Onsen em Nagano", "kind": "fato",
     "active": True, "posted_at": "2026-11-24T23:32:38+09:00",
     "details": "Pode crianças e tatuagem", "via_issue": 1,
     "note": "rodada 13 — onda 2 completa"},
    # produtos: um vencido (15 dias), um no limite (13,9 dias)
    produto(91, "2026-11-28T21:03:05+09:00"),
    produto(115, "2026-11-30T01:32:50+09:00"),
    # fato de pessoa: vitrine, não expira
    {"number": 113, "what": "Lugar da pessoa", "kind": "fato",
     "active": True, "details": "critérios", "povo": True},
    # 3 cópias da mesma estação (o defeito das 27)
    estacao(600), estacao(602), estacao(603),
    # estação única: bastidor ativo
    estacao(700, "道の駅 べつ (奈良県奈良市)"),
]
original = copy.deepcopy(wants)
mudancas = quadro.aplicar(wants, AGORA)
por = {w["number"]: w for w in wants}

check("nada apagado", len(wants) == len(original))
check("teste da frota arquivado com selo",
      por[2]["active"] is False and por[2]["estado"] == "arquivada"
      and por[2]["selo"] == "teste da frota"
      and por[2]["origem"] == "teste-frota")
check("produto vencido encerrado (14 dias)",
      por[91]["active"] is False and por[91]["estado"] == "encerrada")
check("produto no limite segue ativo com expira_em carimbado",
      por[115]["active"] is True
      and por[115]["expira_em"] == "2026-12-14T01:32:50+09:00")
check("fato de pessoa na vitrine", quadro.eh_vitrine(por[113]))
check("estação fora da vitrine", not quadro.eh_vitrine(por[700]))
check("canônica ativa com contador",
      por[600]["active"] is True
      and por[600]["copias_consolidadas"] == 2
      and por[600]["registros_total"] == 3)
check("cópias arquivadas apontando pra canônica",
      all(por[n]["active"] is False
          and por[n]["estado"] == "arquivada"
          and por[n]["consolidado_no"] == 600 for n in (602, 603)))
check("idempotente", quadro.aplicar(wants, AGORA) == [])

s = quadro.secoes(wants, AGORA)
check("vitrine só pessoa ativa",
      [i["number"] for i in s["vitrine"]] == [113, 115])
check("encerradas com o produto vencido",
      [i["number"] for i in s["encerradas"]] == [91])
check("arquivo visível: teste + duplicatas com contador",
      [(i["number"], i["selo"]) for i in s["arquivo"]] ==
      [(2, "teste da frota"), (600, "duplicatas consolidadas")]
      and s["arquivo"][1]["copias_numeros"] == [602, 603])
check("bastidor com nome próprio e contagens",
      s["bastidor"]["nome"].startswith("Fila das estações")
      and s["bastidor"]["total"] == 4
      and s["bastidor"]["ativas"] == 2
      and s["bastidor"]["copias_consolidadas"] == 2)

# o relógio encerra o produto no limite sem mão humana
depois = AGORA + timedelta(hours=2)
quadro.aplicar(wants, depois)
check("expiração automática pelo relógio",
      por[115]["active"] is False
      and por[115]["estado"] == "encerrada")

# reativação carimbada empurra o prazo (histórico intacto)
reativado = produto(200, "2026-11-01T10:00:00+09:00")
reativado["reativado_em"] = "2026-12-13T10:00:00+09:00"
quadro.aplicar([reativado], AGORA)
check("reativado não expira pelo posted_at velho",
      reativado["active"] is True)

# caderno dobrado por merge (566 -> 1.097 em 14/12/2026):
# mesmo number pelado + carimbado volta a um registro só
dobrado = [produto(91, "2026-11-28T21:03:05+09:00"),
           dict(produto(91, "2026-11-28T21:03:05+09:00"),
                origem="pessoa", estado="encerrada")]
quadro.aplicar(dobrado, AGORA)
check("caderno dobrado consolida por número",
      len(dobrado) == 1 and dobrado[0]["estado"] == "encerrada")

print(f"\n{len(FALHAS)} falha(s)" if FALHAS else "\ntudo ok")
sys.exit(1 if FALHAS else 0)
