#!/usr/bin/env python3
"""Testes da família PROCEDIMENTOS — determinísticos, sem rede
(a corrida usa buscar_fn injetado com fixture).

Cobrem os portões inegociáveis:
  1. esquema do fato (campos, vocabulários, procedência);
  2. portão de citação verbatim — fato sem citação NÃO entra
     (nem com citação que não está na página);
  3. veredito EM CAMADAS — nível local exige página do
     município, nível nacional exige órgão nacional; divergência
     estaciona, nunca funde;
  4. NÃO DIZ entra como fato (procedência = página + data);
  5. PDF estaciona com motivo, sem travar a corrida;
  6. a regra do vencimento fiscal (1º de abril) na validade;
  7. a integração com o empacotador: a categoria 'procedimento'
     entra no dataset e o nao_diz local vira categoria nao_diz;
  8. a união das ondas: a onda nacional grava os arquivos
     próprios e fatos.json passa a conter local + nacional,
     sem duplicar em corridas repetidas;
  9. a decodificação por charset: página Shift_JIS (declarada
     no cabeçalho ou no <meta>) decodifica pro japonês certo —
     o defeito que devolvia lixo do MIC pro leitor UTF-8;
 10. PDF pelo olho de papel: item cuja fonte é PDF com texto
     embutido vira fato com a procedência do método
     (metodo_leitura papel:texto); PDF sem texto legível
     estaciona com PAPEL_SEM_TEXTO, sem travar a corrida;
 11. a varredura de licenças (licencas.py): licença aberta só
     com o texto citado na página; fonte sem página de termos
     é nao_diz_licenca (nunca inferido); proibição expressa
     citada vira termos_restringem; dado aberto sem licença
     nomeada não chuta a licença; título de página não é
     citação (frase substantiva ou nada); a licença do canal
     aberto não funde com o veredito dos termos do site; os
     campos novos no fontes.json não quebram os
     consumidores atuais.

Rodar: python3 -m procedimentos.teste_procedimentos (raiz do repo)
"""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from procedimentos import coleta

FONTES = {
    "fontes_nacionais": [
        {"orgao": "Agência Digital", "tema": "My Number",
         "url_base": "https://www.digital.go.jp/policies/mynumber/"},
    ],
    "fonte_do_teste": {
        "dominio": "www.city.gyoda.lg.jp",
        "url_base": "https://www.city.gyoda.lg.jp/",
    },
}

PAGINA = ("<html><body><h1>転入届</h1>"
          "<p>届出期間</p><p>転入をした日から14日以内</p>"
          "</body></html>")


def _item(**kw):
    base = {
        "procedimento": "転入届", "rotulo": "mudança para Gyoda",
        "nivel": "local", "orgao": "Prefeitura de Gyoda — 市民課",
        "campo": "prazo", "valor": "14 dias",
        "veredito": "registrado",
        "citacao": "転入をした日から14日以内",
        "fonte": "site oficial da Prefeitura de Gyoda",
        "url": "https://www.city.gyoda.lg.jp/mokuteki/7415.html",
    }
    base.update(kw)
    return base


def _busca_fixture(url):
    return PAGINA


def teste_esquema():
    ok = _item(data_verificacao="2026-12-03")
    assert coleta.validar_fato(ok) == []
    sem = _item()
    del sem["orgao"]
    assert coleta.validar_fato(sem), "campo faltando tem que falhar"
    ruim = _item(data_verificacao="2026-12-03", veredito="chute")
    assert coleta.validar_fato(ruim), "veredito fora do vocabulário"
    sem_cit = _item(data_verificacao="2026-12-03", citacao="")
    assert coleta.validar_fato(sem_cit), \
        "registrado sem citação tem que falhar (portão)"
    nd = _item(data_verificacao="2026-12-03", veredito="nao_diz",
               valor="", citacao="")
    assert coleta.validar_fato(nd) == [], \
        "nao_diz não exige citação (por definição)"


def teste_portao_citacao():
    plano = {"itens": [_item()]}
    fatos, est, _ = coleta.executar(plano, FONTES,
                                    buscar_fn=_busca_fixture,
                                    hoje="2026-12-03")
    assert len(fatos) == 1 and not est, fatos
    # citação que NÃO está na página: o fato não entra
    plano2 = {"itens": [_item(citacao="転入をした日から30日以内")]}
    fatos2, est2, _ = coleta.executar(plano2, FONTES,
                                      buscar_fn=_busca_fixture,
                                      hoje="2026-12-03")
    assert fatos2 == [] and est2[0]["motivo"] == "CITACAO_NAO_CONFERE", est2


