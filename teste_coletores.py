#!/usr/bin/env python3
"""Testes dos COLETORES (Karutaro) — suite nova, 2026-12-02.

Nasce com os reparos B6/B7/B16/B17/B18/B34 da auditoria da frota
(biblioteca/pesquisas/2026-12-02-auditoria-frota.md). Tudo SINTETICO:
nenhuma chamada de rede (e-Stat/ANRE/MAFF/MLIT/FIRMS/OpenSky) — as
fontes sao substituidas por dublês locais em cada teste.

Rodar: python3 teste_coletores.py (da raiz do repo). Exit != 0 se
qualquer teste falhar.
"""
import copy
import importlib.util
import json
import os
import sys
import tempfile
import types
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
FALHAS = []


def carrega(nome_arquivo, nome_modulo):
    spec = importlib.util.spec_from_file_location(
        nome_modulo, RAIZ / nome_arquivo)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome_modulo] = mod
    spec.loader.exec_module(mod)
    return mod


vida = carrega("coleta-vida.py", "coleta_vida")
estat = carrega("coleta-estat.py", "coleta_estat")
varejo = carrega("coleta-varejo.py", "coleta_varejo")
casas = carrega("coleta-casas.py", "coleta_casas")
coleta = carrega("coleta.py", "coleta_cx5")
ceu = carrega("ceu.py", "ceu")


@contextmanager
def tmp_cwd():
    anterior = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            yield Path(d)
        finally:
            os.chdir(anterior)


@contextmanager
def env(**kw):
    salvo = {k: os.environ.get(k) for k in kw}
    for k, v in kw.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    try:
        yield
    finally:
        for k, v in salvo.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def teste(nome):
    def deco(fn):
        try:
            fn()
            print("PASS %s" % nome)
        except Exception as e:
            FALHAS.append((nome, e))
            print("FAIL %s: %s: %s" % (nome, type(e).__name__, e))
        return fn
    return deco


def entrada_vida_completa():
    return {
        "coletado_em": "2026-12-01 10:00 JST", "falhas": [],
        "arroz": {"preco_5kg": 2800, "semana": "2026-11-23/2026-11-29",
                  "marca_5kg": 2850, "mistura_5kg": 2600},
        "combustivel_saitama": {
            "gasolina_l": 168.0, "diesel_l": 156.0, "lampiao_18l": 2550.0,
            "haioku_l": 179.0, "lampiao_entrega_18l": 2800.0,
            "levantamento": "2026-11-30"},
    }


# ---------------- B6 (coleta-vida) ----------------

@teste("B6a preco fora da faixa e recusado em voz alta")
def _():
    with tmp_cwd():
        e = entrada_vida_completa()
        e["combustivel_saitama"]["gasolina_l"] = 999.0  # faixa 100..300
        fora = vida.validar_precos(e)
        assert fora and fora[0][0] == "gasolina_l", fora
        assert e["combustivel_saitama"] is None, "bloco com preco trocado nao pode ficar"
        assert any("PRECO RECUSADO" in f for f in e["falhas"]), e["falhas"]
        e2 = entrada_vida_completa()
        e2["arroz"]["preco_5kg"] = 50000
        assert vida.validar_precos(e2), "arroz fora da faixa tem que recusar"
        assert e2["arroz"] is None


@teste("B6b planilha ANRE com colunas reordenadas mapeia pelo cabecalho")
def _():
    with tmp_cwd():
        vida.AVISOS.clear()
        cab = [None, "都道府県", None, "軽油", None, "灯油",
               None, "レギュラーガソリン", None, "ハイオク", None, "灯油"]
        vazio = [None] * 12
        datas = [None] * 12
        datas[7] = datetime(2026, 11, 30)  # data na coluna da gasolina (idx 7)
        saitama = [None, "埼玉", None, 140.0, None, 2400.0,
                   None, 170.0, None, 185.0, None, 2600.0]
        linhas = [cab, vazio, vazio, vazio, vazio, datas, saitama]
        r = vida._saitama_de_linhas(linhas)
        assert r["gasolina_l"] == 170.0, r
        assert r["diesel_l"] == 140.0, r
        assert r["haioku_l"] == 185.0, r
        assert r["lampiao_18l"] == 2400.0, r
        assert r["lampiao_entrega_18l"] == 2600.0, r
        assert r["levantamento"] == "2026-11-30", r


