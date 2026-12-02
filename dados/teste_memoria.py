#!/usr/bin/env python3
"""Testes offline do robô de memória histórica
(dados/memoria.py). Rede nunca; olho nunca. Banco sintético
mínimo que replica os formatos REAIS das fontes (dataset,
indice-vida, indice-estat, changes.json do vigia), com 3
retratos em datas distintas e os casos de honestidade:
consulta antes do primeiro registro/retrato responde
'sem_registro' (nunca chute), retrato idêntico NÃO duplica
(dedupe por hash) e a integração com o painel devolve as 3
métricas da memória com procedência.
Rodar: python3 -m dados.teste_memoria (da raiz do repo).
"""

import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados import memoria, qualidade  # noqa: E402

JST = timezone(timedelta(hours=9))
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


def _grava_jsonl(raiz, rel, linhas):
    _grava(raiz, rel, "".join(
        json.dumps(l, ensure_ascii=False) + "\n" for l in linhas))


def _dt(data):
    return datetime.strptime(data, "%Y-%m-%d").replace(
        tzinfo=JST)


def _fato(texto, categoria, url, dv):
    return {"fato": texto, "categoria": categoria,
            "citacao": "cit", "fonte": "site oficial",
            "url": url, "data_verificacao": dv}


# --- os 3 estados do banco (datas: 11-01, 11-15, 12-01) ---
A1 = _fato("Lugar A — tatuagem: PODE", "politica_local",
           "https://a.jp/", "2026-11-01")
A2 = _fato("Lugar A — tatuagem: NÃO PODE", "politica_local",
           "https://a.jp/", "2026-11-15")
B1 = _fato("Lugar B — banho: TEM banho", "fato_estacao",
           "https://b.jp/", "2026-11-01")
C1 = _fato("Lugar C — especialidade: bolo", "fato_estacao",
           "https://c.jp/", "2026-11-15")

