#!/usr/bin/env python3
"""Testes offline da AGAINDEX Control Tower
(dados/torre.py + dados/registro.py). Rede nunca; olho
nunca. Payload do Actions FALSO e livro de registros
sintético, com relógio fixo — as verificações são as da
casa: família muda além do limiar é sinalizada; saída
intermediária sem consumidor vira órfã detectada;
corrida cancelada conta como PARCIAL, nunca como
sucesso; família sem registro aparece como "sem
registro", nunca como saudável inventada; o rastreio de
versão resolve resultado → hash → run_id; e a torre
degrada DECLARANDO quando a fonte some.
Rodar: python3 -m dados.teste_torre (da raiz do repo).
"""

import hashlib
import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados import qualidade, registro, torre  # noqa: E402

JST = timezone(timedelta(hours=9))
AGORA = datetime(2026, 12, 2, 12, 0, 0, tzinfo=JST)
FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def _run(id_, nome, path, status, conclusao, criado):
    return {"id": id_, "name": nome, "path": path,
            "status": status, "conclusion": conclusao,
            "created_at": criado, "updated_at": criado,
            "run_number": id_}


# AGORA = 2026-12-02T03:00:00Z. Velha: 10 dias atrás.
PAYLOAD = {"total_count": 5, "workflow_runs": [
    _run(11, "Velha", ".github/workflows/velha.yml",
         "completed", "success", "2026-11-22T03:00:00Z"),
    _run(12, "Quebrada", ".github/workflows/quebrada.yml",
         "completed", "failure", "2026-12-02T02:00:00Z"),
    _run(13, "Cancelada", ".github/workflows/cancelada.yml",
         "completed", "cancelled", "2026-12-02T01:00:00Z"),
    _run(14, "Rodando", ".github/workflows/rodando.yml",
         "in_progress", None, "2026-12-02T02:30:00Z"),
    _run(15, "Quebrada", ".github/workflows/quebrada.yml",
         "completed", "success", "2026-12-01T02:00:00Z"),
]}


def teste_familias():
    fams, falhas = torre.resumir_familias(PAYLOAD, AGORA)
    velha = fams[".github/workflows/velha.yml"]
    ok(velha["estado"] == "completa"
       and velha["horas_de_silencio"] == 240.0
       and velha["muda"] is True,
       "família muda além do limiar é sinalizada "
       "(240h > 168h)")
    quebrada = fams[".github/workflows/quebrada.yml"]
    ok(quebrada["estado"] == "falha"
       and quebrada["ultimo_run_id"] == 12
       and quebrada["falhas_na_janela"] == 1,
       "última corrida em falha = estado falha (a anterior "
       "boa não maquia)")
    cancelada = fams[".github/workflows/cancelada.yml"]
    ok(cancelada["estado"] == "parcial"
       and cancelada["parciais_na_janela"] == 1,
       "corrida cancelada conta como PARCIAL, nunca como "
       "sucesso")
    rodando = fams[".github/workflows/rodando.yml"]
    ok(rodando["estado"] == "em_execucao"
       and rodando["muda"] is False,
       "corrida em execução não é família muda")
    ok(len(falhas) == 2
       and {f["familia"] for f in falhas}
       == {".github/workflows/quebrada.yml",
           ".github/workflows/cancelada.yml"},
       "falhas/parciais recentes listadas com família e run")


def teste_registro_e_rastreio():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        (raiz / "dados").mkdir()
        alvo = raiz / "dados" / "resultado.json"
        alvo.write_text('{"x": 1}\n', encoding="utf-8")
        h = hashlib.sha256(alvo.read_bytes()).hexdigest()
        ok(registro.hash_arquivo(alvo) == h,
           "hash do registro = sha256 do conteúdo")
        registro.registrar(
            raiz, "braco-de-dados", "777",
            "2026-12-02T11:00:00+09:00",
            "2026-12-02T11:05:00+09:00", "completa",
            entradas=[], saidas=[{"arquivo":
                                  "dados/resultado.json",
                                  "hash": h}],
            pendencias_geradas=3)
        livro = registro.ler_registros(raiz)
        ok(livro["existe"] and len(livro["registros"]) == 1
           and livro["registros"][0]["run_id"] == "777",
           "registrar grava e ler_registros devolve a linha")
        rastro, motivo = torre.rastrear_resultado(
            raiz, "dados/resultado.json", livro["registros"])
        ok(rastro is not None and rastro["run_id"] == "777"
           and rastro["confere"] is True,
           "rastreio resolve resultado → hash → run_id")
        alvo.write_text('{"x": 2}\n', encoding="utf-8")
        rastro2, _ = torre.rastrear_resultado(
            raiz, "dados/resultado.json", livro["registros"])
        ok(rastro2["confere"] is False,
           "arquivo mudado depois da corrida: o rastreio "
           "ACUSA a divergência, não finge que confere")
        try:
            registro.registrar(
                raiz, "x", "1", "a", "b", "mais-ou-menos")
            ok(False, "estado fora do vocabulário é recusado")
        except ValueError:
            ok(True, "estado fora do vocabulário é recusado")
        rastro3, motivo3 = torre.rastrear_resultado(
            raiz, "dados/inexistente.json", livro["registros"])
        ok(rastro3 is None and "nenhuma linha" in motivo3,
           "sem linha no livro, rastreio declara — não inventa")


