#!/usr/bin/env python3
"""Suíte OFFLINE do construtor-robô — portão do workflow.

Sem rede, sem olho de verdade: buscar/transporte/direto são
falsificações injetadas (o mesmo desenho de injeção do executor
do A/B). Cobre: parse e validação da receita, portão de termos
(robots), tetos duros (olho/páginas), comportamento de parada
(vermelho/dúvida -> NENHUMA entrega, relatório gravado),
validação de candidato (nome/município precisam estar na
página; URL oficial só vem do âncora 公式), o caminho verde
ponta a ponta via rodar(), a idempotência das pendentes e o
--listar-entregas. E a classe transformacao: validação da
spec (entradas/saidas/gabarito), o verde com programa
guardado, a cerca das saídas (escrever fora = vermelho sem
publicar), o laço de conserto do olho dentro do teto de
tentativas e a reexecução sem olho (--reexecutar).
"""

import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from construtor import executor as ex  # noqa: E402

PAUSAS0 = {k: 0 for k in ex.PAUSAS}  # suíte offline não dorme

FALHAS = []
N = {"n": 0}


def check(nome, cond, detalhe=""):
    N["n"] += 1
    if cond:
        print(f"ok - {nome}")
    else:
        FALHAS.append(nome)
        print(f"FALHOU - {nome} {detalhe}")


# ------------------------- falsificações -------------------------

ENTRADA = "https://turismo.example.jp/lista"
DET_A = "https://turismo.example.jp/attractions/101"
DET_B = "https://turismo.example.jp/attractions/102"
DET_C = "https://turismo.example.jp/attractions/103"

HTML_ENTRADA = f"""<html><body>
<a href="/attractions/101">テストの湯</a>
<a href="/attractions/102"> Sem oficial </a>
<a href="/attractions/103">エリア紹介</a>
<a href="/outra/coisa">nada</a>
</body></html>"""

HTML_A = """<html><head><title>テストの湯 | 観光サイト</title></head>
<body><h1>テストの湯</h1>
<p>住所 〒938-0000 富山県黒部市テスト1-1</p>
<p>日帰り入浴できます。営業時間 10:00〜21:00。</p>
<a href="https://casa-a.example.jp/">公式HP</a>
</body></html>"""

HTML_B = """<html><head><title>Sem Oficial の湯</title></head>
<body><p>富山県黒部市テスト2-2</p><p>日帰り入浴できます。</p>
</body></html>"""

HTML_C = """<html><head><title>テスト温泉エリア</title></head>
<body><p>富山県黒部市の温泉エリアの紹介ページです。日帰り情報。</p>
<a href="https://area.example.jp/">公式サイト</a>
</body></html>"""

PAGINAS = {ENTRADA: HTML_ENTRADA, DET_A: HTML_A, DET_B: HTML_B,
           DET_C: HTML_C}


def buscar_fake(url):
    if url in PAGINAS:
        return PAGINAS[url]
    raise Exception(f"BuscaFalhou fake: {url}")


def direto_ok(url):
    return 200, "User-agent: *\nDisallow: /busca/\n"


def direto_bloqueia(url):
    return 200, "User-agent: *\nDisallow: /attractions/\n"


def direto_404(url):
    return 404, ""


def transporte_bom(prov, mod, prompt):
    """Olho cooperativo: devolve JSON a partir das pistas
    determinísticas que o próprio prompt carrega."""
    if "テスト温泉エリア" in prompt:
        return json.dumps({"casa": False, "higaeri": False,
                           "nome": "テスト温泉エリア",
                           "municipio": "黒部市",
                           "motivo": "página de área"}), mod
    return json.dumps({"casa": True, "higaeri": True,
                       "nome": "テストの湯", "municipio": "黒部市",
                       "motivo": "ok"}), mod


def transporte_nome_inventado(prov, mod, prompt):
    return json.dumps({"casa": True, "higaeri": True,
                       "nome": "湯インベント", "municipio": "黒部市",
                       "motivo": "ok"}), mod


def transporte_morto(prov, mod, prompt):
    raise Exception("Indisponivel fake: sem chave")


