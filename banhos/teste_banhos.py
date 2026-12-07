#!/usr/bin/env python3
"""Suíte offline da fatia de banhos — zero rede.

A busca é substituída por páginas falsas (monkeypatch em
leitor.busca.buscar) e cada regra da doutrina é exercitada:
extração dos 4 campos da ficha-modelo, NÃO DIZ honesto,
divergência -> NÃO DIZ + dúvida, validador de procedência,
teto de 12 chamadas por ficha, as três fases da repartição
e a CAMADA ROTULADA (rótulo OFICIAL × SEGUNDO A FONTE,
precedência da oficial, divergência entre camadas -> NÃO
DIZ + dúvida, portão de termos das fontes secundárias —
com o registro substituído por um de teste).

Rodar: python3 -m banhos.teste_banhos
"""

import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))

from banhos import leitor          # noqa: E402
from analise.motor import busca    # noqa: E402

_FALHAS = []


def _check(nome, cond, detalhe=""):
    if cond:
        print(f"  ok  {nome}")
    else:
        print(f"  FALHOU  {nome} {detalhe}")
        _FALHAS.append(nome)


def _pagina(html_txt):
    return {"texto": html_txt, "via": "fake", "url": ""}


# Página oficial falsa no espírito da さくらの湯 (tatuagem proibida
# escrita na página, preço e horário em tabela).
PAG_SAKURA = """
<html><body>
<h1>さくらの湯</h1>
<p>泥酔の方、イレズミ及びタトゥーのある方のご入館は固くお断り致します。</p>
<table>
<tr><td>営業時間</td><td>午前10:00～午後10:00（最終入館受付 午後9:15）</td></tr>
<tr><td>入館料</td><td>大人1,100円、お子様650円 平日17:00～21:15はサービスタイムとなり、大人700円です</td></tr>
</table>
<p>日帰り温泉としてご利用いただけます。</p>
</body></html>
"""

PAG_AISOME = """
<html><body>
<h1>あいそめの湯</h1>
<p>開館時間： 10時〜22時 ※入館受付は21時20分まで</p>
<p>一般 650円、小中学生 300円</p>
<p>入浴料金 一般650円</p>
<p>タトゥーはカバーシール等で隠していただければ入浴可です。</p>
</body></html>
"""


def _ler_com_paginas(casa, paginas):
    """paginas: {url: html}. Devolve a ficha lida sem rede."""
    def fake_buscar(url, usar_jina=True):
        if url in paginas:
            return _pagina(paginas[url])
        raise busca.BuscaFalhou(f"fake_404 {url}")
    orig = busca.buscar
    busca.buscar = fake_buscar
    try:
        return leitor.ler_casa(casa)
    finally:
        busca.buscar = orig


def teste_extracao_completa():
    print("[1] extração completa (tatuagem proibida, preço, horário)")
    casa = {"id": "fake-sakura", "nome": "さくらの湯（偽）",
            "prefeitura": "新潟県", "municipio": "弥彦村",
            "url_oficial": "https://fake.example/sakura/"}
    ficha = _ler_com_paginas(casa, {casa["url_oficial"]: PAG_SAKURA})
    f = ficha["ficha"]
    _check("tatuagem NAO_PODE", f["tatuagem"]["veredito"] == "NAO_PODE",
           str(f["tatuagem"]))
    _check("tatuagem banda proibido",
           f["tatuagem"]["valor"] == "proibido")
    _check("preço adulto 1100 (não o noturno 700)",
           f["preco_adulto"]["valor"] == 1100, str(f["preco_adulto"]))
    _check("preço alternativo registra 700",
           f["preco_adulto"].get("preco_alternativo") == [700])
    _check("horário 10:00〜22:00",
           f["horario_day_use"]["valor"] == "10:00〜22:00",
           str(f["horario_day_use"]))
    _check("day_use PODE", f["day_use"]["veredito"] == "PODE")
    _check("privativo NAO_DIZ (ausente não vira zero)",
           f["banho_privativo"]["veredito"] == "NAO_DIZ")
    _check("toda citação carrega trecho",
           all(v["trecho"] for k, v in f.items()
               if v["veredito"] != "NAO_DIZ"))


