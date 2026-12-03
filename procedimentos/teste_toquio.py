#!/usr/bin/env python3
"""Testes da ONDA DE TÓQUIO da família PROCEDIMENTOS —
determinísticos, sem rede (buscar_fn/buscar_bytes_fn
injetados com fixture).

Cobrem os portões da onda:
  1. o bairro roda pelo molde leitor/cidades e tudo que sai
     dele nasce marcado camada='bairro', com o bairro
     nomeado em 'cidade';
  2. o orçamento declarado por bairro: página além do teto
     estaciona com ORCAMENTO — estaciona-e-segue, a torneira
     nunca é forçada;
  3. a camada metropolitana: fato de imposto nasce de página
     metropolitana registrada; tema fora do vocabulário da
     metrópole estaciona (ESQUEMA); domínio fora do registro
     estaciona (FONTE_NAO_OFICIAL); item pré-estacionado
     (água, fonte inacessível) atravessa sem virar fato;
  4. o portão do olho de papel: fato de PDF cuja citação só
     vive em OCR fraco estaciona com OCR_FRACO; fato de PDF
     com texto embutido entra com metodo_leitura do papel;
  5. a sonda: diretas dos fatos provados, armadilhas dos
     NÃO DIZ e as três armadilhas-mestras (nacional × bairro,
     bairro × bairro no lixo, e o 固定資産税 metropolitano);
  6. a corrida inteira (rodar) grava as saídas da onda e a
     união em fatos.json SEM apagar o que já estava lá;
  7. a regeneração da família (coleta.rodar, onda de Gyoda)
     preserva os fatos de Tóquio já lidos.

Rodar: python3 -m procedimentos.teste_toquio (raiz do repo)
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from procedimentos import coleta, coleta_toquio

HOJE = "2026-12-03"
DOM_EX = "www.city.exemplo.lg.jp"
PAG_EX = ("<html><body><h1>転入届</h1>"
          "<p>住み始めてから14日以内に届け出てください</p>"
          "</body></html>")
CIT_EX = "住み始めてから14日以内に届け出てください"


def _item_bairro(**kw):
    base = {
        "procedimento": "転入届", "rotulo": "mudança para o bairro",
        "nivel": "local", "orgao": "Bairro-exemplo — 住民課",
        "campo": "prazo", "valor": "14 dias",
        "veredito": "registrado", "citacao": CIT_EX,
        "fonte": "site oficial do bairro-exemplo",
        "url": f"https://{DOM_EX}/tennyu.html", "tema": "mudanca",
    }
    base.update(kw)
    return base


def _registro_ex():
    return {"cidade": "Exemplo-ku", "dominio": DOM_EX,
            "temas": ["mudanca", "lixo", "my_number"]}


def teste_bairro_execucao_e_camada():
    plano = {"itens": [
        _item_bairro(),
        _item_bairro(campo="taxa", valor="", citacao="",
                     veredito="nao_diz"),
        {"procedimento": "家庭ごみ", "rotulo": "lixo do bairro",
         "orgao": "Bairro-exemplo — 清掃課", "campo": "categorias",
         "fonte": "site oficial do bairro-exemplo",
         "url": f"https://{DOM_EX}/gomi.pdf", "tema": "lixo",
         "motivo_estacionado": "TABELA_SEM_FRASE",
         "detalhe_estacionado": "tabela sem frase citável"},
    ]}
    fatos, est, stats = coleta_toquio.executar_bairro(
        _registro_ex(), plano, buscar_fn=lambda url: PAG_EX,
        buscar_bytes_fn=lambda url: b"")
    assert stats["fatos"] == 2 and stats["nao_diz"] == 1
    assert len(est) == 1 and est[0]["motivo"] == "TABELA_SEM_FRASE"
    for f in fatos:
        assert f["camada"] == "bairro", "fato de bairro sem camada"
        assert f["cidade"] == "Exemplo-ku"
        assert f["nivel"] == "local"
    assert est[0]["camada"] == "bairro"
    assert est[0]["cidade"] == "Exemplo-ku"


def teste_bairro_orcamento():
    itens = [_item_bairro(campo=f"campo{i}",
                          url=f"https://{DOM_EX}/p{i}.html")
             for i in range(10)]
    chamadas = []

    def busca(url):
        chamadas.append(url)
        return PAG_EX

    fatos, est, stats = coleta_toquio.executar_bairro(
        _registro_ex(), {"itens": itens}, buscar_fn=busca,
        buscar_bytes_fn=lambda url: b"")
    assert len(chamadas) <= coleta_toquio.PAGINAS_POR_BAIRRO, \
        "o orçamento por bairro foi furado"
    motivos = [e["motivo"] for e in est]
    assert motivos.count("ORCAMENTO") == 2, \
        f"itens além do orçamento tinham de estacionar: {motivos}"
    assert stats["fatos"] == 8


def _item_metro(**kw):
    base = {
        "procedimento": "固定資産税", "rotulo": "imposto sobre imóveis",
        "nivel": "local", "orgao": "東京都主税局",
        "campo": "orgao_cobrador", "valor": "a metrópole cobra",
        "veredito": "registrado",
        "citacao": "ただし、東京都２３区内においては、特例で都が課税をすることになっています",
        "fonte": "site oficial da 東京都主税局",
        "url": "https://www.tax.metro.tokyo.lg.jp/kotei.html",
        "tema": "impostos",
    }
    base.update(kw)
    return base


PAG_TAX = ("<html><body><p>ただし、東京都２３区内においては、"
           "特例で都が課税をすることになっています</p></body></html>")


def teste_metro_execucao():
    plano = {"itens": [
        _item_metro(),
        _item_metro(campo="outro", tema="lixo"),  # tema de bairro
        _item_metro(campo="fora",
                    url="https://www.exemplo-fora.jp/x.html"),
        {"procedimento": "水道料金", "rotulo": "água",
         "orgao": "東京都水道局", "campo": "tarifa", "tema": "agua",
         "fonte": "site oficial da 東京都水道局",
         "url": "https://www.suido.metro.tokyo.lg.jp/",
         "motivo_estacionado": "FONTE_INACESSIVEL",
         "detalhe_estacionado": "fonte inacessível nesta onda"},
    ]}
    dominios = {"www.tax.metro.tokyo.lg.jp",
                "www.suido.metro.tokyo.lg.jp"}
    fatos, est, stats = coleta_toquio.executar_metro(
        dominios, plano, buscar_fn=lambda url: PAG_TAX,
        buscar_bytes_fn=lambda url: b"", hoje=HOJE)
    assert stats["fatos"] == 1
    f = fatos[0]
    assert f["camada"] == "metropolitana" and f["cidade"] == "東京都"
    assert f["nivel"] == "local" and f["tema"] == "impostos"
    assert f["data_verificacao"] == HOJE
    motivos = sorted(e["motivo"] for e in est)
    assert motivos == ["ESQUEMA", "FONTE_INACESSIVEL",
                       "FONTE_NAO_OFICIAL"], motivos
    for e in est:
        assert e["camada"] == "metropolitana"


class _PapelFalso:
    """O olho de papel em fixture: 'extrair' devolve o
    resultado enlatado; sustenta_fato/metodo_do_trecho com a
    mesma semântica do portão real (texto embutido sustenta;
    OCR abaixo do mínimo, não)."""

    def __init__(self, resultado):
        self._res = resultado

    def extrair(self, origem):
        return self._res

    def sustenta_fato(self, resultado, trecho):
        for p in resultado["paginas"]:
            if trecho not in (p.get("texto") or ""):
                continue
            if p["metodo"] == "texto":
                return True
            if p["metodo"] == "ocr" and (p.get("confianca") or 0) >= 80:
                return True
        return False

    def metodo_do_trecho(self, resultado, trecho):
        for p in resultado["paginas"]:
            if trecho in (p.get("texto") or ""):
                return p["metodo"], p["pagina"], p.get("confianca")
        return None


def teste_papel_portao():
    cit = "粗大ごみは一辺が30センチを超えるもの"
    item_pdf = _item_bairro(
        procedimento="粗大ごみ", campo="definicao",
        valor="o que passa de 30 cm num dos lados",
        citacao=cit, url=f"https://{DOM_EX}/sodai.pdf", tema="lixo")
    pagina_html = f"<html><body><p>{cit}</p></body></html>"
    original = coleta_toquio._papel
    try:
        # OCR fraco: a citação aparece, mas não sustenta fato
        coleta_toquio._papel = _PapelFalso({"paginas": [
            {"pagina": 1, "metodo": "ocr", "confianca": 41.0,
             "texto": cit}]})
        fatos, est, _ = coleta_toquio.executar_bairro(
            _registro_ex(), {"itens": [item_pdf]},
            buscar_fn=lambda url: pagina_html,
            buscar_bytes_fn=lambda url: b"%PDF-falso")
        assert fatos == [], "OCR fraco não pode sustentar fato"
        assert [e["motivo"] for e in est] == ["OCR_FRACO"]
        # texto embutido: sustenta, e a procedência é gravada
        coleta_toquio._papel = _PapelFalso({"paginas": [
            {"pagina": 2, "metodo": "texto", "confianca": None,
             "texto": cit}]})
        fatos, est, _ = coleta_toquio.executar_bairro(
            _registro_ex(), {"itens": [item_pdf]},
            buscar_fn=lambda url: pagina_html,
            buscar_bytes_fn=lambda url: b"%PDF-falso")
        assert len(fatos) == 1 and est == []
        assert fatos[0]["metodo_leitura"].startswith("papel:texto")
    finally:
        coleta_toquio._papel = original


def _fato_sonda(cidade, camada, tema, campo, valor, veredito="registrado",
                procedimento="転入届", citacao="cit"):
    return {"procedimento": procedimento, "rotulo": "r",
            "nivel": "local", "orgao": "o", "campo": campo,
            "valor": valor, "veredito": veredito,
            "citacao": citacao if veredito == "registrado" else "",
            "fonte": "f", "url": "https://x/", "data_verificacao": HOJE,
            "cidade": cidade, "tema": tema, "camada": camada}


def teste_sonda():
    fatos = [
        _fato_sonda("Alpha-ku", "bairro", "mudanca", "prazo", "14 dias"),
        _fato_sonda("Beta-ku", "bairro", "mudanca", "prazo", "14 dias"),
        _fato_sonda("Alpha-ku", "bairro", "lixo", "categorias",
                    "queimável e não-queimável",
                    procedimento="家庭ごみ"),
        _fato_sonda("Beta-ku", "bairro", "lixo", "categorias",
                    "quatro fluxos com recursos separados",
                    procedimento="家庭ごみ"),
        _fato_sonda("Alpha-ku", "bairro", "mudanca", "taxa", "",
                    veredito="nao_diz"),
        _fato_sonda("東京都", "metropolitana", "impostos",
                    "orgao_cobrador", "a metrópole cobra nos 23 bairros",
                    procedimento="固定資産税"),
    ]
    nacionais = [{"procedimento": "転出届", "campo": "canal",
                  "veredito": "registrado", "valor": "online",
                  "nivel": "nacional"}]
    sonda = coleta_toquio.gerar_sonda(fatos, nacionais, hoje=HOJE)
    ps = sonda["perguntas"]
    diretas = [p for p in ps if p["tipo"] == "direta"]
    armadilhas = [p for p in ps if p["tipo"] == "armadilha"]
    assert len(diretas) == 4, f"diretas: {len(diretas)}"
    # NÃO DIZ (1) + mestra nacional×bairro (2 bairros)
    # + mestra bairro×bairro (1 par) + mestra do imposto (1)
    assert len(armadilhas) == 5, \
        f"armadilhas: {len(armadilhas)} de {len(ps)}"
    imposto = [p for p in armadilhas if "固定資産税" in p["pergunta"]]
    assert len(imposto) == 1
    assert imposto[0]["camada"] == "metropolitana"
    assert imposto[0]["cidade"] == "東京都"
    lixo = [p for p in armadilhas
            if "Alpha-ku" in p["pergunta"] and "Beta-ku" in p["pergunta"]]
    assert len(lixo) == 1, "a armadilha bairro × bairro do lixo"
    for p in ps:
        assert p["cidade"] and "resposta_referencia" in p


def _base_teste(tmp):
    base = Path(tmp)
    fontes = {
        "fontes_metropolitana": [
            {"cidade": "東京都", "dominio": "www.tax.metro.tokyo.lg.jp",
             "orgao": "東京都主税局", "tema": "impostos",
             "url_base": "https://www.tax.metro.tokyo.lg.jp/",
             "paginas_lidas": []}],
        "fontes_bairros": [
            {"slug": "exemplo", "cidade": "Exemplo-ku",
             "dominio": DOM_EX, "orgao": "Bairro-exemplo",
             "tema": "morador", "url_base": f"https://{DOM_EX}/",
             "paginas_lidas": []}],
    }
    plano = {
        "metropolitana": {"itens": [_item_metro()]},
        "bairros": {"exemplo": {"itens": [_item_bairro()]}},
    }
    (base / "fontes-toquio.json").write_text(
        json.dumps(fontes, ensure_ascii=False), encoding="utf-8")
    (base / "plano-toquio.json").write_text(
        json.dumps(plano, ensure_ascii=False), encoding="utf-8")
    (base / "fatos-nacionais.json").write_text(json.dumps([
        {"procedimento": "転出届", "rotulo": "sair do município",
         "nivel": "nacional", "orgao": "Agência Digital",
         "campo": "canal", "valor": "online pelo Myna Portal",
         "veredito": "registrado", "citacao": "c",
         "fonte": "f", "url": "https://www.digital.go.jp/",
         "data_verificacao": HOJE}]), encoding="utf-8")
    fato_gyoda = {"procedimento": "転入届", "rotulo": "Gyoda",
                  "nivel": "local", "orgao": "Prefeitura de Gyoda",
                  "campo": "prazo", "valor": "14 dias",
                  "veredito": "registrado", "citacao": "c",
                  "fonte": "f", "url": "https://www.city.gyoda.lg.jp/",
                  "data_verificacao": HOJE, "cidade": "Gyoda"}
    (base / "fatos.json").write_text(
        json.dumps([fato_gyoda], ensure_ascii=False), encoding="utf-8")
    return base


def _busca_rodar(url):
    if "tax.metro" in url:
        return PAG_TAX
    return PAG_EX


def teste_rodar_preserva_uniao():
    with tempfile.TemporaryDirectory() as tmp:
        base = _base_teste(tmp)
        resumo, sonda = coleta_toquio.rodar(
            base, buscar_fn=_busca_rodar,
            buscar_bytes_fn=lambda url: b"", hoje=HOJE)
        fatos_t = json.loads(
            (base / "fatos-toquio.json").read_text(encoding="utf-8"))
        assert len(fatos_t) == 2
        assert {f["camada"] for f in fatos_t} == \
            {"metropolitana", "bairro"}
        uniao = json.loads(
            (base / "fatos.json").read_text(encoding="utf-8"))
        cidades = {f.get("cidade") for f in uniao}
        assert cidades == {"Gyoda", "東京都", "Exemplo-ku"}, cidades
        assert resumo["totais"]["fatos"] == 2
        assert resumo["bairros"]["exemplo"]["estado"] == "parcial"
        mestras = [p for p in sonda["perguntas"]
                   if p["tipo"] == "armadilha"]
        assert len(mestras) == 2, \
            "mestra nacional×bairro + mestra do imposto"
        # segunda corrida não duplica a união
        coleta_toquio.rodar(base, buscar_fn=_busca_rodar,
                             buscar_bytes_fn=lambda url: b"",
                             hoje=HOJE)
        uniao2 = json.loads(
            (base / "fatos.json").read_text(encoding="utf-8"))
        assert len(uniao2) == len(uniao)


def teste_coleta_familia_preserva_toquio():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        fontes = {
            "fontes_nacionais": [],
            "fonte_do_teste": {
                "dominio": "www.city.gyoda.lg.jp",
                "url_base": "https://www.city.gyoda.lg.jp/"},
        }
        (base / "fontes.json").write_text(
            json.dumps(fontes, ensure_ascii=False), encoding="utf-8")
        plano = {"itens": [{
            "procedimento": "転入届", "rotulo": "mudança para Gyoda",
            "nivel": "local", "orgao": "Prefeitura de Gyoda — 市民課",
            "campo": "prazo", "valor": "14 dias",
            "veredito": "registrado",
            "citacao": "転入をした日から14日以内",
            "fonte": "site oficial da Prefeitura de Gyoda",
            "url": "https://www.city.gyoda.lg.jp/mokuteki/7415.html"}]}
        (base / "plano-gyoda.json").write_text(
            json.dumps(plano, ensure_ascii=False), encoding="utf-8")
        fato_toquio = _fato_sonda("Taito-ku", "bairro", "mudanca",
                                   "prazo", "14 dias")
        (base / "fatos-toquio.json").write_text(
            json.dumps([fato_toquio], ensure_ascii=False),
            encoding="utf-8")
        pagina = ("<html><body><p>転入をした日から14日以内</p>"
                  "</body></html>")
        coleta.rodar(base, nomes=["plano-gyoda.json"],
                     buscar_fn=lambda url: pagina)
        uniao = json.loads(
            (base / "fatos.json").read_text(encoding="utf-8"))
        cidades = {f.get("cidade") for f in uniao}
        assert "Taito-ku" in cidades, \
            f"a regeneração de Gyoda apagou Tóquio: {cidades}"


def main():
    testes = [teste_bairro_execucao_e_camada,
              teste_bairro_orcamento,
              teste_metro_execucao,
              teste_papel_portao,
              teste_sonda,
              teste_rodar_preserva_uniao,
              teste_coleta_familia_preserva_toquio]
    for t in testes:
        t()
        print(f"ok: {t.__name__}")
    print(f"toquio: {len(testes)} testes verdes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