def spec_base(**kw):
    spec = {
        "id": "teste-fila", "classe": "fila-semente",
        "estado": "pendente", "titulo": "Teste",
        "objetivo": "testar",
        "fontes": [{"nome": "Turismo Exemplo (oficial)",
                    "prefeitura": "富山県",
                    "entradas": [ENTRADA],
                    "padrao_detalhe": r"/attractions/\d+"}],
        "saida": "saida/teste.json",
        "limites": {"max_chamadas_olho": 6, "max_paginas": 20,
                    "max_candidatos": 10, "tempo_max_seg": 600},
        "minimo_confirmados": 1,
        "pronto_quando": "arquivo com os confirmados",
    }
    spec.update(kw)
    return spec


def receita_md(spec, extra=""):
    return ("# Receita teste\n\n```json\n" +
            json.dumps(spec, ensure_ascii=False, indent=1) +
            "\n```\n\n" + extra)


# ------------------------- parse/validação -------------------------

spec, instr = ex.parse_receita(receita_md(spec_base(), "instrução livre"))
check("parse: spec lida", spec["id"] == "teste-fila")
check("parse: instruções separadas", "instrução livre" in instr)
try:
    ex.parse_receita("# sem json nenhum")
    check("parse: sem bloco JSON levanta Parado", False)
except ex.Parado:
    check("parse: sem bloco JSON levanta Parado", True)
check("validação: receita boa sem problemas",
      ex.valida_receita(spec_base()) == [])
ruim = spec_base()
del ruim["saida"]
check("validação: campo ausente detectado",
      any("saida" in p for p in ex.valida_receita(ruim)))
ruim2 = spec_base(classe="outra-coisa")
check("validação: classe desconhecida detectada",
      any("classe" in p for p in ex.valida_receita(ruim2)))
ruim3 = spec_base()
ruim3["limites"] = {"max_chamadas_olho": 0}
check("validação: limite zerado detectado",
      any("max_chamadas_olho" in p for p in ex.valida_receita(ruim3)))

# ------------------------- portão de termos -------------------------

fonte = spec_base()["fontes"][0]
ev = ex.portao_fonte(fonte, buscar_fake, direto=direto_ok)
check("portão: robots limpo aprova", ev["veredito"] == "aprovada",
      str(ev))
ev = ex.portao_fonte(fonte, buscar_fake, direto=direto_bloqueia)
check("portão: Disallow no padrão reprova",
      ev["veredito"] == "reprovada" and "robots" in ev["motivo"])
ev = ex.portao_fonte(fonte, buscar_fake, direto=direto_404)
check("portão: robots 404 (sem regras) aprova e registra",
      ev["veredito"] == "aprovada" and ev["robots_status"] == 404)
ev = ex.portao_fonte(fonte, lambda u: (_ for _ in ()).throw(
    Exception("BuscaFalhou fake")), direto=direto_ok)
check("portão: entradas inacessíveis reprovam",
      ev["veredito"] == "reprovada")

# Regressão da 1ª corrida do piloto (2026-12-07): a regra
# '/*?q=' do robots real do info-toyama.com NÃO pode casar
# uma página sem query — o casamento é por segmentos, com
# '*' casando qualquer sequência.
check("robots: '/*?q=' não casa página sem query",
      ex._casa_regra("/*?q=", "/stories/onsen") is False)
check("robots: '/*?q=' casa a busca com query",
      ex._casa_regra("/*?q=", "/busca?q=onsen") is True)
check("robots: prefixo simples casa",
      ex._casa_regra("/attractions/", "/attractions/101") is True)
check("robots: '/' casa tudo",
      ex._casa_regra("/", "/qualquer/coisa") is True)


def direto_query_rules(url):
    return 200, ("User-agent: *\nDisallow: /*?q=\n"
                 "Disallow: /*&q=\nDisallow: /*?rtc\n")


ev = ex.portao_fonte(fonte, buscar_fake, direto=direto_query_rules)
check("portão: robots de query (estilo info-toyama) aprova "
      "entrada sem query", ev["veredito"] == "aprovada", str(ev))

# ------------------------- extração determinística -------------------------

check("url_oficial: âncora 公式 externa",
      ex.url_oficial(HTML_A, DET_A, "turismo.example.jp")
      == "https://casa-a.example.jp/")
check("url_oficial: sem âncora, None",
      ex.url_oficial(HTML_B, DET_B, "turismo.example.jp") is None)
check("município: do endereço",
      ex.municipio_candidato(ex.texto_pagina(HTML_A), "富山県")
      == "黒部市")