def teste_camadas():
    # local com URL nacional: diverge -> estaciona
    plano = {"itens": [_item(
        url="https://www.digital.go.jp/policies/mynumber/")]}
    fatos, est, _ = coleta.executar(plano, FONTES,
                                    buscar_fn=_busca_fixture,
                                    hoje="2026-12-03")
    assert fatos == [] and est[0]["motivo"] == "NIVEL_FONTE_DIVERGE"
    # nacional com URL do município: diverge -> estaciona
    plano = {"itens": [_item(nivel="nacional")]}
    fatos, est, _ = coleta.executar(plano, FONTES,
                                    buscar_fn=_busca_fixture,
                                    hoje="2026-12-03")
    assert fatos == [] and est[0]["motivo"] == "NIVEL_FONTE_DIVERGE"
    # nao_diz local entra como fato (camada local honesta)
    plano = {"itens": [_item(veredito="nao_diz", valor="",
                             citacao="", campo="taxa")]}
    fatos, est, _ = coleta.executar(plano, FONTES,
                                    buscar_fn=_busca_fixture,
                                    hoje="2026-12-03")
    assert len(fatos) == 1 and fatos[0]["veredito"] == "nao_diz"
    # fonte fora do registro: recusada
    plano = {"itens": [_item(url="https://exemplo.com.br/x")]}
    fatos, est, _ = coleta.executar(plano, FONTES,
                                    buscar_fn=_busca_fixture,
                                    hoje="2026-12-03")
    assert fatos == [] and est[0]["motivo"] == "FONTE_NAO_OFICIAL"


def teste_estaciona_pdf():
    plano = {"itens": [{
        "procedimento": "ごみの分別", "campo": "categorias_detalhe",
        "url": "https://www.city.gyoda.lg.jp/material/x.pdf",
        "motivo_estacionado": "PDF",
        "detalhe_estacionado": "tabela em PDF"}]}
    fatos, est, _ = coleta.executar(plano, FONTES,
                                    buscar_fn=_busca_fixture,
                                    hoje="2026-12-03")
    assert fatos == [] and est[0]["motivo"] == "PDF"


def teste_vencimento_fiscal():
    from dados.validade import prazo_efetivo, classificar
    # verificado em 2026-12-03: a janela de 365d iria a 2027-12-03,
    # mas o marco fiscal corta em 2027-04-01
    limite, dias = prazo_efetivo(date(2026, 12, 3), "procedimento")
    assert limite == date(2027, 4, 1), limite
    assert dias == (date(2027, 4, 1) - date(2026, 12, 3)).days
    # em 2027-04-01 o fato está vencido, mesmo com < 365 dias
    idade = (date(2027, 4, 1) - date(2026, 12, 3)).days
    assert classificar(idade, dias) == "vencido"
    # categoria sem marco fiscal: janela pura
    limite2, dias2 = prazo_efetivo(date(2026, 12, 3), "fato_estacao")
    assert limite2 == date(2027, 12, 3) and dias2 == 365


def teste_integracao_empacotador(tmp=None):
    import json as _json
    import tempfile
    from collections import Counter
    from dados import empacotador
    raiz = Path(tempfile.mkdtemp())
    (raiz / "procedimentos").mkdir()
    registros = [
        dict(_item(data_verificacao="2026-12-03")),
        dict(_item(data_verificacao="2026-12-03", campo="taxa",
                   veredito="nao_diz", valor="", citacao="")),
        dict(_item(data_verificacao="2026-12-03", campo="onde",
                   citacao="")),  # sem citação: excluído e contado
    ]
    (raiz / "procedimentos" / "fatos.json").write_text(
        _json.dumps(registros, ensure_ascii=False), encoding="utf-8")
    stats = Counter()
    linhas = empacotador.de_procedimentos(raiz, stats, [])
    cats = sorted(l["categoria"] for l in linhas)
    assert cats == ["nao_diz", "procedimento"], cats
    assert stats["excluidos_sem_citacao"] == 1
    assert "procedimento" in empacotador.CATEGORIAS
    proc = [l for l in linhas if l["categoria"] == "procedimento"][0]
    assert proc["citacao"] == "転入をした日から14日以内"
    assert proc["url"] and proc["data_verificacao"] == "2026-12-03"


