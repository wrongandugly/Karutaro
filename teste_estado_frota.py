#!/usr/bin/env python3
"""Testes do estado_frota: allowlist, auditoria, dedup declarado,
reconstrucao de results e mescla 3 vias sem perda."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estado_frota as ef

falhas = []


def checa(nome, cond):
    print(("ok  " if cond else "FALHA ") + nome)
    if not cond:
        falhas.append(nome)


# Allowlist fechada
checa("facts permitido", ef.permitido("facts.json"))
checa("results permitido", ef.permitido("results-42.json"))
checa("ondas permitido",
      ef.permitido("biblioteca/michi/ondas/gunma.json"))
checa("gabarito fora", not ef.permitido("gabarito.json"))
checa("procedimentos fora",
      not ef.permitido("procedimentos/fatos.json"))
checa("avaliacao fora",
      not ef.permitido("avaliacao/resultados/x.json"))
checa("plans fora", not ef.permitido("plans.json"))
checa("fixtures fora", not ef.permitido("fixtures/pacote-b/a.json"))

# Auditoria bloqueia segredo/gabarito/pessoal
for nome, dados in [
        ("sb_secret", b'{"k":"sb_secret_abc123"}'),
        ("jwt", b"eyJaaaaaaaaaaaaaaaaaaaa.eyJbbbbbbbbbb"),
        ("campo senha", b'{"password":"hunter2"}'),
        ("gabarito", b'{"gabarito":[1,2]}'),
        ("jvgt", b'{"fonte":"jvgt leva 2"}'),
        ("email pessoal", b'{"contato":"fabricio@exemplo.com"}'),
        ("token github", b"ghp_" + b"a" * 30)]:
    proibidos, _ = ef.auditar_bytes("facts.json", dados)
    checa(f"auditoria bloqueia {nome}", bool(proibidos))

proibidos, suspeitos = ef.auditar_bytes(
    "facts.json", b'{"email":"estacao@gmail.com","nome":"x"}')
checa("gmail comercial so suspeito declarado",
      not proibidos and bool(suspeitos))
proibidos, _ = ef.auditar_bytes(
    "facts.json", '{"nome":"道の駅 三笠"}'.encode())
checa("fato limpo passa", not proibidos)

# Dedup declarado, nao removido
info = ef._contagem("wants.json", json.dumps(
    [{"number": 1}, {"number": 1}, {"number": 2}]).encode())
checa("duplicata wants contada",
      info["duplicatas_chave_natural"] == 1 and info["itens"] == 3)
info = ef._contagem("leve.json", b"[1,2,2,3]")
checa("duplicata fila contada",
      info["duplicatas_chave_natural"] == 1)

# Mescla 3 vias: onda nova do remoto sobrevive a turno velho
base = json.dumps([{"number": 1, "what": "a"}]).encode()
remoto = json.dumps([{"number": 1, "what": "a"},
                     {"number": 2, "what": "onda nova"}]).encode()
local = json.dumps([{"number": 1, "what": "a editado"}]).encode()
fundido = json.loads(ef._mesclar("wants.json", base, remoto, local))
nums = sorted(w["number"] for w in fundido)
checa("mescla wants sem perda", nums == [1, 2])

# Fila de numeros: baixa de um lado nao ressuscita
fundido = json.loads(ef._mesclar(
    "leve.json", b"[1,2,3]", b"[1,2,3,4]", b"[1,3]"))
checa("mescla fila numeros 3 vias", sorted(fundido) == [1, 3, 4])

# Reconstrucao: so estacao publicada com leitura + fatos oficiais
import tempfile, os
tmp = Path(tempfile.mkdtemp())
orig = ef.RAIZ
try:
    ef.RAIZ = tmp
    (tmp / "diretorio").mkdir()
    data = {"prefs": [{"jp": "北海道", "stations": [
        {"n": "三笠", "m": "三笠市", "v": {"lido": "2026-12-01"}},
        {"n": "南ふらの", "m": "空知郡南富良野町"}]}]}
    (tmp / "diretorio/michi-no-eki.html").write_text(
        "const DATA = " + json.dumps(data, ensure_ascii=False)
        + ";\n", encoding="utf-8")
    (tmp / "wants.json").write_text(json.dumps([
        {"number": 1, "what": "道の駅 三笠 (北海道三笠市)"},
        {"number": 2, "what": "道の駅 南ふらの (北海道空知郡南富良野町)"},
    ], ensure_ascii=False), encoding="utf-8")
    (tmp / "facts.json").write_text(json.dumps([
        {"want_number": 1, "layer": "oficial", "name": "三笠"},
        {"want_number": 2, "layer": "oficial", "name": "南ふらの"},
    ], ensure_ascii=False), encoding="utf-8")
    feitos = ef.reconstruir_results()
    checa("reconstrói só publicada com leitura", feitos == 1)
    res = json.loads((tmp / "results-1.json").read_text(encoding="utf-8"))
    checa("reconstruido marcado e passa portao",
          res["kind"] == "fato" and res["eye"] == "on"
          and not res["parcial"] and "_reconstruido" in res)
    checa("nao publicada fica sem entrega",
          not (tmp / "results-2.json").exists())
finally:
    ef.RAIZ = orig

print(f"\n{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