ESTADO1 = [A1, B1]
ESTADO2 = [A2, B1, C1]
ESTADO3 = [A2, C1]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)

        # --- retratos: 3 estados em 3 datas + 1 repetição ---
        _grava_jsonl(raiz, "dados/dataset-v1.jsonl", ESTADO1)
        r1 = memoria.gravar_retrato(raiz, _dt("2026-11-01"))
        ok(r1["desfecho"] == "gravado",
           "retrato 1 gravado")
        ok(r1["retrato"]["n_fatos"] == 2,
           "retrato 1 com 2 fatos")

        r1b = memoria.gravar_retrato(raiz, _dt("2026-11-05"))
        ok(r1b["desfecho"] == "sem_mudanca",
           "estado idêntico NÃO gera retrato novo (dedupe "
           "por hash)")
        ok(r1b["manifesto"]["total_retratos"] == 1,
           "manifesto segue com 1 retrato após repetição")
        ok(len(r1b["manifesto"]["sem_mudanca"]) == 1,
           "repetição registrada em sem_mudanca")

        _grava_jsonl(raiz, "dados/dataset-v1.jsonl", ESTADO2)
        r2 = memoria.gravar_retrato(raiz, _dt("2026-11-15"))
        ok(r2["desfecho"] == "gravado"
           and r2["retrato"]["n_fatos"] == 3,
           "retrato 2 gravado com 3 fatos")

        _grava_jsonl(raiz, "dados/dataset-v1.jsonl", ESTADO3)
        r3 = memoria.gravar_retrato(raiz, _dt("2026-12-01"))
        ok(r3["manifesto"]["total_retratos"] == 3,
           "manifesto com 3 retratos")
        ok(r3["manifesto"]["profundidade"] == "2026-11-01",
           "profundidade = data do retrato mais antigo")

        # --- situacao_em: o estado EXATO da data certa ---
        s = memoria.situacao_em(raiz, "Lugar A", "2026-11-10")
        ok(s["status"] == "ok" and s["data_retrato"]
           == "2026-11-01" and len(s["fatos"]) == 1
           and "PODE" in s["fatos"][0]["fato"]
           and "NÃO PODE" not in s["fatos"][0]["fato"],
           "situacao_em(11-10) devolve o estado de 11-01, "
           "nem antes nem depois")
        s = memoria.situacao_em(raiz, "Lugar A", "2026-11-20")
        ok(s["status"] == "ok" and s["data_retrato"]
           == "2026-11-15"
           and "NÃO PODE" in s["fatos"][0]["fato"],
           "situacao_em(11-20) devolve o estado de 11-15")
        s = memoria.situacao_em(raiz, "Lugar A", "2026-10-01")
        ok(s["status"] == "sem_registro",
           "situacao_em antes do 1º retrato = sem_registro")
        s = memoria.situacao_em(raiz, "Lugar Z", "2026-12-01")
        ok(s["status"] == "sem_registro",
           "situacao_em de lugar sem fato = sem_registro")

        # --- quando_mudou: a virada no retrato certo ---
        q = memoria.quando_mudou(raiz, "Lugar A")
        ok(q["status"] == "ok" and q["n_eventos"] == 1
           and q["eventos"][0]["data"] == "2026-11-15"
           and q["eventos"][0]["tipo"]
           == "fato_substituido_entre_retratos",
           "quando_mudou acha a substituição no retrato de "
           "11-15")
        q = memoria.quando_mudou(raiz, "Lugar B")
        ok(q["status"] == "sem_registro",
           "quando_mudou sem mudança gravada = sem_registro")

        # --- desaparecidos: exato nos dois sentidos ---
        d = memoria.desaparecidos(raiz, "2026-11-15",
                                  "2026-12-01")
        ok(d["status"] == "ok"
           and d["desaparecidos"] == ["Lugar B"]
           and d["apareceram"] == [],
           "desaparecidos(11-15→12-01): some Lugar B, "
           "nada aparece")
        d = memoria.desaparecidos(raiz, "2026-11-01",
                                  "2026-11-15")
        ok(d["desaparecidos"] == []
           and d["apareceram"] == ["Lugar C"],
           "desaparecidos(11-01→11-15): aparece Lugar C, "
           "nada some")
        d = memoria.desaparecidos(raiz, "2026-10-01",
                                  "2026-12-01")
        ok(d["status"] == "sem_registro",
           "desaparecidos antes da memória = sem_registro")

        # --- séries de preço sintéticas ---
        _grava(raiz, "indice-vida.json", [
            {"coletado_em": "2026-11-08 10:00 JST",
             "falhas": [],
             "arroz": {"preco_5kg": 2700,
                       "semana": "2026-11-02/2026-11-08",
                       "fonte": "MAFF teste"},
             "combustivel_saitama": {
                 "gasolina_l": 160.0,
                 "levantamento": "2026-11-04",
                 "fonte": "ANRE teste"}},
            {"coletado_em": "2026-11-22 10:00 JST",
             "falhas": [],
             "arroz": {"preco_5kg": 2743,
                       "semana": "2026-11-16/2026-11-22",
                       "fonte": "MAFF teste"},
             "combustivel_saitama": {
                 "gasolina_l": 164.8,
                 "levantamento": "2026-11-18",
                 "fonte": "ANRE teste"}},
        ])
        p = memoria.preco_em(raiz, "arroz_5kg", "2026-11-20")
        ok(p["status"] == "ok" and p["valor"] == 2743
           and p["data_do_registro"] == "2026-11-16",
           "preco_em(11-20) = registro da semana de 11-16")
        p = memoria.preco_em(raiz, "arroz_5kg", "2026-11-10")
        ok(p["status"] == "ok" and p["valor"] == 2700
           and p["data_do_registro"] == "2026-11-02",
           "preco_em(11-10) = registro da semana de 11-02 "
           "(o ≤ data correto)")
        p = memoria.preco_em(raiz, "arroz_5kg", "2026-10-01")
        ok(p["status"] == "sem_registro"
           and p["primeiro_registro"] == "2026-11-02",
           "preco_em antes do 1º registro = sem_registro "
           "com o início da série citado")
        p = memoria.preco_em(raiz, "gasolina_l", "2026-11-30")
        ok(p["status"] == "ok" and p["valor"] == 164.8
           and p["data_do_registro"] == "2026-11-18",
           "preco_em gasolina = levantamento mais recente")
        e = memoria.evolucao(raiz, "arroz_5kg")
        ok(e["status"] == "ok" and e["n_registros"] == 2
           and e["variacao"]["variacao_abs"] == 43
           and e["variacao"]["variacao_pct"] == 1.59,
           "evolucao: 2700 → 2743 = +43 (+1,59%)")

        # --- eventos: flip do vigia com antes→depois ---
        _grava(raiz, "changes.json", [
            {"name": "Lugar A", "url": "https://a.jp/",
             "at": "2026-11-14T09:00:00+09:00",
             "diffs": [{"criterion": "tatuagem",
                        "label": "Pode tatuagem?",
                        "from": "nao_diz", "to": "sim",
                        "quote": "タトゥー可"}]},
        ])
        ev = memoria.derivar_eventos(raiz, _dt("2026-12-02"))
        ok(ev["total_eventos"] == 1
           and ev["eventos"][0]["tipo"] == "veredito_virou"
           and ev["eventos"][0]["antes"] == "nao_diz"
           and ev["eventos"][0]["depois"] == "sim"
           and ev["eventos"][0]["data"] == "2026-11-14",
           "eventos: flip do vigia derivado com "
           "antes→depois e data")
        fontes = {f["arquivo"]: f["status"]
                  for f in ev["fontes"]}
        ok(fontes.get("(log de REVISAO)") == "ausente",
           "eventos: fonte REVISAO declarada ausente, "
           "nunca inventada")
        q = memoria.quando_mudou(raiz, "Lugar A", "tatuagem")
        ok(q["status"] == "ok" and q["n_eventos"] == 1
           and q["eventos"][0]["tipo"] == "veredito_virou",
           "quando_mudou com critério casa o flip do vigia")

        # --- painel: as 3 métricas da memória ---
        painel = qualidade.montar(raiz)
        mets = painel["metricas"]
        for chave in ("memoria_retratos",
                      "memoria_profundidade",
                      "memoria_eventos"):
            m = mets.get(chave) or {}
            ok(m and not m.get("nao_diz")
               and m.get("fonte_arquivo")
               and m.get("data") is not None,
               f"painel: métrica {chave} com valor, fonte "
               "e data")
        ok(mets["memoria_retratos"]["valor"] == 3,
           "painel: memoria_retratos = 3")
        ok(mets["memoria_profundidade"]["valor"]
           == "2026-11-01",
           "painel: memoria_profundidade = 2026-11-01")
        ok(mets["memoria_eventos"]["valor"] == 1,
           "painel: memoria_eventos = 1")

    # --- painel sem arquivos da memória: NÃO DIZ declarado ---
    with tempfile.TemporaryDirectory() as tmp2:
        painel = qualidade.montar(Path(tmp2))
        mets = painel["metricas"]
        for chave in ("memoria_retratos",
                      "memoria_profundidade",
                      "memoria_eventos"):
            ok((mets.get(chave) or {}).get("nao_diz"),
               f"painel sem memória: {chave} = NÃO DIZ "
               "declarado")

    if FALHAS:
        print(f"{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("TODOS OS TESTES DA MEMÓRIA PASSARAM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