def teste_uniao_ondas():
    """A onda nacional grava os arquivos próprios E a união da
    família (fatos.json = local + nacional, níveis separados);
    rodar de novo não duplica nada."""
    import json as _json
    import tempfile
    base = Path(tempfile.mkdtemp())
    (base / "fontes.json").write_text(
        _json.dumps(FONTES, ensure_ascii=False), encoding="utf-8")
    (base / "plano-gyoda.json").write_text(
        _json.dumps({"itens": [_item()]}), encoding="utf-8")
    nac = _item(nivel="nacional", orgao="Agência Digital",
                fonte="site oficial da Agência Digital",
                url="https://www.digital.go.jp/policies/mynumber/",
                procedimento="転出届", campo="canal")
    (base / "plano-nacional.json").write_text(
        _json.dumps({"itens": [nac]}), encoding="utf-8")
    coleta.rodar(base, buscar_fn=_busca_fixture)
    uniao = _json.loads((base / "fatos.json").read_text(
        encoding="utf-8"))
    niveis = sorted(r["nivel"] for r in uniao)
    assert niveis == ["local", "nacional"], niveis
    nac_file = _json.loads((base / "fatos-nacionais.json").read_text(
        encoding="utf-8"))
    assert len(nac_file) == 1
    assert nac_file[0]["nivel"] == "nacional"
    # segunda corrida: a união continua com 2, sem duplicar
    coleta.rodar(base, buscar_fn=_busca_fixture)
    uniao2 = _json.loads((base / "fatos.json").read_text(
        encoding="utf-8"))
    assert len(uniao2) == 2, len(uniao2)


def teste_charset():
    frase = "転入をした日から14日以内に届け出てください"
    bruto = ("<html><body><p>" + frase + "</p></body></html>"
             ).encode("shift_jis")
    # declarado no cabeçalho HTTP
    assert coleta.decodificar_html(
        bruto, "text/html; charset=Shift_JIS").find(frase) >= 0
    # declarado no <meta charset>
    bruto_meta = ("<html><head><meta charset=\"Shift_JIS\">"
                  "</head><body><p>" + frase + "</p></body>"
                  "</html>").encode("shift_jis")
    assert coleta.decodificar_html(bruto_meta).find(frase) >= 0
    # sem declaração nenhuma: a reserva CP932 salva o texto
    assert coleta.decodificar_html(bruto).find(frase) >= 0
    # UTF-8 continua UTF-8 (sem regressão)
    bruto8 = ("<html><body><p>" + frase + "</p></body></html>"
              ).encode("utf-8")
    assert coleta.decodificar_html(bruto8).find(frase) >= 0


def _item_pdf(**kw):
    base = {
        "procedimento": "ごみの分別 (tabela por item)",
        "rotulo": "tabela de separação (fixture)",
        "nivel": "local",
        "orgao": "Prefeitura de Gyoda — 環境課",
        "campo": "item_pet",
        "valor": "garrafa PET no fluxo do documento-fixture",
        "veredito": "registrado",
        "citacao": ("ペットボトルは燃やせないごみとして"
                    "出してください"),
        "fonte": "site oficial da Prefeitura de Gyoda — PDF",
        "url": ("https://www.city.gyoda.lg.jp/material/files/"
                "fixture.pdf"),
    }
    base.update(kw)
    return base


def _fixtures_papel():
    raiz = Path(__file__).resolve().parent.parent / "papel"
    return raiz / "fixtures"


def teste_pdf_via_papel():
    fixture = _fixtures_papel() / "texto-embutido.pdf"
    if not fixture.exists():
        print("  (pulado: fixture do papel ausente)")
        return
    dados = fixture.read_bytes()
    plano = {"itens": [_item_pdf()]}
    fatos, est, _ = coleta.executar(
        plano, FONTES, buscar_fn=_busca_fixture,
        buscar_bytes_fn=lambda url: dados, hoje="2026-12-03")
    assert len(fatos) == 1 and not est, (fatos, est)
    assert fatos[0]["metodo_leitura"].startswith(
        "papel:texto"), fatos[0]
    # PDF sem texto legível: estaciona com PAPEL_SEM_TEXTO
    vazio = _fixtures_papel() / "vazio.pdf"
    if vazio.exists():
        dados_vazio = vazio.read_bytes()
        fatos2, est2, _ = coleta.executar(
            plano, FONTES, buscar_fn=_busca_fixture,
            buscar_bytes_fn=lambda url: dados_vazio,
            hoje="2026-12-03")
        assert fatos2 == [], fatos2
        assert any(e["motivo"] == "PAPEL_SEM_TEXTO"
                   for e in est2), est2


# ---------- a varredura de licenças (licencas.py) ----------