def teste_condicao_e_ausencia():
    print("[2] tatuagem com condição (adesivo) e campos ausentes")
    casa = {"id": "fake-aisome", "nome": "あいそめの湯（偽）",
            "prefeitura": "長野県", "municipio": "上田市",
            "url_oficial": "https://fake.example/aisome/"}
    ficha = _ler_com_paginas(casa, {casa["url_oficial"]: PAG_AISOME})
    f = ficha["ficha"]
    _check("tatuagem PODE_COM_CONDICAO/adesivo",
           f["tatuagem"]["veredito"] == "PODE_COM_CONDICAO"
           and f["tatuagem"]["valor"] == "adesivo", str(f["tatuagem"]))
    _check("horário em formato '10時〜22時' extrai normalizado",
           f["horario_day_use"]["valor"] == "10:00〜22:00",
           str(f["horario_day_use"]))
    _check("preço rotulado 一般 também é adulto (650)",
           f["preco_adulto"]["valor"] == 650, str(f["preco_adulto"]))
    casa2 = {"id": "fake-vazia", "nome": "湯（偽・空）",
             "prefeitura": "長野県", "municipio": "某市",
             "url_oficial": "https://fake.example/vazia/"}
    ficha2 = _ler_com_paginas(
        casa2, {casa2["url_oficial"]:
                "<html><body><p>静かな湯です。</p></body></html>"})
    _check("página sem os campos: tudo NAO_DIZ, nada inventado",
           all(v["veredito"] == "NAO_DIZ"
               for v in ficha2["ficha"].values()),
           str(ficha2["ficha"]))


def teste_divergencia():
    print("[3] divergência entre páginas oficiais -> NÃO DIZ + dúvida")
    casa = {"id": "fake-div", "nome": "湯（偽）",
            "prefeitura": "長野県", "municipio": "某市",
            "url_oficial": "https://fake.example/div/"}
    p1 = ('<html><body><a href="/price">料金のご案内</a>'
          '<p>入浴料 大人800円</p></body></html>')
    p2 = '<html><body><p>入浴料金 大人900円</p></body></html>'
    ficha = _ler_com_paginas(casa, {
        casa["url_oficial"]: p1,
        "https://fake.example/price": p2})
    _check("preço divergente vira NAO_DIZ",
           ficha["ficha"]["preco_adulto"]["veredito"] == "NAO_DIZ",
           str(ficha["ficha"]["preco_adulto"]))
    _check("dúvida gravada na ficha",
           any(d["campo"] == "preco_adulto" for d in ficha["duvidas"]),
           str(ficha["duvidas"]))


def teste_procedencia():
    print("[4] validador de procedência barra número sem trecho")
    ficha = {"ficha": {
        "preco_adulto": {"valor": 9999, "veredito": "PODE",
                         "fonte": "site oficial", "url": "https://x",
                         "trecho": "大人 500円と書いてある",
                         "casamento": "大人9999円", "data": "2026-12-07",
                         "fonte_unica": True}}}
    duv = leitor.validar(ficha)
    _check("campo sem procedência cai pra NAO_DIZ",
           ficha["ficha"]["preco_adulto"]["veredito"] == "NAO_DIZ")
    _check("dúvida de procedência registrada", len(duv) == 1)


def teste_orcamento():
    print("[5] teto de 12 chamadas por ficha")
    orc = leitor.Orcamento()
    chamou = []

    def fake_buscar(url, usar_jina=True):
        chamou.append(url)
        return _pagina("<html><body><p>湯</p></body></html>")
    orig = busca.buscar
    busca.buscar = fake_buscar
    try:
        estourou = False
        for i in range(20):
            try:
                orc.buscar(f"https://fake.example/{i}")
            except leitor.OrcamentoEstourado:
                estourou = True
                break
    finally:
        busca.buscar = orig
    _check("orçamento estoura no teto", estourou)
    _check("nunca passa de 12 chamadas", orc.usadas == 12,
           f"usadas={orc.usadas}")


