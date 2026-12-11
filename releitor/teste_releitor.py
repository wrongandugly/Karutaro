#!/usr/bin/env python3
"""Suíte do releitor de frescor — fixtures, zero rede.
Rodar: python3 -m releitor.teste_releitor (da raiz do repo)."""
import json
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from releitor import releitor  # noqa: E402

FALHAS = []
HOJE = date(2026, 12, 11)


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def cand(**kw):
    base = {"fato": "Lugar X — entrada ¥1,000", "categoria":
            "preco_datado", "fonte": "site oficial (x.jp)",
            "url": "http://x.jp/", "data_verificacao": "2026-11-01",
            "citacao": None, "estado": "vencido", "dias_vencido": 10,
            "pagina_alterada": None}
    base.update(kw)
    return base


def main():
    # ---------- normalização e valores ----------
    ok(releitor.valores_iene("大人 ￥１，０００円 子供 ¥500 ¥500")
       == [1000, 500],
       "valores ¥: largura cheia e repetição tratados")
    ok("入館料 ¥1,000" in releitor.normalizar(
        "<p>入館料&nbsp;<b>¥1,000</b></p>"),
        "normalizar tira tags e resolve entidade")

    # ---------- julgamento por âncora ----------
    p = releitor.julgar(cand(), "<html>入館料 ¥1,000 です</html>",
                        HOJE)
    ok(p["veredito"] == "confirmar"
       and p["proposta"]["data_verificacao"] == "2026-12-11",
       "valor ¥ presente: proposta de confirmar com data nova")
    p = releitor.julgar(cand(), "入館料 ¥1,200 に改定", HOJE)
    ok(p["veredito"] == "revisar_valor"
       and p["evidencia"]["valores_na_pagina"] == [1200]
       and "proposta" not in p,
       "valor sumiu e há outro: revisar_valor com evidência, "
       "sem escolher valor novo por regra")
    p = releitor.julgar(cand(), "営業時間 9時から17時", HOJE)
    ok(p["veredito"] == "nao_diz" and "ausentes" in p["motivo"],
       "valor ausente e página sem ¥: NÃO DIZ com motivo")
    p = releitor.julgar(cand(fato="Lugar X — aceita tatuagem"),
                        "タトゥー可 ¥800", HOJE)
    ok(p["veredito"] == "nao_diz"
       and p["motivo"].startswith("sem_ancora"),
       "sem citação e sem ¥: NÃO DIZ sem_ancora, nunca chute")
    p = releitor.julgar(
        cand(citacao="刺青のある方はご入浴いただけません"),
        "<div>刺青のある方はご入浴いただけません</div>", HOJE)
    ok(p["veredito"] == "confirmar" and p["ancora"] == "citacao",
       "citação verbatim presente: confirmar pela citação")
    p = releitor.julgar(cand(citacao="刺青のある方は不可"),
                        "どなたでもご利用いただけます", HOJE)
    ok(p["veredito"] == "nao_diz" and "ausente" in p["motivo"],
       "citação ausente: NÃO DIZ, não confirma por ausência")
    p = releitor.julgar(dict(cand(), erro_busca="busca_falhou: 403"),
                        None, HOJE)
    ok(p["veredito"] == "nao_diz"
       and p["motivo"] == "busca_falhou: 403",
       "busca falhou: NÃO DIZ com o motivo da escada")

    # ---------- ordenação: preço velho primeiro ----------
    fila = [cand(fato="política", categoria="politica_local",
                 dias_vencido=99),
            cand(fato="preço novo vencido", dias_vencido=1),
            cand(fato="preço velho", dias_vencido=40)]
    ok([c["fato"] for c in releitor.ordenar(fila)]
       == ["preço velho", "preço novo vencido", "política"],
       "ordenação: preco_datado primeiro, mais vencido antes")

    # ---------- releitura: teto, reuso de URL, falha ----------
    chamadas = []

    def busca_falsa(url):
        chamadas.append(url)
        if "quebrada" in url:
            raise RuntimeError("bloqueio_403")
        return "入館料 ¥1,000"

    lote = [cand(fato=f"f{i} ¥1,000", url=f"http://x{i}.jp/")
            for i in range(3)]
    lote.append(cand(fato="mesma página ¥1,000", url="http://x0.jp/"))
    lote.append(cand(fato="quebrada ¥1,000", url="http://quebrada.jp/"))
    props, n = releitor.reler(lote, HOJE, cap=3, buscar=busca_falsa)
    ok(n == 3 and len(chamadas) == 3,
       "teto de chamadas por corrida respeitado")
    ok(sum(1 for p in props if p["motivo"] == "cap_excedido") == 1,
       "acima do teto vira NÃO DIZ cap_excedido, não some")
    ok(sum(1 for p in props if p["veredito"] == "confirmar") == 4,
       "URL repetida reusa a mesma busca (2 fatos, 1 chamada)")
    props, _ = releitor.reler(
        [cand(url="http://quebrada.jp/")], HOJE, cap=5,
        buscar=busca_falsa)
    ok(props[0]["veredito"] == "nao_diz"
       and "bloqueio_403" in props[0]["motivo"],
       "exceção da escada vira NÃO DIZ registrado")
    props, n = releitor.reler([cand(url=None)], HOJE, buscar=busca_falsa)
    ok(props[0]["motivo"] == "sem_url" and n == 0,
       "fato sem URL: NÃO DIZ sem_url, zero chamada")

    # ---------- candidatos: validade pública e dataset ----------
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        (raiz / "dados").mkdir()
        (raiz / "dados" / "validade.json").write_text(json.dumps(
            {"fila_revisita": [{
                "fato": "Lugar P — ¥800", "categoria": "preco_datado",
                "fonte": "oficial", "url": "http://p.jp/",
                "data_verificacao": "2026-10-01",
                "dias_vencido": 41, "pagina_alterada": True}]}),
            encoding="utf-8")
        lista, lim = releitor.candidatos_da_validade(raiz)
        ok(len(lista) == 1 and lista[0]["estado"] == "vencido"
           and lim is None,
           "fila pública vira candidato vencido")
        ds, lim = releitor.candidatos_do_dataset(raiz, HOJE)
        ok(ds is None and "fora do checkout" in lim,
           "dataset ausente: limitação declarada, não chute")
        linhas = [
            {"fato": "preço vencendo ¥500", "categoria":
             "preco_datado", "fonte": "o", "url": "http://a.jp/",
             "data_verificacao": "2026-11-14", "citacao": "¥500"},
            {"fato": "preço fresco ¥500", "categoria":
             "preco_datado", "fonte": "o", "url": "http://b.jp/",
             "data_verificacao": "2026-12-10", "citacao": "¥500"},
            {"fato": "política vencida", "categoria":
             "politica_local", "fonte": "o", "url": "http://c.jp/",
             "data_verificacao": "2026-01-01", "citacao": "x"},
            {"fato": "sem data", "categoria": "preco_datado",
             "fonte": "o", "url": "http://d.jp/",
             "data_verificacao": None, "citacao": "x"},
        ]
        (raiz / "dados" / "dataset-v1.jsonl").write_text(
            "\n".join(json.dumps(x, ensure_ascii=False)
                      for x in linhas), encoding="utf-8")
        ds, lim = releitor.candidatos_do_dataset(raiz, HOJE)
        estados = {c["fato"]: c["estado"] for c in ds}
        ok(estados == {"preço vencendo ¥500": "vencendo",
                       "política vencida": "vencido"},
           "dataset local: vencendo (>=80% da janela) e vencido "
           "entram; fresco e sem-data ficam fora")
        ok(all(c["citacao"] for c in ds),
           "dataset local traz a citação-âncora")

        # ---------- corrida completa em modo seguro ----------
        (raiz / "dados" / "dataset-v1.jsonl").unlink()
        rc = releitor.main(raiz=raiz, hoje=HOJE, cap=5,
                           buscar=lambda u: "入館料 ¥800")
        props = json.loads((raiz / "releitor" / "propostas.json")
                           .read_text(encoding="utf-8"))
        estado = json.loads((raiz / "releitor" / "estado.json")
                            .read_text(encoding="utf-8"))
        ok(rc == 0 and props["modo"] == "seguro_propostas"
           and props["propostas"][0]["veredito"] == "confirmar"
           and estado["pendentes"] == 1,
           "corrida grava propostas/estado em modo seguro")
        ok((raiz / "releitor" / "relatorio.md").exists()
           and "não reescreve o banco" in
           (raiz / "releitor" / "relatorio.md")
           .read_text(encoding="utf-8"),
           "relatório declara o modo seguro")
        # fila vazia: relatório verde, zero pendente
        (raiz / "dados" / "validade.json").write_text(
            json.dumps({"fila_revisita": []}), encoding="utf-8")
        releitor.main(raiz=raiz, hoje=HOJE,
                      buscar=lambda u: "nunca chamado")
        estado = json.loads((raiz / "releitor" / "estado.json")
                            .read_text(encoding="utf-8"))
        ok(estado["pendentes"] == 0 and estado["chamadas"] == 0,
           "fila vazia: zero chamada, zero pendente")

    print(f"\n{'SUÍTE VERDE' if not FALHAS else 'FALHAS: ' + str(FALHAS)}")
    return 1 if FALHAS else 0


if __name__ == "__main__":
    raise SystemExit(main())