@teste("B6c recoleta que falhou nao sobrescreve a semana gravada")
def _():
    with tmp_cwd():
        gravada = entrada_vida_completa()
        gravada["indice"] = {"cesta": 100.0}
        caderno = [copy.deepcopy(gravada)]
        antes = copy.deepcopy(caderno[0])
        # recoleta da MESMA semana: combustivel falhou (None)
        entrada = {"coletado_em": "2026-12-02 10:00 JST",
                   "falhas": ["combustivel: boom sintetico"],
                   "arroz": dict(gravada["arroz"]),
                   "combustivel_saitama": None}
        vida.atualiza_caderno(caderno, entrada)
        assert len(caderno) == 1, "recoleta parcial nao pode virar linha nova"
        assert caderno[0]["arroz"] == antes["arroz"]
        assert caderno[0]["combustivel_saitama"] == antes["combustivel_saitama"]
        assert caderno[0]["indice"] == antes["indice"]


# ---------------- B7 (coleta-vida) ----------------

@teste("B7 fonte faltante: cesta=null + falha na linha; completa: cesta calculada")
def _():
    with tmp_cwd():
        caderno = []
        parcial = entrada_vida_completa()
        parcial["combustivel_saitama"] = None
        parcial["falhas"] = ["combustivel: fonte sintetica falhou"]
        vida.atualiza_caderno(caderno, parcial)
        assert caderno[0]["indice"]["cesta"] is None, caderno[0]["indice"]
        assert caderno[0]["falhas"], "a falha tem que estar registrada na linha"
        caderno2 = []
        vida.atualiza_caderno(caderno2, entrada_vida_completa())
        assert caderno2[0]["indice"]["cesta"] == 100.0, caderno2[0]["indice"]


# ---------------- B16 (estat / varejo) ----------------

@teste("B16 estat: revisao oficial atualiza a manchete gravada e loga")
def _():
    with tmp_cwd():
        caderno = [{"mes": "2026001010", "cpi_total_yoy_pct": 2.3,
                    "itens": {"食料": 2.7}}]
        mudou, rev = estat.atualiza_caderno_estat(
            caderno, {"mes": "2026001010", "cpi_total_yoy_pct": 2.5,
                      "itens": {"食料": 2.9}})
        assert mudou and rev, rev
        assert caderno[0]["cpi_total_yoy_pct"] == 2.5, caderno
        assert caderno[0]["itens"]["食料"] == 2.9
        log = Path("coleta-estat.log").read_text(encoding="utf-8")
        assert "REVISAO" in log and "2.3" in log and "2.5" in log, log


@teste("B16 estat: buraco de dois meses e preenchido desde o ultimo gravado")
def _():
    with tmp_cwd():
        disp = ["2026000909", "2026001010", "2026001111"]
        assert estat.meses_desde(disp, "2026000909") == disp[1:]
        caderno = [{"mes": "2026000909", "cpi_total_yoy_pct": 2.0}]
        for cod in estat.meses_desde(disp, "2026000909"):
            estat.atualiza_caderno_estat(
                caderno, {"mes": cod, "cpi_total_yoy_pct": 2.4})
        meses = [e["mes"] for e in caderno]
        assert meses == disp, meses


@teste("B16 varejo: revisao atualiza os precos-manchete gravados")
def _():
    with tmp_cwd():
        antiga = [{"item": "ガソリン", "preco_yen": 170.0, "unidade": "1L"}]
        nova = [{"item": "ガソリン", "preco_yen": 172.0, "unidade": "1L"}]
        caderno = [{"mes": "2026年10月", "mes_codigo": "2026001010",
                    "area": varejo.AREA_ALVO, "precos": antiga,
                    "cidades": {}}]
        mudou, rev = varejo.atualiza_caderno_varejo(
            caderno, {"mes": "2026年10月", "mes_codigo": "2026001010",
                      "area": varejo.AREA_ALVO, "precos": nova,
                      "cidades": {}})
        assert mudou and rev
        assert caderno[0]["precos"] == nova, caderno