def teste_fases():
    print("[6] fases da repartição (peso e prazo do Fabricio)")
    f1 = leitor.fase("2026-12-07", {"montadas": 758, "registro": 1234})
    _check("até 30/12: principal, lote 4",
           f1["nome"] == "principal_ate_viagem" and f1["lote"] == 4,
           str(f1))
    f2 = leitor.fase("2027-01-05", {"montadas": 900, "registro": 1234})
    _check("depois de 30/12: reequilíbrio, lote 1",
           f2["nome"] == "reequilibrio_estacoes" and f2["lote"] == 1,
           str(f2))
    f3 = leitor.fase("2027-01-05", {"montadas": 1234, "registro": 1234})
    _check("estações fechadas: consolidação, lote cheio",
           f3["nome"] == "consolidacao_banhos" and f3["lote"] == 10,
           str(f3))
    f4 = leitor.fase("2026-12-07", None)
    _check("sem resumo: cai na fase pela data",
           f4["nome"] == "principal_ate_viagem", str(f4))


def teste_link_interno_morto():
    print("[7] link interno morto NÃO derruba a ficha")
    casa = {"id": "fake-link", "nome": "湯（偽）",
            "prefeitura": "新潟県", "municipio": "某町",
            "url_oficial": "https://fake.example/link/"}
    p1 = ('<html><body><a href="/dead">料金のご案内</a>'
          '<p>入浴料 大人800円</p></body></html>')

    def fake_buscar(url, usar_jina=True):
        if url == casa["url_oficial"]:
            return _pagina(p1)
        raise RuntimeError("HTTP Error 429 simulado")
    orig = busca.buscar
    busca.buscar = fake_buscar
    try:
        ficha = leitor.ler_casa(casa)
    finally:
        busca.buscar = orig
    _check("ficha nasce mesmo com interno morto",
           ficha["ficha"]["preco_adulto"]["valor"] == 800,
           str(ficha["ficha"]["preco_adulto"]))


def teste_pergunta_faq_nao_e_regra():
    print("[8] pergunta de FAQ NÃO sustenta veredito (bug da prova)")
    casa = {"id": "fake-faq", "nome": "湯（偽）",
            "prefeitura": "長野県", "municipio": "某市",
            "url_oficial": "https://fake.example/faq/"}
    so_pergunta = ("<html><body><p>タトゥーや刺青があっても"
                   "入浴できますか？</p></body></html>")
    ficha = _ler_com_paginas(casa, {casa["url_oficial"]: so_pergunta})
    _check("só a pergunta: tatuagem NAO_DIZ",
           ficha["ficha"]["tatuagem"]["veredito"] == "NAO_DIZ",
           str(ficha["ficha"]["tatuagem"]))
    com_resposta = ("<html><body>"
                    "<p>タトゥーや刺青があっても入浴できますか？</p>"
                    "<p>はい、タトゥーのある方も入浴できます。</p>"
                    "</body></html>")
    ficha = _ler_com_paginas(casa, {casa["url_oficial"]: com_resposta})
    _check("com a resposta: PODE/livre pela RESPOSTA",
           ficha["ficha"]["tatuagem"]["veredito"] == "PODE"
           and "はい" in ficha["ficha"]["tatuagem"]["trecho"],
           str(ficha["ficha"]["tatuagem"]))


