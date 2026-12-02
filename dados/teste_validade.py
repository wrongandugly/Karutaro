#!/usr/bin/env python3
"""Testes offline do robô de validade (dados/validade.py).
Rede nunca (busca e extração são injetadas); olho nunca.

Cobre: estados por idade×janela de cada categoria, janela
conservadora + sinalização pra categoria desconhecida, a classe
de problema sem-data (nunca tratada como fresca), ordenação da
fila (mais vencido primeiro; página alterada pula pra frente),
detecção de página alterada contra assinatura de cache
(modificada acusa, idêntica passa), os motivos honestos de
pagina_alterada null (sem_cache / falha_busca / cap_de_buscas)
e a integração com o painel de qualidade (métricas de validade
com procedência; sem validade.json, NÃO DIZ declarado).
Rodar: python3 -m dados.teste_validade (da raiz do repo).
"""

import json
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dados import qualidade, validade  # noqa: E402

FALHAS = []
HOJE = date(2026, 12, 2)


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def fato(cat, dv, texto="Lugar X — fato de teste", url="http://x.jp/"):
    return {"fato": texto, "categoria": cat, "citacao": "c",
            "fonte": "site oficial (x.jp)", "url": url,
            "data_verificacao": dv}


def main():
    # ---------- janelas e estados ----------
    ok(validade.janela_de("preco_datado") == (30, True),
       "janela de preco_datado é 30 dias")
    ok(validade.janela_de("politica_local") == (180, True),
       "janela de politica_local é 180 dias")
    ok(validade.janela_de("nao_diz") == (180, True),
       "janela de nao_diz é 180 dias (silêncio de fonte vence)")
    ok(validade.janela_de("fato_estacao") == (365, True),
       "janela de fato_estacao é 365 dias")
    ok(validade.janela_de("categoria_x") == (30, False),
       "categoria desconhecida: janela conservadora (30) e "
       "sinalizada como não-conhecida")
    ok(validade.classificar(23, 30) == "fresco"
       and validade.classificar(24, 30) == "vencendo"
       and validade.classificar(29, 30) == "vencendo"
       and validade.classificar(30, 30) == "vencido",
       "fronteiras: fresco < 80% da janela <= vencendo < janela "
       "<= vencido")

    linhas = [
        fato("preco_datado", "2026-11-20"),          # 12d/30 fresco
        fato("preco_datado", "2026-11-05"),          # 27d/30 vencendo
        fato("preco_datado", "2026-10-20",           # 43d/30 vencido
             "Lugar P — preço velho"),
        fato("politica_local", "2026-01-01",         # 335d/180 vencido
             "Lugar Q — política antiga"),
        fato("fato_estacao", "2026-01-01"),          # 335d/365 vencendo
        fato("nao_diz", "2026-11-29"),               # fresco
        fato("categoria_x", "2026-11-20"),           # 12d/30 fresco
        fato("preco_datado", None, "Lugar S — sem data"),
        fato("politica_local", "2026-13-40", "Lugar T — data podre"),
    ]
    v = validade.varrer(linhas, HOJE)
    ok(v["total_fatos"] == 9,
       "varredura conta todos os fatos (vencido não é apagado)")
    ok(v["contagens"] == {"fresco": 3, "vencendo": 2, "vencido": 2,
                          "sem_data_verificacao": 2},
       f"contagens por estado certas: {v['contagens']}")
    ok(v["pct_dentro_da_validade"] == round(100 * 5 / 7, 1),
       "% dentro da validade sai dos fatos COM data (5/7)")
    ok(v["categorias_desconhecidas"] == ["categoria_x"],
       "categoria desconhecida aparece sinalizada no relatório")
    ok(v["por_categoria"]["categoria_x"]["categoria_conhecida"]
       is False
       and v["por_categoria"]["categoria_x"]["janela_dias"] == 30,
       "por_categoria registra janela conservadora da desconhecida")
    ok(len(v["sem_data_verificacao"]) == 2
       and all(i["categoria"] for i in v["sem_data_verificacao"]),
       "sem-data é classe de problema própria, listada")
    ok(all(i["fato"] not in ("Lugar S — sem data",
                             "Lugar T — data podre")
           for i in v["fila"]),
       "fato sem data NÃO entra na fila nem vira fresco silencioso")
    ok(v["fato_mais_antigo"]["data_verificacao"] == "2026-01-01",
       "fato mais antigo identificado pela data de verificação")

    # ---------- ordenação da fila ----------
    ok([i["fato"] for i in v["fila"]] == [
        "Lugar Q — política antiga", "Lugar P — preço velho"],
       "fila ordenada pelo mais vencido primeiro (155 > 13 dias)")
    ok(v["fila"][1]["dias_vencido"] == 13,
       "dias_vencido = idade - janela")

    # ---------- detecção de página alterada ----------
    payload_a = [["かつら", "http://a.jp/", "かつら"]]
    payload_b = [["かつら", "http://b.jp/", "かつら"],
                 ["みわ", "http://c.jp/", "みわ"]]
    cache = {
        "http://portal.jp/mapa": {
            "fetched_at": "2026-11-30T00:00:00+00:00",
            "sha": validade.assinatura_payload(payload_a),
            "data": payload_a},
        "http://portal.jp/igual": {
            "fetched_at": "2026-11-30T00:00:00+00:00",
            "sha": validade.assinatura_payload(payload_a),
            "data": payload_a},
    }

    def item(url, dias=10, texto=None):
        return {"fato": texto or f"Fato de {url}",
                "categoria": "politica_local", "fonte": "portal",
                "url": url, "data_verificacao": "2026-01-01",
                "dias_vencido": dias, "_janela": 180,
                "pagina_alterada": None, "pagina_motivo": None}

    fila = [item("http://portal.jp/mapa", dias=10, texto="mudou"),
            item("http://portal.jp/igual", dias=99, texto="igual"),
            item("http://fora.jp/pagina", dias=50, texto="sem cache")]
    res = validade.detectar_paginas(
        fila, cache,
        buscar_html=lambda u: "<html>vivo</html>",
        extrair=lambda h, u: (payload_b if u.endswith("mapa")
                              else payload_a),
        dormir=lambda s: None)
    por_texto = {i["fato"]: i for i in fila}
    ok(por_texto["mudou"]["pagina_alterada"] is True,
       "página com payload diferente do cache acusa alterada")
    ok(por_texto["igual"]["pagina_alterada"] is False,
       "página idêntica ao cache passa como inalterada")
    ok(por_texto["sem cache"]["pagina_alterada"] is None
       and por_texto["sem cache"]["pagina_motivo"] == "sem_cache",
       "sem cache: pagina_alterada null com motivo, nunca chute")
    ok(fila[0]["fato"] == "mudou",
       "página alterada pula pra frente da fila (antes do mais "
       "vencido inalterado)")
    ok(res["verificadas"] == 2 and res["alteradas"] == 1
       and res["inalteradas"] == 1 and res["sem_cache"] == 1,
       f"resumo da detecção confere: {res}")

    def busca_quebrada(u):
        raise ConnectionError("rede caiu")

    fila2 = [item("http://portal.jp/mapa")]
    res2 = validade.detectar_paginas(
        fila2, cache, buscar_html=busca_quebrada,
        extrair=lambda h, u: payload_a, dormir=lambda s: None)
    ok(fila2[0]["pagina_alterada"] is None
       and fila2[0]["pagina_motivo"].startswith("falha_busca"),
       "falha de busca: null com o motivo gravado")
    ok(res2["falha_busca"] == 1, "falha de busca contada no resumo")

    fila3 = [item("http://portal.jp/mapa", texto="um"),
             item("http://portal.jp/igual", texto="dois")]
    res3 = validade.detectar_paginas(
        fila3, cache, buscar_html=lambda u: "h",
        extrair=lambda h, u: payload_a, cap=1,
        dormir=lambda s: None)
    por_fato3 = {i["fato"]: i for i in fila3}
    ok(res3["verificadas"] == 1 and res3["cap_excedido"] == 1
       and por_fato3["dois"]["pagina_motivo"] == "cap_de_buscas",
       "teto de buscas: o excedente fica null com motivo cap")

    # ---------- montar() ponta a ponta + painel ----------
    with tempfile.TemporaryDirectory() as td:
        raiz = Path(td)
        (raiz / "dados").mkdir(parents=True)
        (raiz / "dados" / "dataset-v1.jsonl").write_text(
            "\n".join(json.dumps(l, ensure_ascii=False)
                      for l in linhas), encoding="utf-8")
        (raiz / "cache-portais.json").write_text(
            json.dumps(cache, ensure_ascii=False), encoding="utf-8")
        rel = validade.montar(raiz, hoje=HOJE,
                              buscar_html=lambda u: "h",
                              extrair=lambda h, u: payload_a)
        ok(rel["total_fatos"] == 9
           and rel["contagens"]["vencido"] == 2
           and len(rel["fila_revisita"]) == 2,
           "montar() ponta a ponta: contagens e fila conferem")
        ok(all(set(i) == {"fato", "categoria", "fonte", "url",
                          "data_verificacao", "dias_vencido",
                          "pagina_alterada", "pagina_motivo"}
               for i in rel["fila_revisita"]),
           "item da fila tem exatamente os campos do contrato")
        ok("errado" not in rel["regra"].replace("NUNCA 'errado'", ""),
           "a regra de linguagem está no relatório: vencido é "
           "precisa revisitar, nunca 'errado'")

        (raiz / "dados" / "validade.json").write_text(
            json.dumps(rel, ensure_ascii=False), encoding="utf-8")
        painel = qualidade.montar(raiz)
        mets = painel["metricas"]
        ok(mets["validade_dentro_pct"]["valor"]
           == rel["pct_dentro_da_validade"],
           "painel ganha o % dentro da validade, do validade.json")
        ok(mets["validade_vencidos"]["valor"] == 2
           and mets["validade_fila_revisita"]["valor"] == 2
           and mets["validade_fato_mais_antigo"]["valor"]
           == "2026-01-01",
           "painel ganha vencidos, fila e fato mais antigo")
        ok(qualidade.validar_painel(painel) == [],
           "painel com métricas de validade passa no portão")

    with tempfile.TemporaryDirectory() as td:
        raiz = Path(td)
        (raiz / "dados").mkdir(parents=True)
        painel = qualidade.montar(raiz)
        mets = painel["metricas"]
        ok(mets["validade_dentro_pct"].get("nao_diz") is True
           and qualidade.validar_painel(painel) == [],
           "sem validade.json: métricas de validade são NÃO DIZ "
           "declarado e o portão passa")

    print()
    if FALHAS:
        print(f"{len(FALHAS)} FALHA(S): {FALHAS}")
        return 1
    print("TODOS OS TESTES DO ROBÔ DE VALIDADE PASSARAM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