@teste("B16 varejo: dois meses novos entram os dois no caderno")
def _():
    with tmp_cwd():
        caderno = [{"mes": "2026年9月", "mes_codigo": "2026000909",
                    "area": varejo.AREA_ALVO, "precos": [], "cidades": {}}]
        for cod, mes in (("2026001010", "2026年10月"),
                         ("2026001111", "2026年11月")):
            varejo.atualiza_caderno_varejo(
                caderno, {"mes": mes, "mes_codigo": cod,
                          "area": varejo.AREA_ALVO,
                          "precos": [{"item": "ガソリン", "preco_yen": 171.0}],
                          "cidades": {}})
        assert [e["mes_codigo"] for e in caderno] == [
            "2026000909", "2026001010", "2026001111"]


@teste("B16 estat: le_cpi devolve TODOS os meses da resposta sintetica")
def _():
    with tmp_cwd():
        class_inf = {"CLASS_OBJ": [
            {"@id": "area", "CLASS": [{"@code": "00", "@name": "全国"}]},
            {"@id": "cat01", "CLASS": [
                {"@code": "000", "@name": "総合"},
                {"@code": "001", "@name": "食料"},
                {"@code": "002", "@name": "エネルギー"},
                {"@code": "003", "@name": "米類"}]},
            {"@id": "tab", "CLASS": [
                {"@code": "1", "@name": "前年同月比"},
                {"@code": "2", "@name": "指数"}]},
            {"@id": "time", "CLASS": [
                {"@code": "2025001010", "@name": "2025年10月"},
                {"@code": "2025001111", "@name": "2025年11月"},
                {"@code": "2025001212", "@name": "2025年12月"}]}]}
        valores = []
        for tempo, total, comida in (("2025001010", 2.3, 2.7),
                                     ("2025001111", 2.4, 2.8),
                                     ("2025001212", 2.5, 2.9)):
            valores.append({"@area": "00", "@cat01": "000", "@tab": "1",
                            "@time": tempo, "$": str(total)})
            valores.append({"@area": "00", "@cat01": "001", "@tab": "1",
                            "@time": tempo, "$": str(comida)})

        def api_falsa(path, params, appid):
            if path == "getMetaInfo":
                return {"GET_META_INFO": {
                    "METADATA_INF": {"CLASS_INF": class_inf}}}
            if path == "getStatsData":
                return {"GET_STATS_DATA": {"STATISTICAL_DATA": {
                    "CLASS_INF": class_inf,
                    "DATA_INF": {"VALUE": valores}}}}
            raise ValueError(path)

        original = estat.api
        estat.api = api_falsa
        try:
            r = estat.le_cpi("appid-sintetico", "0001")
        finally:
            estat.api = original
        assert [m["mes"] for m in r["meses"]] == [
            "2025001010", "2025001111", "2025001212"], r["meses"]
        assert r["meses"][0]["cpi_total_yoy_pct"] == 2.3
        assert r["meses"][0]["itens"]["食料"] == 2.7


# ---------------- B17 (coleta-casas) ----------------

@teste("B17 anos derivam do calendario e incluem o ano corrente")
def _():
    anos = casas.anos_consulta(datetime(2026, 6, 15))
    assert 2026 in anos, anos
    assert anos == [2024, 2025, 2026], anos


@teste("B17 ano com HTTP 500: corrida falha e o caderno fica byte-identico")
def _():
    with tmp_cwd() as d:
        sentinela = b'{"status": "ok", "n_total": 405}'
        Path(casas.CAD).write_bytes(sentinela)
        chamadas = {"n": 0}

        def busca_falsa(key, ano):
            chamadas["n"] += 1
            if chamadas["n"] == 1:
                return 200, [{"Type": "宅地(土地と建物)",
                              "TradePrice": "10000000",
                              "Period": "2026年第1四半期",
                              "DistrictName": "長野"}], "ok"
            return 500, [], "erro sintetico"

        original = casas.busca_ano
        casas.busca_ano = busca_falsa
        try:
            with env(MLIT_API_KEY="chave-sintetica"):
                rc = casas.main()
        finally:
            casas.busca_ano = original
        assert rc != 0, rc
        assert Path(casas.CAD).read_bytes() == sentinela, "caderno foi tocado!"