from procedimentos import licencas

_RAIZ_FIC = "https://www.exemplo.go.jp/"
_PAG_RAIZ = ("<html><body><footer>"
             "<a href=\"/copyright.html\">著作権・リンクについて</a>"
             "<a href=\"/opendata.html\">オープンデータ</a>"
             "</footer></body></html>")
_PAG_TERMOS_ABERTA = (
    "<html><body><h1>著作権・リンクについて</h1>"
    "<p>当サイトのコンテンツは、政府標準利用規約（第2.0版）に"
    "基づいて利用できます。</p>"
    "<p>出典を記載すれば、転載や複製も可能です。</p>"
    "</body></html>")
_PAG_TERMOS_PROIBE = (
    "<html><body><h1>このサイトについて</h1>"
    "<p>当サイトのコンテンツの無断転載を禁止します。</p>"
    "</body></html>")
_PAG_OD_CC = (
    "<html><body><h1>オープンデータ</h1>"
    "<p>本ページのデータは、クリエイティブ・コモンズ表示4.0"
    "国際ライセンスのもとで提供します。</p></body></html>")
_PAG_OD_SEM_LIC = (
    "<html><body><h1>オープンデータ</h1>"
    "<p>オープンデータの一覧です。ご自由にお使いください。</p>"
    "</body></html>")


def _busca_mapa(mapa):
    def fn(url):
        if url in mapa:
            return mapa[url]
        raise RuntimeError(f"sem fixture pra {url}")
    return fn


def _entrada(url_base=_RAIZ_FIC):
    return {"orgao": "Órgão Fixture", "tema": "fixture",
            "url_base": url_base}


def teste_licenca_aberta_explicita():
    mapa = {_RAIZ_FIC: _PAG_RAIZ,
            "https://www.exemplo.go.jp/copyright.html":
                _PAG_TERMOS_ABERTA,
            "https://www.exemplo.go.jp/opendata.html": _PAG_OD_CC}
    res = licencas.varrer_fonte(_entrada(), _busca_mapa(mapa),
                                "2026-12-03")
    assert res["veredito_licenca"] == "licenca_aberta_explicita", res
    t = res["termos"]
    assert t["url"].endswith("/copyright.html"), t
    assert "政府標準利用規約" in t["citacao_licenca"], t
    # o portão: toda citação gravada está na página de verdade
    assert coleta.citacao_presente(t["citacao_licenca"],
                                   coleta.texto_de(
                                       _PAG_TERMOS_ABERTA))
    d = res["dados_abertos"]
    assert d["existe"] and "Creative Commons" in d["licenca"], d


def teste_licenca_sem_termos_eh_nao_diz():
    # a raiz não liga página de termos nenhuma: NÃO DIZ, nunca
    # inferido do silêncio
    mapa = {_RAIZ_FIC: "<html><body><p>órgão fixture</p>"
                       "</body></html>"}
    res = licencas.varrer_fonte(_entrada(), _busca_mapa(mapa),
                                "2026-12-03")
    assert res["veredito_licenca"] == "nao_diz_licenca", res
    assert res["termos"]["url"] == "" and \
        res["termos"]["citacao"] == ""
    assert res["dados_abertos"]["existe"] is False


def teste_licenca_termos_restringem():
    raiz = ("<html><body><footer>"
            "<a href=\"/about.html\">このサイトについて</a>"
            "</footer></body></html>")
    mapa = {_RAIZ_FIC: raiz,
            "https://www.exemplo.go.jp/about.html":
                _PAG_TERMOS_PROIBE}
    res = licencas.varrer_fonte(_entrada(), _busca_mapa(mapa),
                                "2026-12-03")
    assert res["veredito_licenca"] == "termos_restringem", res
    assert "無断転載を禁止します" in res["termos"]["citacao"], res


def teste_licenca_dado_aberto_sem_licenca_nao_chuta():
    # página de dado aberto existe, mas NÃO nomeia a licença:
    # existe=True, licenca fica vazia — detecção só por citação
    mapa = {_RAIZ_FIC: _PAG_RAIZ,
            "https://www.exemplo.go.jp/copyright.html":
                _PAG_TERMOS_PROIBE,
            "https://www.exemplo.go.jp/opendata.html":
                _PAG_OD_SEM_LIC}
    res = licencas.varrer_fonte(_entrada(), _busca_mapa(mapa),
                                "2026-12-03")
    d = res["dados_abertos"]
    assert d["existe"] is True and d["licenca"] == "", d


