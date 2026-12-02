# -*- coding: utf-8 -*-
"""Testes offline da guarda mencao != prova (2026-12-02).
Rede nunca, olho nunca — so a guarda deterministica sobre
citacoes reais do livro de duvidas (licoes/propostas.json) e
contra-provas construidas. Rodar: python3 -m dados.teste_guarda_mencao
ou python3 dados/teste_guarda_mencao.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dados.guarda_mencao import (ACEITA, DERRUBA, avaliar,  # noqa: E402
                                 guarda_mencao, segmentos)

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def derruba(veredito, citacao, tipo, criterio=""):
    return guarda_mencao(veredito, citacao, tipo, criterio)[0] == DERRUBA


def motivo(veredito, citacao, tipo, criterio=""):
    return guarda_mencao(veredito, citacao, tipo, criterio)[1]


# ---------- a familia das 59: mencao solta derruba ----------
ok(derruba("sim", "温泉施設", "preco", "onsen")
   and motivo("sim", "温泉施設", "preco", "onsen") == "termo_generico",
   "guarda: termo generico sozinho (温泉施設) derruba")
ok(derruba("sim", "温泉も湧いており、それぞれ特徴ある入浴施設を"
                  "巡るという楽しみ方もできる町です。",
           "preco", "onsen")
   and motivo("sim", "温泉も湧いており、それぞれ特徴ある入浴施設を"
                     "巡るという楽しみ方もできる町です。",
              "preco", "onsen") == "texto_regional",
   "guarda: texto regional da cidade derruba")
ok(derruba("sim", "一関温泉郷へのアクセスも最適です。",
           "preco", "onsen")
   and motivo("sim", "一関温泉郷へのアクセスも最適です。",
              "preco", "onsen") == "acesso_a_outro_lugar",
   "guarda: 'acesso a X' derruba")
ok(derruba("sim", "近隣施設「夏虫のお湯っこ」", "preco", "onsen")
   and motivo("sim", "近隣施設「夏虫のお湯っこ」", "preco", "onsen")
   == "instalacao_vizinha",
   "guarda: instalacao vizinha nomeada, sem dado, derruba")
ok(derruba("sim", "大人（中学生以上） 700円 子供（小学生） 350円 "
                  "幼児 無料", "preco", "onsen")
   and motivo("sim", "大人（中学生以上） 700円 子供（小学生） 350円 "
                     "幼児 無料", "preco", "onsen")
   == "preco_sem_servico",
   "guarda: tabela de preco sem o servico derruba")
ok(derruba("sim", "足湯は11月15日までの営業です", "preco", "onsen")
   and motivo("sim", "足湯は11月15日までの営業です", "preco", "onsen")
   == "servico_irmao",
   "guarda: servico-irmao (足湯) nao prova onsen")
ok(derruba("sim", "避難目的以外での宿泊は不可", "preco", "onsen")
   and motivo("sim", "避難目的以外での宿泊は不可", "preco", "onsen")
   == "regra_de_outro_criterio",
   "guarda: regra de outro criterio derruba")
ok(derruba("sim", "施　設：トイレ、休憩室、道路情報コーナー、"
                  "路線バス乗り場", "preco", "onsen"),
   "guarda: lista de outras instalacoes derruba")
ok(derruba("sim", "日本最古といわれる温泉", "preco", "onsen"),
   "guarda: mencao solta sem preco derruba (criterio de preco)")
ok(derruba("sim", "", "preco", "onsen")
   and motivo("sim", "", "preco", "onsen") == "sem_citacao",
   "guarda: veredito sem citacao derruba")
ok(derruba("sim", "道の駅おりつめは、車中泊におすすめできる道の駅"
                  "です。24時間利用可能な広い駐車場が確保されている",
           "permissao", "car_sleep")
   and motivo("sim", "道の駅おりつめは、車中泊におすすめできる"
                     "道の駅です。24時間利用可能な広い駐車場が"
                     "確保されている",
              "permissao", "car_sleep") == "recomendacao_sem_regra",
   "guarda: recomendacao promocional nao e regra de pernoite")
ok(derruba("sim", "ペットを連れての登山はご遠慮願います。",
           "existencia", "dog"),
   "guarda: regra da trilha (登山) nao prova cachorro na estacao")
ok(derruba("nao", "営業時間変更のお知らせ", "existencia", "closed")
   and motivo("nao", "営業時間変更のお知らせ", "existencia",
              "closed") == "aviso_sem_dado_operacional",
   "guarda: aviso de mudanca de horario, sem horario, derruba")

# ---------- a prova de verdade fica de pe (anti-C6) ----------
ok(not derruba("sim", "入浴料 大人 700円 子供 350円", "preco", "onsen"),
   "guarda: servico + preco vinculados aceita")
ok(not derruba("sim", "駐車場には車中泊用の区画が設けられているほか、"
                      "24時間利用可能な男女別シャワールームも"
                      "備えられている", "permissao", "car_sleep"),
   "guarda: area designada pra pernoite e regra — aceita")
ok(not derruba("sim", "ドッグランの営業は11月15日までです",
               "existencia", "dog"),
   "guarda: horario do dog-run vincula o dog-run — aceita")
ok(not derruba("nao", "年中無休(施設内一部店舗を除く)",
               "existencia", "closed"),
   "guarda: 'aberto o ano todo' prova aberta — aceita")
ok(not derruba("nao", "年中無休　9：00～17：00", "existencia", "closed"),
   "guarda: ano todo + horario prova aberta — aceita")
ok(not derruba("nao", "休館日 12月31日～1月3日", "existencia", "closed"),
   "guarda: dia de folga regular nomeado prova funcionando")
# C6: a prova fora da linha numerada conta — a busca e no
# trecho INTEIRO, com a numeracao do recorte removida.
trecho = ("1: 施設案内\n2: トイレ、休憩室\n"
          "入浴料 大人 700円（温泉・大浴場）")
ok(not derruba("sim", trecho, "preco", "onsen"),
   "guarda: prova fora das linhas numeradas conta (anti-C6)")
ok(segmentos("12: 温泉施設\n13： 入浴料 500円")
   == ["温泉施設", "入浴料 500円"],
   "guarda: segmentos removem a numeracao do recorte")

# ---------- escopo ----------
ok(guarda_mencao("nao_diz", "温泉施設", "preco", "onsen")
   == (ACEITA, "fora_de_escopo"),
   "guarda: nao_diz nao e julgado (fora de escopo)")
ok(avaliar("sim", "温泉施設", "preco", "onsen")["derruba"],
   "guarda: avaliar() expoe a mesma decisao em dict")

print()
if FALHAS:
    print(f"FALHARAM {len(FALHAS)}: {FALHAS}")
    sys.exit(1)
print("TODOS OS TESTES DA GUARDA PASSARAM")
