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
     sem duplicar em corridas repetidas.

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


def main():
    testes = [teste_esquema, teste_portao_citacao, teste_camadas,
              teste_estaciona_pdf, teste_vencimento_fiscal,
              teste_integracao_empacotador, teste_uniao_ondas]
    for t in testes:
        t()
        print(f"ok: {t.__name__}")
    print(f"procedimentos: {len(testes)} testes verdes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
