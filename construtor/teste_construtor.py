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
--listar-entregas.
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

print()
if FALHAS:
    print(f"SUITE DO CONSTRUTOR: {len(FALHAS)} FALHA(S): {FALHAS}")
    sys.exit(1)
print(f"TODOS OS TESTES DO CONSTRUTOR PASSARAM ({N['n']} checagens)")