def teste_preco_tabela():
    print("[9] preço em tabela (células coladas, cabeçalho na linha de cima)")
    casa = {"id": "fake-tab", "nome": "湯（偽）",
            "prefeitura": "長野県", "municipio": "某市",
            "url_oficial": "https://fake.example/tab/"}
    pag = ("<html><body><table>"
           "<tr><td>料 金</td></tr>"
           "<tr><td>一般</td><td>650円</td></tr>"
           "<tr><td>小中学生</td><td>300円</td></tr>"
           "</table></body></html>")
    ficha = _ler_com_paginas(casa, {casa["url_oficial"]: pag})
    _check("preço da tabela sai: 650",
           ficha["ficha"]["preco_adulto"]["valor"] == 650,
           str(ficha["ficha"]["preco_adulto"]))


def teste_horario_geral_vence_temporada():
    print("[10] horário geral vence o de temporada (escopo)")
    casa = {"id": "fake-hora", "nome": "湯（偽）",
            "prefeitura": "長野県", "municipio": "某市",
            "url_oficial": "https://fake.example/hora/"}
    pag = ("<html><body>"
           "<p>開館時間： 10時〜22時 ※入館受付は21時20分まで</p>"
           "<p>年末年始の営業時間は10時〜15時となります</p>"
           "<p>レストランの営業時間は11時〜14時です</p>"
           "</body></html>")
    ficha = _ler_com_paginas(casa, {casa["url_oficial"]: pag})
    _check("horário = o geral 10:00〜22:00, sem dúvida",
           ficha["ficha"]["horario_day_use"]["valor"] == "10:00〜22:00"
           and not ficha["duvidas"],
           str(ficha["ficha"]["horario_day_use"]) + str(ficha["duvidas"]))


_REG_TESTE = {
    "lista.example": {"host": "lista.example",
                      "nome": "Lista Pública de Teste",
                      "status": "APROVADA"},
    "onsen.nifty.com": {"host": "onsen.nifty.com",
                        "nome": "ニフティ温泉",
                        "status": "REPROVADA"},
}


def _ler_com_registro(casa, paginas):
    """Como _ler_com_paginas, mas com o registro do portão de
    termos substituído pelo de teste. Devolve (ficha, urls
    buscadas) — pra provar o que NÃO foi buscado."""
    buscadas = []

    def fake_buscar(url, usar_jina=True):
        buscadas.append(url)
        if url in paginas:
            return _pagina(paginas[url])
        raise busca.BuscaFalhou(f"fake_404 {url}")
    orig_b = busca.buscar
    orig_r = leitor._registro_fontes
    busca.buscar = fake_buscar
    leitor._registro_fontes = lambda: dict(_REG_TESTE)
    try:
        return leitor.ler_casa(casa), buscadas
    finally:
        busca.buscar = orig_b
        leitor._registro_fontes = orig_r


def teste_camada_secundaria_preenche():
    print("[11] camada SEGUNDO A FONTE preenche a lacuna da oficial")
    casa = {"id": "fake-camadas", "nome": "湯（偽）",
            "prefeitura": "長野県", "municipio": "某市",
            "url_oficial": "https://fake.example/cam/",
            "fonte_lista": {"nome": "Lista Pública de Teste (completa)",
                            "url": "https://lista.example/cam"}}
    oficial = ("<html><body><p>開館時間： 10時〜22時</p>"
               "<p>入浴料金 大人650円</p></body></html>")
    secundaria = ("<html><body><p>タトゥーのある方はカバーシールで"
                  "隠していただければ入浴できます。</p></body></html>")
    ficha, _busc = _ler_com_registro(casa, {
        casa["url_oficial"]: oficial,
        "https://lista.example/cam": secundaria})
    f = ficha["ficha"]
    _check("tatuagem vem da secundária, rotulada",
           f["tatuagem"]["veredito"] == "PODE_COM_CONDICAO"
           and f["tatuagem"]["valor"] == "adesivo"
           and f["tatuagem"]["camada"] == "SEGUNDO_A_FONTE"
           and f["tatuagem"]["fonte"] == "Lista Pública de Teste",
           str(f["tatuagem"]))
    _check("campo oficial segue OFICIAL",
           f["preco_adulto"]["camada"] == "OFICIAL"
           and f["preco_adulto"]["fonte"] == "site oficial")
    _check("sem sustento em nenhuma camada: privativo NAO_DIZ",
           f["banho_privativo"]["veredito"] == "NAO_DIZ"
           and f["banho_privativo"]["camada"] is None)
    _check("fonte secundária registrada na ficha",
           ficha["fontes_secundarias"] == [
               {"nome": "Lista Pública de Teste",
                "url": "https://lista.example/cam"}],
           str(ficha["fontes_secundarias"]))
    _check("chamadas somam as camadas (1 oficial + 1 secundária)",
           ficha["chamadas"] == 2, str(ficha["chamadas"]))