links = ex.extrair_links(HTML_ENTRADA, ENTRADA)
check("links: detalhe presente",
      any(h == DET_A for h, _ in links))

# ------------------------- caminho verde -------------------------

lugares, info = ex.executar_fila_semente(
    spec_base(), "", buscar=buscar_fake,
    transporte=transporte_bom, direto=direto_ok, pausas=PAUSAS0)
check("verde: 1 confirmado", len(lugares) == 1, str(lugares))
l = lugares[0]
check("verde: campos da fila",
      l["nome"] == "テストの湯" and l["municipio"] == "黒部市"
      and l["url_oficial"] == "https://casa-a.example.jp/"
      and l["fonte_lista"]["url"] == DET_A
      and l["id"] == "toyama-101")
motivos = " ".join(e["motivo"] for e in info["excluidos"])
check("verde: sem-oficial excluído com motivo",
      "URL oficial não confirmada" in motivos)
check("verde: área excluída pelo olho", "não é uma casa" in motivos)
check("verde: olho contou chamadas", info["olho"].chamadas == 2)

# ------------------------- validações do olho -------------------------

try:
    ex.executar_fila_semente(
        spec_base(), "", buscar=buscar_fake,
        transporte=transporte_nome_inventado, direto=direto_ok, pausas=PAUSAS0)
    check("validação: nome inventado barra a entrega", False)
except ex.Parado as e:
    check("validação: nome inventado barra a entrega",
          "mínimo" in str(e) or "confirmado" in str(e), str(e))

try:
    ex.executar_fila_semente(
        spec_base(), "", buscar=buscar_fake,
        transporte=transporte_morto, direto=direto_ok, pausas=PAUSAS0)
    check("parada: olho morto para sem publicar", False)
except ex.Parado as e:
    check("parada: olho morto para sem publicar",
          "sem olho" in str(e), str(e))

# ------------------------- tetos duros -------------------------

spec_teto = spec_base()
spec_teto["limites"] = {"max_chamadas_olho": 1, "max_paginas": 20,
                        "max_candidatos": 10, "tempo_max_seg": 600}
try:
    ex.executar_fila_semente(
        spec_teto, "", buscar=buscar_fake,
        transporte=transporte_bom, direto=direto_ok, pausas=PAUSAS0)
    check("teto: olho estourado para a obra", False)
except ex.Parado as e:
    check("teto: olho estourado para a obra", "teto" in str(e), str(e))

spec_pg = spec_base()
spec_pg["limites"] = {"max_chamadas_olho": 6, "max_paginas": 2,
                      "max_candidatos": 10, "tempo_max_seg": 600}
try:
    ex.executar_fila_semente(
        spec_pg, "", buscar=buscar_fake,
        transporte=transporte_bom, direto=direto_ok, pausas=PAUSAS0)
    check("teto: páginas estourado para a obra", False)
except ex.Parado as e:
    check("teto: páginas estourado para a obra", "teto" in str(e),
          str(e))

# Mínimo por fonte: fonte aprovada que rende zero derruba a
# obra (a lição da 1ª corrida do piloto: metade da receita
# não se declara pronta).
ENTRADA_B = "https://turismo.example.jp/vazia"
PAGINAS_B = dict(PAGINAS)
PAGINAS_B[ENTRADA_B] = "<html><body>sem links de detalhe</body></html>"


def buscar_fake_b(url):
    if url in PAGINAS_B:
        return PAGINAS_B[url]
    raise Exception(f"BuscaFalhou fake: {url}")


spec_mp = spec_base()
spec_mp["fontes"] = [
    spec_base()["fontes"][0],
    {"nome": "Turismo Vazio (oficial)", "prefeitura": "富山県",
     "entradas": [ENTRADA_B], "padrao_detalhe": r"/attractions/\d+"}]
spec_mp["minimo_por_fonte"] = 1
try:
    ex.executar_fila_semente(
        spec_mp, "", buscar=buscar_fake_b,
        transporte=transporte_bom, direto=direto_ok, pausas=PAUSAS0)
    check("mínimo por fonte: fonte zerada para a obra", False)
except ex.Parado as e:
    check("mínimo por fonte: fonte zerada para a obra",
          "mínimo por fonte" in str(e), str(e))