# ---------------- B18 (falha total sai vermelha) ----------------

@teste("B18 estat sem ESTAT_APP_ID sai != 0")
def _():
    with tmp_cwd():
        with env(ESTAT_APP_ID=None):
            assert estat.main() != 0


@teste("B18 varejo sem ESTAT_APP_ID sai != 0")
def _():
    with tmp_cwd():
        with env(ESTAT_APP_ID=None):
            assert varejo.main() != 0


@teste("B18 varejo com modo errado nao roda recon disfarcado: sai != 0")
def _():
    with tmp_cwd():
        Path(varejo.REQ).write_text(json.dumps({"modo": "errado"}),
                                     encoding="utf-8")
        with env(ESTAT_APP_ID="appid-sintetico"):
            assert varejo.main() != 0


@teste("B18 ceu com todas as fontes mortas: != 0 e pontos preservados")
def _():
    with tmp_cwd():
        sentinela = b'{"fogos": [[1, 2, 3]], "avioes": [], "sismo": []}'
        Path("ceu-pontos.json").write_bytes(sentinela)

        def morta():
            raise RuntimeError("fonte sintetica morta")

        originais = (ceu.avioes, ceu.sismo, ceu.iss)
        ceu.avioes, ceu.sismo, ceu.iss = morta, morta, morta
        try:
            with env(NASA_FIRMS_KEY=None):
                rc = ceu.main()
        finally:
            ceu.avioes, ceu.sismo, ceu.iss = originais
        assert rc != 0, rc
        assert Path("ceu-pontos.json").read_bytes() == sentinela


@teste("B18 coleta CX-5 com zero anuncios: != 0 e semana nao gravada")
def _():
    with tmp_cwd():
        sentinela = b'[{"data": "2026-11-23", "anuncios": 17}]'
        Path("coleta-cx5-ke.json").write_bytes(sentinela)
        sys.modules.setdefault("hunter", types.ModuleType("hunter"))
        original = coleta.coletar_alvo
        coleta.coletar_alvo = lambda hunter, alvo: []
        try:
            rc = coleta.main()
        finally:
            coleta.coletar_alvo = original
        assert rc != 0, rc
        assert Path("coleta-cx5-ke.json").read_bytes() == sentinela


# ---------------- B34 (ceu) ----------------

@teste("B34 avioes.mundo conta DEPOIS do corte de 6000 pontos")
def _():
    with tmp_cwd():
        estado = ["icao24", "TESTE", "Japao", 0, 0, 139.0, 35.0,
                  10000, False, 200.0, 90, 0.0, None, 10000, None, 0, 0]
        mundo = {"states": [list(estado) for _ in range(6005)]}
        japao = {"states": [list(estado) for _ in range(3)]}
        original = ceu.get
        ceu.get = lambda url, timeout=90: json.dumps(
            japao if "lamin" in url else mundo).encode()
        try:
            r = ceu.avioes()
        finally:
            ceu.get = original
        assert len(r["pontos"]) == 6000, len(r["pontos"])
        assert r["mundo"] == 6000, r["mundo"]


@teste("B34 FIRMS com 0 linhas ganha ALARME nomeando a fonte")
def _():
    with tmp_cwd():
        linha_fogo = {"latitude": "35.0", "longitude": "139.0",
                      "frp": "10", "confidence": "n",
                      "acq_date": "2026-12-01", "acq_time": "0100"}
        original = ceu._conta_firms
        ceu._conta_firms = lambda key, fonte: (
            [] if fonte == "VIIRS_SNPP_NRT" else [dict(linha_fogo)])
        try:
            r = ceu.fogos("chave-sintetica")
        finally:
            ceu._conta_firms = original
        assert r["mundo"] == 1, r
        log = Path("ceu.log").read_text(encoding="utf-8")
        assert "ALARME" in log and "VIIRS_SNPP_NRT" in log, log


if __name__ == "__main__":
    print("\n%d teste(s) falharam" % len(FALHAS))
    sys.exit(1 if FALHAS else 0)