def teste_precedencia_oficial():
    print("[12] precedência: camadas concordando, fica a OFICIAL")
    casa = {"id": "fake-prec", "nome": "湯（偽）",
            "prefeitura": "長野県", "municipio": "某市",
            "url_oficial": "https://fake.example/prec/",
            "fonte_lista": {"nome": "Lista Pública de Teste",
                            "url": "https://lista.example/prec"}}
    oficial = "<html><body><p>入浴料金 大人800円</p></body></html>"
    secundaria = ("<html><body><p>入浴料金 大人800円</p>"
                  "<p>貸切風呂がございます。</p></body></html>")
    ficha, _b = _ler_com_registro(casa, {
        casa["url_oficial"]: oficial,
        "https://lista.example/prec": secundaria})
    f = ficha["ficha"]
    _check("preço concordante fica OFICIAL (não a secundária)",
           f["preco_adulto"]["valor"] == 800
           and f["preco_adulto"]["camada"] == "OFICIAL",
           str(f["preco_adulto"]))
    _check("lacuna do privativo preenchida pela secundária",
           f["banho_privativo"]["valor"] == "TEM"
           and f["banho_privativo"]["camada"] == "SEGUNDO_A_FONTE",
           str(f["banho_privativo"]))
    _check("acordo não gera dúvida",
           not any("camadas" in (d.get("motivo") or "")
                   for d in ficha["duvidas"]), str(ficha["duvidas"]))


def teste_divergencia_entre_camadas():
    print("[13] divergência entre camadas -> NÃO DIZ + dúvida")
    casa = {"id": "fake-divcam", "nome": "湯（偽）",
            "prefeitura": "新潟県", "municipio": "某町",
            "url_oficial": "https://fake.example/divcam/",
            "fonte_lista": {"nome": "Lista Pública de Teste",
                            "url": "https://lista.example/divcam"}}
    oficial = "<html><body><p>入浴料金 大人800円</p></body></html>"
    secundaria = "<html><body><p>入浴料金 大人900円</p></body></html>"
    ficha, _b = _ler_com_registro(casa, {
        casa["url_oficial"]: oficial,
        "https://lista.example/divcam": secundaria})
    _check("preço em disputa entre camadas vira NAO_DIZ",
           ficha["ficha"]["preco_adulto"]["veredito"] == "NAO_DIZ",
           str(ficha["ficha"]["preco_adulto"]))
    _check("dúvida de divergência entre camadas gravada",
           any(d["campo"] == "preco_adulto"
               and "camadas" in d["motivo"]
               and d["valores"] == [800, 900]
               for d in ficha["duvidas"]), str(ficha["duvidas"]))