# ------------------------- rodar(): arquivos -------------------------

with tempfile.TemporaryDirectory() as td:
    raiz = Path(td)
    (raiz / "construtor" / "receitas").mkdir(parents=True)
    rec = raiz / "construtor" / "receitas" / "teste-fila.md"
    rec.write_text(receita_md(spec_base()), encoding="utf-8")
    desfecho = ex.rodar(rec, raiz=raiz, buscar=buscar_fake,
                        transporte=transporte_bom, direto=direto_ok, pausas=PAUSAS0)
    check("rodar verde: desfecho PRONTO", desfecho == "PRONTO")
    entrega = raiz / "saida" / "teste.json"
    check("rodar verde: entrega gravada", entrega.exists())
    dados = json.loads(entrega.read_text(encoding="utf-8"))
    check("rodar verde: entrega é semente não lida",
          dados["semente"] is True and dados["lida"] is False
          and dados["gerado_por"] == "construtor"
          and len(dados["lugares"]) == 1)
    estado = json.loads((raiz / "construtor" / "estado.json")
                        .read_text(encoding="utf-8"))
    check("rodar verde: estado pronto",
          estado["receitas"]["teste-fila"]["estado"] == "pronto")
    rels = list((raiz / "construtor" / "relatorios").glob("*.md"))
    check("rodar verde: relatório gravado",
          len(rels) == 1 and "PRONTO" in
          rels[0].read_text(encoding="utf-8"))
    check("pendentes: pronta não volta pra fila",
          ex.pendentes(raiz=raiz) == [])
    buf = io.StringIO()
    with redirect_stdout(buf):
        ex.listar_entregas(raiz=raiz)
    check("listar-entregas: imprime a saída",
          "saida/teste.json" in buf.getvalue())

with tempfile.TemporaryDirectory() as td:
    raiz = Path(td)
    (raiz / "construtor" / "receitas").mkdir(parents=True)
    rec = raiz / "construtor" / "receitas" / "teste-fila.md"
    rec.write_text(receita_md(spec_base()), encoding="utf-8")
    desfecho = ex.rodar(rec, raiz=raiz, buscar=buscar_fake,
                        transporte=transporte_morto, direto=direto_ok, pausas=PAUSAS0)
    check("rodar vermelho: desfecho PARADO", desfecho == "PARADO")
    check("rodar vermelho: NENHUMA entrega",
          not (raiz / "saida" / "teste.json").exists())
    rels = list((raiz / "construtor" / "relatorios").glob("*.md"))
    check("rodar vermelho: relatório com o motivo",
          len(rels) == 1 and "sem olho" in
          rels[0].read_text(encoding="utf-8"))
    estado = json.loads((raiz / "construtor" / "estado.json")
                        .read_text(encoding="utf-8"))
    check("rodar vermelho: estado parado com motivo",
          estado["receitas"]["teste-fila"]["estado"] == "parado"
          and estado["receitas"]["teste-fila"]["saida"] is None)
    check("pendentes: parada continua pendente pra nova tentativa",
          [p.name for p in ex.pendentes(raiz=raiz)] == ["teste-fila.md"])

with tempfile.TemporaryDirectory() as td:
    raiz = Path(td)
    (raiz / "construtor" / "receitas").mkdir(parents=True)
    rec = raiz / "construtor" / "receitas" / "quebrada.md"
    rec.write_text("# receita sem spec\n", encoding="utf-8")
    desfecho = ex.rodar(rec, raiz=raiz, buscar=buscar_fake,
                        transporte=transporte_bom, direto=direto_ok, pausas=PAUSAS0)
    check("rodar ilegível: PARADO registrado, sem crash",
          desfecho == "PARADO")
    (raiz / "construtor" / "receitas" / "_MODELO.md").write_text(
        receita_md(spec_base(id="modelo")), encoding="utf-8")
    check("pendentes: _MODELO ignorado",
          all(p.name != "_MODELO.md"
              for p in ex.pendentes(raiz=raiz)))

# ------------------------- classe transformacao -------------------------