def teste_licenca_titulo_nao_eh_citacao():
    # a página de termos existe e é lida, mas só tem TÍTULO
    # sobre o tema (nenhuma frase substantiva): a URL é
    # registrada, a citação NÃO é inventada e o veredito é
    # nao_diz_licenca — título não declara nada
    raiz = ("<html><body><footer>"
            "<a href=\"/copyright.html\">著作権・リンクについて</a>"
            "</footer></body></html>")
    termos = ("<html><body><h1>著作権・リンクについて</h1>"
              "<p>コンテンツ一覧</p></body></html>")
    mapa = {_RAIZ_FIC: raiz,
            "https://www.exemplo.go.jp/copyright.html": termos}
    res = licencas.varrer_fonte(_entrada(), _busca_mapa(mapa),
                                "2026-12-03")
    assert res["termos"]["url"].endswith("/copyright.html"), res
    assert res["termos"]["citacao"] == "", res
    assert res["veredito_licenca"] == "nao_diz_licenca", res


def teste_licenca_portal_declarado_nao_funde_vereditos():
    # o site RESTRINGE (termos proíbem) e o canal aberto do
    # ente é PDL: os dois fatos convivem — o veredito do site
    # continua termos_restringem e a licença aberta fica no
    # campo do dado aberto, sem fundir
    raiz = ("<html><body><footer>"
            "<a href=\"/about.html\">このサイトについて</a>"
            "</footer></body></html>")
    portal = ("<html><body><h1>行田市 | データセット一覧</h1>"
              "<p>当サイトのデータは「公共データ利用規約"
              "（第1.0版）」に基づいて利用できます。</p>"
              "</body></html>")
    mapa = {_RAIZ_FIC: raiz,
            "https://www.exemplo.go.jp/about.html":
                _PAG_TERMOS_PROIBE,
            "https://portal.exemplo.jp/datasets?org=1": portal}
    entrada = dict(_entrada(),
                   portal_dados_abertos=
                   "https://portal.exemplo.jp/datasets?org=1")
    res = licencas.varrer_fonte(entrada, _busca_mapa(mapa),
                                "2026-12-03")
    assert res["veredito_licenca"] == "termos_restringem", res
    d = res["dados_abertos"]
    assert d["existe"] and d["via"] == "portal_declarado", d
    assert "PDL" in d["licenca"], d


def teste_licenca_campos_aditivos_nao_quebram():
    # os campos novos no fontes.json não quebram os consumidores
    # atuais da família (coleta ignora campo extra)
    fontes = {"fontes_nacionais": [
                  dict(_entrada(),
                       termos={"url": "x", "citacao": "y",
                               "veredito": "termos_lidos",
                               "conferido_em": "2026-12-03"},
                       dados_abertos={"existe": False})],
              "fonte_do_teste": {
                  "dominio": "www.city.gyoda.lg.jp",
                  "url_base": "https://www.city.gyoda.lg.jp/"}}
    assert coleta.dominios_oficiais(fontes) == \
        {"www.exemplo.go.jp", "www.city.gyoda.lg.jp"}
    assert licencas.VEREDITOS_LICENCA == (
        "licenca_aberta_explicita", "termos_lidos",
        "termos_restringem", "nao_diz_licenca")


def teste_cofre_degradado():
    # classe 2026-12-25: sem arquivo do cofre, cada entrada
    # degrada declarado (0), nunca FileNotFound
    from pathlib import Path
    base = Path(__file__).resolve().parent
    if (base / "fontes.json").exists():
        return  # cofre baixado: guarda nao dispara
    import procedimentos.coleta as coleta
    import procedimentos.licencas as licencas
    assert coleta.main([]) == 0
    assert licencas.main([]) == 0


def main():
    testes = [teste_esquema, teste_portao_citacao, teste_camadas,
              teste_estaciona_pdf, teste_vencimento_fiscal,
              teste_integracao_empacotador, teste_uniao_ondas,
              teste_charset, teste_pdf_via_papel,
              teste_licenca_aberta_explicita,
              teste_licenca_sem_termos_eh_nao_diz,
              teste_licenca_termos_restringem,
              teste_licenca_dado_aberto_sem_licenca_nao_chuta,
              teste_licenca_titulo_nao_eh_citacao,
              teste_licenca_portal_declarado_nao_funde_vereditos,
              teste_licenca_campos_aditivos_nao_quebram,
              teste_cofre_degradado]
    for t in testes:
        t()
        print(f"ok: {t.__name__}")
    print(f"procedimentos: {len(testes)} testes verdes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