def teste_portao_de_termos():
    print("[14] portão de termos: reprovada e desconhecida NÃO entram")
    oficial = "<html><body><p>静かな湯です。</p></body></html>"
    secundaria = ("<html><body><p>タトゥーのある方も入浴できます。"
                  "</p></body></html>")
    casa_nifty = {"id": "fake-nifty", "nome": "湯（偽）",
                  "prefeitura": "長野県", "municipio": "某市",
                  "url_oficial": "https://fake.example/nifty/",
                  "fonte_lista": {
                      "nome": "ニフティ温泉",
                      "url": "https://onsen.nifty.com/x/"}}
    ficha, buscadas = _ler_com_registro(casa_nifty, {
        casa_nifty["url_oficial"]: oficial,
        "https://onsen.nifty.com/x/": secundaria})
    _check("Nifty NUNCA é buscada (reprovada nominal)",
           not any("onsen.nifty.com" in u for u in buscadas),
           str(buscadas))
    _check("sem a fonte reprovada, a lacuna fica NAO_DIZ",
           ficha["ficha"]["tatuagem"]["veredito"] == "NAO_DIZ"
           and ficha["fontes_secundarias"] == [])
    casa_desc = dict(casa_nifty, id="fake-desc",
                     url_oficial="https://fake.example/desc/",
                     fonte_lista={"nome": "Desconhecida",
                                  "url": "https://desc.example/x"})
    ficha2, buscadas2 = _ler_com_registro(casa_desc, {
        casa_desc["url_oficial"]: oficial,
        "https://desc.example/x": secundaria})
    _check("fonte fora do registro também NÃO é buscada (default-deny)",
           not any("desc.example" in u for u in buscadas2)
           and ficha2["ficha"]["tatuagem"]["veredito"] == "NAO_DIZ")
    orig_r = leitor._registro_fontes
    leitor._registro_fontes = lambda: dict(_REG_TESTE)
    try:
        ok_n, _n, _m = leitor.fonte_secundaria_aprovada(
            {"nome": "ニフティ温泉", "url": "https://onsen.nifty.com/x/"})
        ok_a, nome_a, _m2 = leitor.fonte_secundaria_aprovada(
            {"nome": "Lista (nome longo da fila)",
             "url": "https://lista.example/cam"})
        ok_s, _n3, _m3 = leitor.fonte_secundaria_aprovada(None)
    finally:
        leitor._registro_fontes = orig_r
    _check("portão reprova a Nifty e aprova a registrada",
           ok_n is False and ok_a is True
           and nome_a == "Lista Pública de Teste" and ok_s is False)


def teste_orcamento_soma_camadas():
    print("[15] orçamento de 12 soma as duas camadas (secundária cede)")
    links = "".join(
        f'<a href="/p{i}">料金のご案内{i}</a>' for i in range(15))
    oficial = f"<html><body>{links}<p>静かな湯です。</p></body></html>"
    casa = {"id": "fake-orc", "nome": "湯（偽）",
            "prefeitura": "長野県", "municipio": "某市",
            "url_oficial": "https://fake.example/orc/",
            "fonte_lista": {"nome": "Lista Pública de Teste",
                            "url": "https://lista.example/orc"}}
    paginas = {casa["url_oficial"]: oficial,
               "https://lista.example/orc":
                   "<html><body><p>タトゥー可です。</p></body></html>"}
    for i in range(15):
        paginas[f"https://fake.example/p{i}"] = \
            "<html><body><p>湯</p></body></html>"
    ficha, _b = _ler_com_registro(casa, paginas)
    _check("leitura fecha no teto de 12, sem estourar",
           ficha["chamadas"] == 12, str(ficha["chamadas"]))
    _check("sem orçamento, a secundária não entra (lacuna fica)",
           ficha["ficha"]["tatuagem"]["veredito"] == "NAO_DIZ"
           and ficha["fontes_secundarias"] == [])


def main():
    teste_extracao_completa()
    teste_condicao_e_ausencia()
    teste_divergencia()
    teste_procedencia()
    teste_orcamento()
    teste_fases()
    teste_link_interno_morto()
    teste_pergunta_faq_nao_e_regra()
    teste_preco_tabela()
    teste_horario_geral_vence_temporada()
    teste_camada_secundaria_preenche()
    teste_precedencia_oficial()
    teste_divergencia_entre_camadas()
    teste_portao_de_termos()
    teste_orcamento_soma_camadas()
    if _FALHAS:
        print(f"\n{len(_FALHAS)} FALHA(S): {_FALHAS}")
        return 1
    print("\nTODOS OS TESTES DA FATIA DE BANHOS PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