PROG_TRANSF_OK = '''
import json
from pathlib import Path
ev = json.loads(Path("mini/evidencias.json").read_text(encoding="utf-8"))
por = {}
for e in ev["evidencias"]:
    if e.get("clareza") != "clara":
        continue
    por.setdefault(e["estacao"], []).append({"rotulo": e["rotulo"]})
fp = Path("mini/fichas.json")
doc = json.loads(fp.read_text(encoding="utf-8"))
for st in doc["stations"]:
    if st["name"] in por:
        st["pictogramas_foto"] = por[st["name"]]
fp.write_text(json.dumps(doc, ensure_ascii=False, indent=1,
                         sort_keys=True) + "\\n", encoding="utf-8")
'''

PROG_TRANSF_FORA = '''
from pathlib import Path
p = Path("mini/evidencias.json")
p.write_text(p.read_text(encoding="utf-8") + " ", encoding="utf-8")
'''

PROG_TRANSF_QUEBRADO = "isto nao e python ((("


def _bloco(codigo):
    return "```python\n" + codigo.strip() + "\n```"


def transporte_transf_ok(prov, mod, prompt):
    return _bloco(PROG_TRANSF_OK), mod


def transporte_transf_fora(prov, mod, prompt):
    return _bloco(PROG_TRANSF_FORA), mod


def transporte_transf_quebrado(prov, mod, prompt):
    return _bloco(PROG_TRANSF_QUEBRADO), mod


def transporte_transf_cru(prov, mod, prompt):
    """Olho que devolve o programa SEM a cerca ```python
    (a lição da 1ª corrida da prova no Actions)."""
    return "Segue o programa:\n" + PROG_TRANSF_OK, mod


def transporte_transf_prosa(prov, mod, prompt):
    return "Desculpe, não consigo escrever esse programa.", mod


_seq_conserto = {"n": 0}


def transporte_transf_conserta(prov, mod, prompt):
    _seq_conserto["n"] += 1
    if _seq_conserto["n"] == 1:
        return _bloco(PROG_TRANSF_QUEBRADO), mod
    return _bloco(PROG_TRANSF_OK), mod


def spec_transf(**kw):
    spec = {
        "id": "teste-transf", "classe": "transformacao",
        "estado": "pendente", "titulo": "Teste transformação",
        "objetivo": "testar a classe transformacao",
        "entradas": ["mini/evidencias.json", "mini/fichas.json"],
        "transformacao": {
            "descricao": "agrupa as evidências claras por "
                         "estação e grava pictogramas_foto "
                         "nas fichas",
            "regras": ["só clareza 'clara' entra"]},
        "saidas": ["mini/fichas.json"],
        "suites": [],
        "gabarito": {
            "identicos": ["mini/evidencias.json"],
            "contagens": [{
                "glob": "mini/fichas.json", "lista": "stations",
                "campo": "pictogramas_foto", "com_campo": 1,
                "soma": 2,
                "por_rotulo": {"loja": 1, "banheiro": 1}}]},
        "limites": {"max_chamadas_olho": 4, "max_tentativas": 2,
                    "tempo_max_seg": 300},
        "pronto_quando": "gabarito atingido",
    }
    spec.update(kw)
    return spec


def monta_raiz_transf(raiz):
    (raiz / "mini").mkdir(parents=True)
    (raiz / "mini" / "evidencias.json").write_text(json.dumps(
        {"evidencias": [
            {"estacao": "A", "rotulo": "loja",
             "clareza": "clara"},
            {"estacao": "A", "rotulo": "banheiro",
             "clareza": "clara"},
            {"estacao": "A", "rotulo": "loja",
             "clareza": "ambigua"}]}, ensure_ascii=False),
        encoding="utf-8")
    (raiz / "mini" / "fichas.json").write_text(json.dumps(
        {"stations": [{"name": "A"}, {"name": "B"}]},
        ensure_ascii=False), encoding="utf-8")
    (raiz / "construtor" / "receitas").mkdir(parents=True)
    rec = raiz / "construtor" / "receitas" / "teste-transf.md"
    rec.write_text(receita_md(spec_transf()), encoding="utf-8")
    return rec


check("transf: validação boa sem problemas",
      ex.valida_receita(spec_transf()) == [])
_sem_gab = spec_transf()
del _sem_gab["gabarito"]
check("transf: sem gabarito detectado",
      any("gabarito" in p for p in ex.valida_receita(_sem_gab)))
check("transf: saída fora do repo detectada",
      any("saidas" in p for p in ex.valida_receita(
          spec_transf(saidas=["../fora.json"]))))
