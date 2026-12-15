#!/usr/bin/env python3
"""Vigia da promessa da Carta de Domingo — promessa vencida não fica no ar em silêncio.

Nasceu do atraso real da nº 2 (prometida p/ domingo 13/12/2026 9h JST,
publicada 15/12/2026 declarando o atraso).

Contrato: casa/carta/index.html carrega um marcador de máquina, ex.:
  <!-- carta-promessa: edicao-atual=2 publicada=2026-12-15
       proxima-edicao=3 proxima=2026-12-20T09:00:00+09:00 -->

Regras (todas em JST, UTC+9 fixo, sem horário de verão):
1. O marcador existe e parseia — sem marcador, a promessa é invisível = FALHA.
2. Se agora >= proxima + tolerância (3h), a edição prometida não saiu:
   FALHA com a data vencida no nome. Publicar a carta nova atualiza o
   marcador (edicao-atual/publicada/proxima), e o vigia volta a verde.
3. proxima tem que ser um domingo às 09:00 JST e posterior a publicada.
4. Nenhuma página PT/EN/JP pode anunciar, como "próxima", uma data já
   passada no texto visível do arquivo (checagem do marcador basta p/ PT;
   EN/JP são geradas da mesma fonte por casa/carta_linguas.py).

Uso: python3 casa/teste_carta_promessa.py
Teste do próprio vigia: CARTA_AGORA=2026-12-20T13:00:00+09:00 \
  python3 casa/teste_carta_promessa.py   # deve FALHAR (promessa vencida)
"""
import json, os, re, sys
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, "casa", "carta", "index.html")
TOLERANCIA = timedelta(hours=3)

def agora():
    env = os.environ.get("CARTA_AGORA")
    if env:
        return datetime.fromisoformat(env).astimezone(JST)
    return datetime.now(JST)

def main():
    html = open(FONTE, encoding="utf-8").read()
    m = re.search(r"<!--\s*carta-promessa:\s*edicao-atual=(\d+)\s+"
                  r"publicada=(\d{4}-\d{2}-\d{2})\s+proxima-edicao=(\d+)\s+"
                  r"proxima=([0-9T:+\-]+)\s*-->", html)
    if not m:
        print("FALHA carta: marcador carta-promessa ausente ou ilegível em "
              "casa/carta/index.html — promessa invisível não é vigiada")
        return 1
    atual, publicada, prox_ed, prox = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
    proxima = datetime.fromisoformat(prox).astimezone(JST)
    falhas = []
    if prox_ed != atual + 1:
        falhas.append(f"proxima-edicao={prox_ed} != edicao-atual+1={atual + 1}")
    if proxima.weekday() != 6 or (proxima.hour, proxima.minute) != (9, 0):
        falhas.append(f"proxima={prox} não é domingo 09:00 JST")
    if proxima.date().isoformat() <= publicada:
        falhas.append(f"proxima={prox} não é posterior a publicada={publicada}")
    n = agora()
    if n >= proxima + TOLERANCIA:
        falhas.append(
            f"PROMESSA VENCIDA: carta nº {prox_ed} era para {prox} (JST) e "
            f"agora é {n.isoformat()} — publicar a edição (declarando o "
            f"atraso) ou corrigir a promessa pública hoje; não deixar no ar")
    # Vitrine: home PT/EN/JP anuncia a edição atual e a próxima data;
    # promessa velha na home é o defeito de 15/12 (carta saiu, home não).
    homes = {
        "casa/index.html": [f"Carta nº {atual} já saiu",
                            f"nº {prox_ed} chega domingo, "
                            f"{proxima:%d/%m}, às 9h"],
        "casa/en/index.html": [f"Letter No. {atual} is out",
                               f"No. {prox_ed} arrives Sunday, "
                               f"{proxima:%b} {proxima.day}, at 9am"],
        "casa/ja/index.html": [f"第{atual}号が出ました",
                               f"第{prox_ed}号は{proxima.month}月"
                               f"{proxima.day}日（日）9時"],
    }
    for rel, trechos in homes.items():
        texto = open(os.path.join(RAIZ, rel), encoding="utf-8").read()
        for trecho in trechos:
            if trecho not in texto:
                falhas.append(f"vitrine {rel}: falta anunciar {trecho!r} "
                              "(home atrasada em relação à carta)")
    # Empresa: número de fatos = dados/metricas.json, sem selo de rascunho.
    metricas = json.load(open(os.path.join(RAIZ, "dados/metricas.json"),
                              encoding="utf-8"))
    fatos = f"{metricas['total_fatos']:,}"
    for rel in ("empresa/index.html", "empresa/ja/index.html"):
        texto = open(os.path.join(RAIZ, rel), encoding="utf-8").read()
        if f"<b>{fatos}</b>" not in texto:
            falhas.append(f"vitrine {rel}: fatos != {fatos} de "
                          "dados/metricas.json (número velho na venda)")
        for selo in ("awaiting founder approval", "承認待ちドラフト",
                     "創業者の承認待ち"):
            if selo in texto:
                falhas.append(f"vitrine {rel}: selo de rascunho {selo!r} "
                              "ainda no ar")
    for f in falhas:
        print("FALHA carta:", f)
    if not falhas:
        print(f"ok  carta: nº {atual} publicada em {publicada}; "
              f"nº {prox_ed} prometida para {prox} (JST); agora {n.isoformat()}")
    return 1 if falhas else 0

if __name__ == "__main__":
    sys.exit(main())
