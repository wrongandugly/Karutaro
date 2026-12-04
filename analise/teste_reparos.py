#!/usr/bin/env python3
"""Testes dos reparos SAFE-REPAIRS 2026-12-02 (família ANÁLISE).

Cobre B10, B22, B24 (código), B25, B37 (visibilidade) e B38
(save incremental). Trechos sintéticos, zero rede: toda busca
é monkeypatchada. Rodar: python3 -m analise.teste_reparos
(da raiz do repo).
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analise.motor import busca, colhedor, localizador, processa, rubrica  # noqa: E402

OKS = []


def check(nome, cond):
    assert cond, f"FALHOU: {nome}"
    OKS.append(nome)
    print("ok", nome)


ERRO_JALAN = ("<html><head><title>ただいまアクセスしにくい状況が"
              "発生しております</title></head><body>"
              + "ただいまアクセスしにくい状況が発生しております " * 60
              + "</body></html>")

RANKING_UM = """
<article class="jlnpc-ranking__casette">
<h4 class="jlnpc-ranking__casette__title"><a href="/yad999999/">テスト宿A</a></h4>
<p class="jlnpc-ranking__casette__score">4.5</p>
<p class="jlnpc-ranking__casette__headPrice"><span>最安料金(税込)</span>
<span><strong>10,000円～</strong><span>/人</span></span></p></article>
"""


def t_b10():
    check("B10 bloqueada reconhece erro 200",
          busca._bloqueada(ERRO_JALAN, 200) is True)
    check("B10 pagina legitima nao bloqueia",
          busca._bloqueada("<html><title>テスト温泉 やど</title>"
                           "天然温泉の宿です</html>", 200) is False)
    check("B10 nome_suspeito pega titulo-erro",
          busca.nome_suspeito(
              "ただいまアクセスしにくい状況が発生しております") is not None)
    check("B10 nome_suspeito aceita nome real",
          busca.nome_suspeito("創業大正十五年 蓼科 親湯温泉") is None)
    # caminho Jina: HTML renderizado de erro -> BuscaFalhou
    orig_get, orig_int = busca._get, busca.INTERVALO
    busca.INTERVALO = 0
    try:
        busca._get = lambda url, headers=None, timeout=60: (200, ERRO_JALAN)
        try:
            busca._via_jina("https://www.jalan.net/yad331396/")
            levantou = False
        except busca.BuscaFalhou:
            levantou = True
        check("B10 jina devolve erro -> BuscaFalhou", levantou)
        # caminho direto (usar_jina=False): erro 200 -> BuscaFalhou
        with tempfile.TemporaryDirectory() as td:
            orig_cache = busca.CACHE
            busca.CACHE = Path(td)
            try:
                busca.buscar("https://example.com/yad1", usar_jina=False)
                levantou = False
            except busca.BuscaFalhou:
                levantou = True
            finally:
                busca.CACHE = orig_cache
        check("B10 direto devolve erro -> BuscaFalhou", levantou)
    finally:
        busca._get, busca.INTERVALO = orig_get, orig_int
    # processa: nome colhido = página de erro -> ESTACIONA, sem pontuar
    orig_buscar = busca.buscar
    try:
        busca.buscar = lambda url, usar_jina=True: {
            "texto": ERRO_JALAN, "via": "sintetico", "url": url}
        lugar = {"id": "sintetico", "jalan_id": "331396",
                 "nome": "親湯温泉", "nome_curto": "親湯温泉",
                 "tipo": "ryokan", "area": "蓼科"}
        try:
            processa.processar(lugar, None, "hospedagem", {}, {})
            levantou = False
        except processa.LugarEstacionado as e:
            levantou = "página de erro" in str(e)
        check("B10 processa estaciona nome-erro antes de pontuar", levantou)
    finally:
        busca.buscar = orig_buscar


def t_b22():
    def quarto(fatos):
        s = rubrica.pontuar_hotel(fatos, None, None)
        return next(x for x in s if x["nome"] == "部屋・朝食")
    so_dryer = {"jalan": {}, "preco_min_pessoa": None,
                "amenidades_canonicas": {"dryer": {"tem": True}}}
    check("B22 dryer sozinho tem=True -> NAO DIZ",
          quarto(so_dryer)["valor"] is None)
    so_dryer_f = {"jalan": {}, "preco_min_pessoa": None,
                  "amenidades_canonicas": {"dryer": {"tem": False}}}
    check("B22 dryer sozinho tem=False -> NAO DIZ",
          quarto(so_dryer_f)["valor"] is None)
    nucleo = ["toothbrush", "bath_towel", "hand_towel", "yukata",
              "dryer", "shampoo", "rinse", "body_soap", "washlet",
              "duvet", "comb_brush", "razor"]
    cheio = {"jalan": {}, "preco_min_pessoa": None,
             "amenidades_canonicas": {k: {"tem": True} for k in nucleo}}
    check("B22 nucleo completo continua 5.0", quarto(cheio)["valor"] == 5.0)
    metade = {"jalan": {}, "preco_min_pessoa": None,
              "amenidades_canonicas": {k: {"tem": True}
                                       for k in nucleo[:6]}}
    check("B22 metade do nucleo passa no portao",
          quarto(metade)["valor"] == 5.0)
    # regressão Yorozuya (ficha real gravada): 湯4.2 tatuagem3.5 custo3.0
    # ATUALIZADO 2026-12-03 (diagnóstico do vigia de código): o custo
    # esperado era 3.0 quando a suíte nasceu (2026-12-02), mas a banda
    # gravada na ficha mudou legitimamente na re-corrida do analista
    # chubu minutos depois: um preço do top-10 do ranking Jalan caiu
    # de 14.050 para 7.450, a mediana foi de 15.625 para 14.650 e a
    # razão r = 25.000/14.650 = 1,71 cruzou a faixa de 1,70 da
    # rubrica (base 2.0 -> 1.0); com os ajustes +0,5 (貸切風呂) e
    # +0,5 (駐車場無料), o custo correto é 2.0 — é o valor gravado
    # em fatos/chubu/yorozuya.json e publicado na página. O custo é
    # volátil por desenho (depende da mediana viva do ranking): se o
    # analista regenerar a banda, atualizar esta expectativa junto,
    # conferindo a conta na regra gravada da própria ficha.
    # ATUALIZADO 2026-12-04 (diagnóstico do vigia de código, 2ª vez):
    # a banda mudou legitimamente DE NOVO na re-corrida do analista
    # chubu de 2026-12-03 23:32 JST (commit f768163) — 3 minutos
    # depois do ajuste anterior deste teste (def1b51, 23:29 JST). O
    # preço de 7.450 (o mesmo que tinha caído de 14.050) SAIU do
    # top-10 do ranking Jalan da área e entrou um de 12.485; a
    # mediana foi de 14.650 para 14.842,5 e a razão
    # r = 25.000/14.842,5 = 1,68 recruzou a faixa de 1,70, agora
    # para baixo (base 1.0 -> 2.0); com os ajustes +0,5 (貸切風呂)
    # e +0,5 (駐車場無料), o custo correto volta a ser 3.0 — motor,
    # ficha gravada e página publicada concordam em 3.0 (recomputado
    # no diagnóstico de 2026-12-04). Mesma lição: custo volátil por
    # desenho; a expectativa acompanha a banda gravada na ficha.
    base = Path(__file__).resolve().parent
    d = json.loads((base / "fatos" / "chubu" / "yorozuya.json")
                   .read_text(encoding="utf-8"))
    rak = d["ota"]["rakuten"] or {}
    fatos = {"jalan": d["ota"]["jalan"], "rakuten": d["ota"]["rakuten"],
             "preco_min_pessoa": d["preco_min_pessoa"],
             "higaeri": rak.get("higaeri"), "cultural": True}
    vals = {s["nome"]: s["valor"]
            for s in rubrica.pontuar_hospedagem(d["ficha"], fatos,
                                                d["banda"])}
    check("B22 regressao Yorozuya 湯 4.2", vals["湯の実力"] == 4.2)
    check("B22 regressao Yorozuya tatuagem 3.5",
          vals["タトゥー対応"] == 3.5)
    check("B22 regressao Yorozuya custo 3.0",
          vals["コストパフォーマンス"] == 3.0)


def t_b24():
    lugar = {"id": "t", "nome": "テスト宿 本館", "nome_curto": "テスト宿",
             "area": "テスト温泉・長野県山ノ内町"}
    chaves = localizador._palavras_chave(
        {"nome": "よろづや", "nome_curto": "よろづや",
         "area": "長野県山ノ内町 湯田中温泉"})
    check("B24 nome_curto fora das chaves de area",
          "よろづや" not in chaves)
    orig = localizador.busca.buscar
    try:
        localizador.busca.buscar = lambda url, usar_jina=True: {
            "texto": RANKING_UM, "via": "sintetico", "url": url}
        cand_outra, _ = localizador._varre_jalan(
            lugar, localizador._palavras_chave(lugar),
            [("https://www.jalan.net/ranking/onsen/OUTRA.html",
              "蓼科温泉・長野県茅野市")])
        check("B24 homonimo em ranking de OUTRA area nao confirma",
              cand_outra == [])
        cand_propria, _ = localizador._varre_jalan(
            lugar, localizador._palavras_chave(lugar),
            [("https://www.jalan.net/ranking/onsen/PROPRIA.html",
              "湯田中温泉・長野県山ノ内町")])
        check("B24 hit na PROPRIA area confirma",
              len(cand_propria) == 1
              and cand_propria[0]["jalan_id"] == "999999")
    finally:
        localizador.busca.buscar = orig


def t_b25():
    p = {"slug": "x", "estado": "pendente"}
    colhedor._registra_falha(p, RuntimeError("429 passageiro"))
    check("B25 falha transitoria volta a pendente",
          p["estado"] == "pendente" and p["tentativas"] == 1)
    colhedor._registra_falha(p, RuntimeError("429 de novo"))
    check("B25 2a falha segue pendente", p["estado"] == "pendente"
          and p["tentativas"] == 2)
    colhedor._registra_falha(p, RuntimeError("500"))
    check("B25 3a falha estaciona com motivo",
          p["estado"] == "estacionado" and "3x" in p["motivo"]
          and "500" in p["motivo"])
    claims = [
        {"spec": "pitch_mm", "valor": 1000, "trecho": "a",
         "escopo": "alvo"},
        {"spec": "pitch_mm", "valor": 1100, "trecho": "b",
         "escopo": "alvo"},
    ]
    _sel, conf = colhedor._seleciona_da_fonte(claims)
    check("B25 fonte contraditoria gera conflito interno", len(conf) == 1)
    duv = colhedor._duvidas_de_conflitos_internos(
        [{"nome_curto": "Wikipedia", "url": "https://ja.wikipedia.org/x",
          "conflitos_internos": conf}], "Veículo X", "slug-x")
    check("B25 conflito interno vira entrada de duvidas",
          len(duv) == 1 and duv[0]["tipo"] == "conflito_interno"
          and duv[0]["spec"] == "pitch_mm"
          and duv[0]["veiculo"] == "Veículo X")


PROP_SINTETICA = """
<html><head><title>テスト温泉 やど - 宿泊予約は＜じゃらんnet＞</title></head>
<body>
<table class="shisetsu-amenityspec_body jlnpc-table-basic-layout"><tbody>
<tr><td>○</td><td>ドライヤー</td><td>○</td><td>謎の新設備</td></tr>
</tbody></table>
<div>温泉 天然温泉 掛け流し 露天風呂 あり その他の風呂施設 サウナ 内湯
貸切風呂をご希望のお客様はプライベートSPAをご利用ください</div>
<div>パーキング 有り（無料）</div>
</body></html>
"""


def t_b37():
    n = processa._conta_rotulos_instalacao(
        "大浴場とサウナと露天風呂のある宿。Wi-Fiあり。")
    check("B37 conta rotulos de instalacao encontrados", n == 4)
    check("B37 texto vazio conta 0",
          processa._conta_rotulos_instalacao("") == 0)
    # integração: a auditoria carrega as contagens de visibilidade
    orig = busca.buscar
    try:
        busca.buscar = lambda url, usar_jina=True: {
            "texto": PROP_SINTETICA, "via": "sintetico", "url": url}
        lugar = {"id": "sintetico", "jalan_id": "111111",
                 "nome": "テスト温泉 やど", "nome_curto": "テスト宿",
                 "tipo": "ryokan", "area": "テスト"}
        auditoria, _pagina = processa.processar(
            lugar, None, "hospedagem", {}, {})
        vis = auditoria["visibilidade"]
        check("B37 auditoria registra picto desconhecido",
              vis["picto_desconhecidos"] == 1)
        check("B37 auditoria registra rotulos instalacao nao tratados",
              vis["rotulos_instalacao_encontrados_nao_tratados"] >= 3)
    finally:
        busca.buscar = orig


def t_b38():
    from analise.escritores import escritor
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        (base / "filas").mkdir(parents=True)
        (base / "filas" / "teste.json").write_text(json.dumps(
            {"lugares": [{"id": f"l{i}", "nome": f"L{i}",
                          "nome_curto": f"L{i}", "tipo": "ryokan"}
                         for i in range(5)]}, ensure_ascii=False),
            encoding="utf-8")
        orig_base, orig_proc = escritor.BASE, escritor.processa.processar
        orig_argv = sys.argv
        import os
        orig_lote = os.environ.get("ANALISTA_LOTE")
        os.environ["ANALISTA_LOTE"] = "10"
        chamadas = {"n": 0}

        def falso(lugar, ficha, modo, rankings, areas, conjunto=None):
            chamadas["n"] += 1
            if chamadas["n"] > 2:
                raise RuntimeError("morte simulada do job")
            return ({"id": lugar["id"], "ota": {}, "visibilidade": {
                "rotulos_instalacao_encontrados_nao_tratados": 2,
                "picto_desconhecidos": 1}}, "<html>ok</html>")

        try:
            escritor.BASE = base
            escritor.processa.processar = falso
            sys.argv = ["escritor", "--shard", "teste"]
            try:
                escritor.main()
                morreu = False
            except RuntimeError:
                morreu = True
            check("B38 corrida simulada morre no 3o lugar", morreu)
            estado = json.loads((base / "estado" / "teste.json")
                                .read_text(encoding="utf-8"))
            check("B38 estado incremental ja tem os 2 feitos",
                  sorted(estado["feitos"]) == ["l0", "l1"])
            check("B38 paginas dos 2 ja estao no disco",
                  (base / "paginas" / "teste" / "l0.html").exists()
                  and (base / "paginas" / "teste" / "l1.html").exists())
            check("B38 fatos dos 2 ja estao no disco",
                  (base / "fatos" / "teste" / "l0.json").exists()
                  and (base / "fatos" / "teste" / "l1.json").exists())
        finally:
            escritor.BASE, escritor.processa.processar = orig_base, orig_proc
            sys.argv = orig_argv
            if orig_lote is None:
                os.environ.pop("ANALISTA_LOTE", None)
            else:
                os.environ["ANALISTA_LOTE"] = orig_lote


def main():
    t_b10()
    t_b22()
    t_b24()
    t_b25()
    t_b37()
    t_b38()
    print(f"\n{len(OKS)} verificacoes OK (reparos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