check("transf: sem entradas detectado",
      any("entradas" in p for p in ex.valida_receita(
          spec_transf(entradas=[]))))

with tempfile.TemporaryDirectory() as td:
    raiz = Path(td)
    rec = monta_raiz_transf(raiz)
    desfecho = ex.rodar(rec, raiz=raiz,
                        transporte=transporte_transf_ok,
                        pausas=PAUSAS0)
    check("transf verde: desfecho PRONTO", desfecho == "PRONTO")
    prog = raiz / "construtor" / "transformacoes" / "teste-transf.py"
    check("transf verde: programa guardado", prog.exists())
    fichas = json.loads((raiz / "mini" / "fichas.json")
                        .read_text(encoding="utf-8"))
    por_nome = {s["name"]: s for s in fichas["stations"]}
    check("transf verde: campo gravado só onde há evidência",
          len(por_nome["A"].get("pictogramas_foto", [])) == 2
          and "pictogramas_foto" not in por_nome["B"])
    estado = json.loads((raiz / "construtor" / "estado.json")
                        .read_text(encoding="utf-8"))
    reg = estado["receitas"]["teste-transf"]
    check("transf verde: estado aponta programa + saidas",
          reg["estado"] == "pronto"
          and reg["saida"] == "construtor/transformacoes/teste-transf.py"
          and reg["saidas"] == ["mini/fichas.json"])
    buf = io.StringIO()
    with redirect_stdout(buf):
        ex.listar_entregas(raiz=raiz)
    check("transf verde: listar-entregas inclui programa e saída",
          "construtor/transformacoes/teste-transf.py"
          in buf.getvalue()
          and "mini/fichas.json" in buf.getvalue())
    rels = list((raiz / "construtor" / "relatorios").glob("*.md"))
    rel_txt = rels[0].read_text(encoding="utf-8") if rels else ""
    check("transf verde: relatório com tentativas e gabarito",
          "Tentativa 1" in rel_txt and "verde" in rel_txt
          and "gabarito atingido: sim" in rel_txt)
    # reexecução sem olho: apaga o campo e o programa guardado
    # restaura — sem transporte nenhum envolvido.
    for s in fichas["stations"]:
        s.pop("pictogramas_foto", None)
    (raiz / "mini" / "fichas.json").write_text(
        json.dumps(fichas, ensure_ascii=False), encoding="utf-8")
    check("transf reexecutar: PRONTO sem olho",
          ex.reexecutar("teste-transf", raiz=raiz) == "PRONTO")
    fichas2 = json.loads((raiz / "mini" / "fichas.json")
                         .read_text(encoding="utf-8"))
    check("transf reexecutar: campo restaurado",
          len(fichas2["stations"][0]
              .get("pictogramas_foto", [])) == 2)

with tempfile.TemporaryDirectory() as td:
    raiz = Path(td)
    rec = monta_raiz_transf(raiz)
    desfecho = ex.rodar(rec, raiz=raiz,
                        transporte=transporte_transf_fora,
                        pausas=PAUSAS0)
    check("transf vermelho: escrever fora das saídas para",
          desfecho == "PARADO")
    fichas = json.loads((raiz / "mini" / "fichas.json")
                        .read_text(encoding="utf-8"))
    check("transf vermelho: NENHUMA saída publicada",
          all("pictogramas_foto" not in s
              for s in fichas["stations"])
          and not (raiz / "construtor" / "transformacoes"
                   / "teste-transf.py").exists())
    rels = list((raiz / "construtor" / "relatorios").glob("*.md"))
    check("transf vermelho: relatório acusa a cerca das saídas",
          len(rels) == 1 and "fora das saídas" in
          rels[0].read_text(encoding="utf-8"))

with tempfile.TemporaryDirectory() as td:
    raiz = Path(td)
    rec = monta_raiz_transf(raiz)
    _seq_conserto["n"] = 0
    desfecho = ex.rodar(rec, raiz=raiz,
                        transporte=transporte_transf_conserta,
                        pausas=PAUSAS0)
    rels = list((raiz / "construtor" / "relatorios").glob("*.md"))
    rel_txt = rels[0].read_text(encoding="utf-8") if rels else ""
    check("transf conserto: 1ª quebrada, 2ª verde = PRONTO",
          desfecho == "PRONTO" and "Tentativa 2" in rel_txt)