MAPA_TESTE = (
    {"arquivo": "dados/inter.json", "produtor": "a",
     "consumidores": [], "natureza": "intermediaria"},
    {"arquivo": "dados/usado.json", "produtor": "a",
     "consumidores": ["b"], "natureza": "intermediaria"},
    {"arquivo": "dados/produto.json", "produtor": "a",
     "consumidores": [], "natureza": "produto"},
    {"arquivo": "dados/fantasma.json", "produtor": "a",
     "consumidores": [], "natureza": "intermediaria"},
)


def teste_orfas():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        (raiz / "dados").mkdir()
        for nome in ("inter.json", "usado.json",
                     "produto.json"):
            (raiz / "dados" / nome).write_text(
                "{}", encoding="utf-8")
        fluxo = torre.detectar_orfas(raiz, MAPA_TESTE)
        ok([o["arquivo"] for o in fluxo["orfas"]]
           == ["dados/inter.json"],
           "órfã = intermediária existente sem consumidor "
           "(produto terminal NÃO é órfão)")
        ok(fluxo["ausentes_no_repo"] == ["dados/fantasma.json"],
           "arquivo do mapa ausente no repo é declarado, "
           "não vira órfão")


def teste_pendencias():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        (raiz / "dificeis.json").write_text(json.dumps({
            "atualizado_em": "2026-12-02T09:00:00+09:00",
            "itens": [
                {"nome": "Estação Velha", "want_number": 1,
                 "motivo": "OUTRO",
                 "primeira_vez": "2026-11-02T12:00:00+09:00",
                 "estacionada_em": "2026-11-02T12:00:00+09:00",
                 "tentativas": 2},
                {"nome": "Estação Nova", "want_number": 2,
                 "motivo": "ANEXO",
                 "primeira_vez": "2026-12-01T12:00:00+09:00",
                 "estacionada_em": "2026-12-01T12:00:00+09:00",
                 "tentativas": 1},
            ]}), encoding="utf-8")
        pend = torre.pendencias_dificeis(raiz, AGORA)
        ok(pend["total"] == 2 and pend["acima_do_limiar"] == 1
           and pend["mais_velha"]["nome"] == "Estação Velha"
           and pend["mais_velha"]["dias"] == 30.0,
           "pendência envelhecida medida por primeira_vez, "
           "mais velha identificada")
        pend2 = torre.pendencias_dificeis(
            Path(tmp) / "nada", AGORA)
        ok(pend2["existe"] is False
           and pend2["mais_velha"] is None,
           "pilha ausente é declarada, não vira zero")


def teste_montar_degradado_e_painel():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        (raiz / "dados").mkdir()
        # sem livro, sem dificeis, sem genealogia: a torre
        # monta SÓ com o payload e declara o resto
        t = torre.montar(raiz, agora=AGORA,
                         payload_actions=PAYLOAD)
        ok(t["registro_execucoes"]["existe"] is False
           and t["registro_execucoes"]["ultima_do_braco"]
           is None,
           "família sem registro aparece como 'sem "
           "registro', nunca como saudável inventada")
        ok(any("Livro de registros" in d
               for d in t["degradacoes"])
           and any("Rastreio" in d for d in t["degradacoes"]),
           "ausências viram degradação declarada no "
           "relatório")
        ok(t["resumo_familias"]["observadas"] == 4
           and t["resumo_familias"]["mudas"] == 1
           and t["resumo_familias"]["em_falha"] == 1,
           "resumo de famílias bate com o payload")
        md = torre.renderizar_md(t)
        ok("Control Tower" in md and "Velha" in md
           and "Degradações e cegueiras" in md,
           "TORRE.md renderiza com famílias e cegueiras")
        # painel COM torre.json
        (raiz / "dados" / "torre.json").write_text(
            json.dumps(t, ensure_ascii=False),
            encoding="utf-8")
        painel = qualidade.montar(raiz)
        mets = painel["metricas"]
        ok(mets["torre_familias_ativas"]["valor"] == 3
           and mets["torre_orfas"]["valor"] == 0
           and qualidade.validar_painel(painel) == [],
           "painel lê a torre: métricas com valor e "
           "procedência")
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        (raiz / "dados").mkdir()
        painel = qualidade.montar(raiz)
        mets = painel["metricas"]
        ok(mets["torre_familias_ativas"]["valor"] is None
           and mets["torre_orfas"]["valor"] is None
           and mets["torre_pendencia_mais_velha"]["valor"]
           is None
           and qualidade.validar_painel(painel) == [],
           "sem torre.json, as métricas da torre são NÃO "
           "DIZ declarado — e o portão do painel passa")


def main():
    teste_familias()
    teste_registro_e_rastreio()
    teste_orfas()
    teste_pendencias()
    teste_montar_degradado_e_painel()
    print(f"\n{len(FALHAS)} falha(s)")
    return 1 if FALHAS else 0


if __name__ == "__main__":
    sys.exit(main())