with tempfile.TemporaryDirectory() as td:
    raiz = Path(td)
    rec = monta_raiz_transf(raiz)
    rec.write_text(receita_md(spec_transf(
        limites={"max_chamadas_olho": 4, "max_tentativas": 1,
                 "tempo_max_seg": 300})), encoding="utf-8")
    desfecho = ex.rodar(rec, raiz=raiz,
                        transporte=transporte_transf_quebrado,
                        pausas=PAUSAS0)
    check("transf teto: tentativas esgotadas param sem publicar",
          desfecho == "PARADO"
          and not (raiz / "construtor" / "transformacoes"
                   / "teste-transf.py").exists())

# Extração do programa: cerca, código cru e prosa (a 1ª
# corrida da prova no Actions parou porque os olhos
# responderam sem o bloco cercado — e o relatório perdeu as
# tentativas; os dois consertos estão cobertos aqui).
check("transf código: bloco cercado extraído",
      ex._codigo_da_resposta("```python\nprint(1)\n```")
      == "print(1)")
check("transf código: programa cru sem cerca aceito",
      (ex._codigo_da_resposta(
          "Segue o programa:\nimport json\n"
          "print(json.dumps({}))") or "")
      .startswith("import json"))
check("transf código: prosa não vira programa",
      ex._codigo_da_resposta(
          "Não consigo escrever esse programa.") is None)

with tempfile.TemporaryDirectory() as td:
    raiz = Path(td)
    rec = monta_raiz_transf(raiz)
    desfecho = ex.rodar(rec, raiz=raiz,
                        transporte=transporte_transf_cru,
                        pausas=PAUSAS0)
    check("transf olho cru: programa sem cerca roda e publica",
          desfecho == "PRONTO")

with tempfile.TemporaryDirectory() as td:
    raiz = Path(td)
    rec = monta_raiz_transf(raiz)
    rec.write_text(receita_md(spec_transf(
        limites={"max_chamadas_olho": 4, "max_tentativas": 1,
                 "tempo_max_seg": 300})), encoding="utf-8")
    desfecho = ex.rodar(rec, raiz=raiz,
                        transporte=transporte_transf_prosa,
                        pausas=PAUSAS0)
    rels = list((raiz / "construtor" / "relatorios").glob("*.md"))
    rel_txt = rels[0].read_text(encoding="utf-8") if rels else ""
    check("transf vermelho: relatório PRESERVA a tentativa e a "
          "resposta do olho",
          desfecho == "PARADO" and "Tentativa 1" in rel_txt
          and "começo da resposta" in rel_txt
          and "Desculpe" in rel_txt)

# --- auditoria 2026-12-11: env limpo + varredura de segredo
import os as _os
_os.environ["CHAVE_TESTE_SECRETA"] = "valor-secreto-de-teste-123"
_env = ex.env_limpo()
check("env limpo: segredo fora do subprocesso",
      "CHAVE_TESTE_SECRETA" not in _env
      and _env.get("PYTHONDONTWRITEBYTECODE") == "1")
check("varredura: padrao de chave aborta",
      bool(ex.varrer_segredos({"x.json": b"sb_secret_" + b"a"*20})))
check("varredura: valor exato do ambiente aborta",
      bool(ex.varrer_segredos(
          {"x.json": b"valor-secreto-de-teste-123"})))
check("varredura: saida limpa passa",
      ex.varrer_segredos({"x.json": b'{"fato": "PODE"}'}) == [])
del _os.environ["CHAVE_TESTE_SECRETA"]

check("varredura: padrao groq aborta",
      bool(ex.varrer_segredos({"x": b"gsk_" + b"a"*24})))
with tempfile.TemporaryDirectory() as td:
    _p = ex._verificar_gabarito(
        {"identicos": ["nada/*.json"],
         "contagens": [{"glob": "nada/*.json", "campo": "x",
                        "com_campo": 0, "soma": 0}]},
        Path(td), {}, Path(td))
    check("gabarito glob vazio nao e verde", len(_p) == 2)

print()
if FALHAS:
    print(f"SUITE DO CONSTRUTOR: {len(FALHAS)} FALHA(S): {FALHAS}")
    sys.exit(1)
print(f"TODOS OS TESTES DO CONSTRUTOR PASSARAM ({N['n']} checagens)")
