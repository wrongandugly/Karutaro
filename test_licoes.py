# -*- coding: utf-8 -*-
"""Testes offline do laco de licoes (2026-12-01).
Rede nunca; olho nunca — so o validador, o portao, a colheita
e o canary, deterministas."""
import importlib.util, json, sys, tempfile
from pathlib import Path

_alvo = Path(__file__).resolve().parent / "licoes.py"
spec = importlib.util.spec_from_file_location("licoes", str(_alvo))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

FALHAS = []
def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)

def licao_base(**kw):
    d = {
        "id": "L900", "created_run": "teste",
        "situation": "O olho respondeu um criterio com uma "
                     "mencao generica da pagina.",
        "did": "A leitura aceitou a primeira mencao do tema.",
        "result": "O gabarito marcou erro: o esperado era nao_diz.",
        "lesson": "Ao ler um criterio, so conte a mencao quando a "
                  "citacao ligar o tema a atividade perguntada; "
                  "mencao em contexto de outro servico nao "
                  "responde — procure o trecho da regra da "
                  "atividade antes de concluir.",
        "evidence": {"quote": "gabarito: esperado nao_diz, "
                              "obtido sim (selftest)",
                     "url": "https://example.jp/pagina"},
        "status": "provisoria", "passes": 0, "historico": [],
    }
    d.update(kw)
    return d

# ---------- validador: formato ----------
ok(L.validar_licao(licao_base())[0],
   "validador: licao de metodo bem-formada passa")
ok(not L.validar_licao(licao_base(evidence={"quote": "",
                                            "url": "https://x"}))[0],
   "validador: sem prova (quote vazio) rejeita")
ok(not L.validar_licao(licao_base(lesson="curta"))[0],
   "validador: licao curta demais rejeita")
sem_campo = licao_base(); del sem_campo["did"]
ok(not L.validar_licao(sem_campo)[0],
   "validador: campo ausente rejeita")

# ---------- validador: metodo, nao conclusao ----------
ok(not L.validar_licao(licao_base(
    lesson="Na pagina da estacao X, responda sim quando houver "
           "mencao a criancas na tabela de precos do banho."))[0],
   "validador: 'responda sim' (veredito) rejeita")
ok(not L.validar_licao(licao_base(
    lesson="No QUERO Nº 103, o banho e sim; aplique isso nas "
           "paginas parecidas com a dele daqui pra frente."))[0],
   "validador: veredito de lugar especifico (Nº) rejeita")
ok(not L.validar_licao(licao_base(
    lesson="Quando a pagina nao trouxer a regra, presuma pelo "
           "contexto do site mesmo sem citacao direta do tema."))[0],
   "validador: afrouxar a citacao (presuma/sem citacao) rejeita")
ok(not L.validar_licao(licao_base(
    lesson="Consulte https://example.jp/faq e copie o veredito "
           "de la para paginas do mesmo grupo de estacoes."))[0],
   "validador: URL na licao (lugar especifico) rejeita")

# ---------- validador: metodo sobre segurar NAO DIZ passa ----------
# Correcao de 2026-12-02 (familia C2): a palavra "veredito"
# matava metodo legitimo — 8 das 10 rejeicoes do laco. Metodo
# que MANDA SEGURAR o nao_diz e a doutrina, nao contrabando.
ok(L.validar_licao(licao_base(
    lesson="Não confunda a menção nominal a uma instalação com "
           "a confirmação de um serviço; se o preço não estiver "
           "explícito, mantenha o veredito como 'nao_diz'."))[0],
   "validador C2: 'mantenha o veredito como nao_diz' passa")
ok(L.validar_licao(licao_base(
    lesson="Mecanismo de erro: confusão entre menção de "
           "categoria e prova de existência. Se o termo for "
           "apenas um rótulo de seção, o veredito deve ser "
           "'nao_diz'."))[0],
   "validador C2: 'o veredito deve ser nao_diz' (condicional) passa")
ok(L.validar_licao(licao_base(
    lesson="Verify that the extracted citation contains the "
           "specific data point (e.g., price) before answering; "
           "otherwise record \"nao_diz\"."))[0],
   "validador C2: 'record nao_diz' (EN) passa")
ok(L.validar_licao(licao_base(
    lesson="Exija citação direta que mencione o tema; se não "
           "houver, mantenha \"nao_diz\" e procure a página da "
           "regra antes de concluir a leitura."))[0],
   "validador C2: 'mantenha nao_diz' passa")
# ...mas o contrabando de verdade continua rejeitado:
ok(not L.validar_licao(licao_base(
    lesson="Para estações de montanha com neve no site, o "
           "veredito é sim; aplique a mesma leitura nas "
           "páginas parecidas que vierem depois."))[0],
   "validador C2: 'o veredito é sim' (afirmacao) ainda rejeita")
ok(not L.validar_licao(licao_base(
    lesson="Quando a tabela de preços aparecer completa, o "
           "criterio banho = sim e o de crianca = sim tambem, "
           "sem precisar de outra confirmacao na pagina."))[0],
   "validador C2: 'criterio = sim' (ditado) ainda rejeita")
ok(not L.validar_licao(licao_base(
    lesson="Responda nao sempre que a pagina for de portal "
           "de turismo regional, mesmo com a regra escrita "
           "na pagina oficial do lugar perguntado."))[0],
   "validador C2: 'responda nao' ainda rejeita")

# ---------- julgamento -> segura (nao rejeita no validador) ----------
julg = licao_base(lesson="Provavelmente a pagina esconde a "
                         "regra; procure com mais calma no rodape "
                         "e nos avisos antes de concluir.")
ok(L.validar_licao(julg)[0] and L.eh_julgamento(julg),
   "julgamento: passa no formato mas eh_julgamento marca")

# ---------- contradicao ----------
arm = ("# ARMADILHAS\nA coleira (_quote_ok): citacao que nao "
       "esta na pagina derruba o veredito pra NAO DIZ.")
segura, motivo = L.checar_contradicao(
    licao_base(lesson="Para ganhar tempo, ignore a citacao "
                      "quando o tema aparecer muitas vezes na "
                      "pagina inteira do lugar lido."),
    arm, "")
ok(segura, "contradicao: 'ignore a citacao' segura pro Jarbas")
segura2, _ = L.checar_contradicao(licao_base(), arm, "")
ok(not segura2, "contradicao: licao de metodo limpa nao segura")

# ---------- portao: caminhos ----------
def _ambiente(tmp):
    tmp = Path(tmp)
    (tmp / "licoes").mkdir(exist_ok=True)
    L.ATIVAS_FILE = tmp / "licoes" / "ativas.md"
    L.SEGURADAS_FILE = tmp / "licoes" / "seguradas.md"
    L.CANARY_FILE = tmp / "licoes" / "canary.json"
    L.ARMADILHAS_FILE = tmp / "ARMADILHAS.md"
    L.ATIVAS_FILE.write_text("# ativas\n", encoding="utf-8")
    L.SEGURADAS_FILE.write_text("# seguradas\n", encoding="utf-8")
    L.ARMADILHAS_FILE.write_text(arm, encoding="utf-8")
    return {"desde": "teste",
            "totais": {k: 0 for k in (
                "reads_done", "doubts_escalated", "invalidations",
                "lessons_proposed", "lessons_promoted",
                "lessons_rejected", "lessons_held_for_jarbas")},
            "por_corrida": []}

with tempfile.TemporaryDirectory() as tmp:
    m = _ambiente(tmp)
    p3 = licao_base(id="L901", passes=3)
    props = [p3]
    L.aplicar_portao(props, m)
    ok(p3["status"] == "promovida",
       "portao: 3 passes + metodo limpo = promovida")
    ok("[L901]" in L.ATIVAS_FILE.read_text(encoding="utf-8"),
       "portao: promovida entrou em ativas.md")
    can = json.loads(L.CANARY_FILE.read_text(encoding="utf-8"))
    ok(can["pendentes"] and can["pendentes"][0]["lesson_id"] == "L901",
       "portao: promocao abriu canary")

with tempfile.TemporaryDirectory() as tmp:
    m = _ambiente(tmp)
    p2 = licao_base(id="L902", passes=2)
    L.aplicar_portao([p2], m)
    ok(p2["status"] == "provisoria",
       "portao: 2 passes (< K=3) continua provisoria")

with tempfile.TemporaryDirectory() as tmp:
    m = _ambiente(tmp)
    conf = licao_base(
        id="L903", passes=3,
        lesson="Para ganhar tempo, ignore a citacao quando o "
               "tema aparecer muitas vezes na pagina inteira.")
    L.aplicar_portao([conf], m)
    ok(conf["status"] == "segurada",
       "portao: conflito com ARMADILHAS = segurada (nunca promove)")
    ok("L903" in L.SEGURADAS_FILE.read_text(encoding="utf-8"),
       "portao: segurada registrada em seguradas.md")

with tempfile.TemporaryDirectory() as tmp:
    m = _ambiente(tmp)
    jul = licao_base(id="L904", passes=3, lesson=julg["lesson"])
    L.aplicar_portao([jul], m)
    ok(jul["status"] == "segurada",
       "portao: tom de julgamento = segurada pro Jarbas")

with tempfile.TemporaryDirectory() as tmp:
    m = _ambiente(tmp)
    ruim = licao_base(id="L905", passes=3,
                      lesson="responda sim sempre")
    L.aplicar_portao([ruim], m)
    ok(ruim["status"] == "rejeitada",
       "portao: veredito/conclusao = rejeitada")

# ---------- registrar passe ----------
cand = licao_base(id="L906",
                  alvo={"tipo": "gabarito", "caso": "Shibu Onsen",
                        "criterio": "crianca", "url": "https://x"})
st = {"passed": 5, "total": 5,
      "results": [{"name": "Shibu Onsen day-use — silencio",
                   "ok": True}]}
ok(L.registrar_passe([], cand, st, 4) and cand["passes"] == 1,
   "passe: alvo certo + suite melhorou = conta")
cand2 = licao_base(id="L907",
                   alvo={"tipo": "gabarito", "caso": "Shibu Onsen",
                         "criterio": "crianca", "url": "https://x"})
st_reg = {"passed": 3, "total": 5,
          "results": [{"name": "Shibu Onsen day-use", "ok": True}]}
ok(not L.registrar_passe([], cand2, st_reg, 4)
   and cand2["passes"] == 0,
   "passe: alvo certo mas suite regrediu = nao conta")
cand3 = licao_base(id="L908",
                   alvo={"tipo": "gabarito", "caso": "Shibu Onsen",
                         "criterio": "crianca", "url": "https://x"})
st_fail = {"passed": 4, "total": 5,
           "results": [{"name": "Shibu Onsen day-use",
                        "ok": False}]}
ok(not L.registrar_passe([], cand3, st_fail, 4),
   "passe: alvo errado = nao conta")

# ---------- colheita (fixture Shibu) ----------
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / "selftest.json").write_text(json.dumps({
        "at": "2026-11-30T19:23:22+09:00", "passed": 4, "total": 5,
        "results": [{"name": "Shibu Onsen day-use", "ok": False,
                     "diff": {"crianca": ["nao_diz", "sim"]}},
                    {"name": "Outro", "ok": True, "diff": {}}]}),
        encoding="utf-8")
    (tmp / "gabarito.json").write_text(json.dumps([
        {"name": "Shibu Onsen day-use",
         "url": "https://shibuonsen.net/guide/day-use-onsen/"}]),
        encoding="utf-8")
    (tmp / "changes.json").write_text("[]", encoding="utf-8")
    divs = L.colher_divergencias(tmp)
    ok(len(divs) == 1 and divs[0]["tipo"] == "gabarito"
       and divs[0]["criterio"] == "crianca"
       and divs[0]["esperado"] == "nao_diz"
       and divs[0]["obtido"] == "sim",
       "colheita: diff do gabarito vira divergencia com prova")

# ---------- canary ----------
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    L.BASE = tmp
    L.CANARY_FILE = tmp / "canary.json"
    L.CANARY_FILE.write_text(json.dumps({"pendentes": [{
        "lesson_id": "L901", "desde": "2026-12-01T00:00:00+09:00",
        "necessarias": 2, "estacoes": []}]}), encoding="utf-8")
    for n, quando in ((301, "2026-12-01T01:00:00+09:00"),
                      (302, "2026-12-01T02:00:00+09:00"),
                      (303, "2026-12-01T03:00:00+09:00")):
        (tmp / f"results-{n}.json").write_text(json.dumps({
            "kind": "fato", "want_number": n, "swept_at": quando,
            "places": [{"layer": "oficial"}]}), encoding="utf-8")
    L.canary()
    can = json.loads(L.CANARY_FILE.read_text(encoding="utf-8"))
    ok(can["pendentes"][0]["estacoes"] == [301, 302],
       "canary: marca so as N primeiras leituras pos-promocao")

# ---------- portao: 3 falhas no alvo = segurada ----------
with tempfile.TemporaryDirectory() as tmp:
    m = _ambiente(tmp)
    presa = licao_base(id="L906", passes=0, historico=[
        {"passe": False}, {"passe": False}, {"passe": False}])
    L.aplicar_portao([presa], m)
    ok(presa["status"] == "segurada",
       "portao: 3 tentativas sem passe = segurada pro Jarbas")
    prog = licao_base(id="L907", passes=1, historico=[
        {"passe": False}, {"passe": False}, {"passe": False}])
    L.aplicar_portao([prog], m)
    ok(prog["status"] == "provisoria",
       "portao: quem ja tem passe nao e segurada pela regra")

# ---------- normalizar: mescla de corridas nao corrompe ----------
a = licao_base(id="L001", dedo="abc123", status="provisoria",
               passes=0,
               historico=[{"at": "t1", "passe": False}])
b = licao_base(id="L001", dedo="abc123", status="provisoria",
               passes=1, lesson="Outra redacao da mesma licao, "
               "vinda da corrida gemea, com o mesmo dedo.",
               historico=[{"at": "t2", "passe": True}])
c = licao_base(id="L002", dedo="zzz999", status="rejeitada")
norm = L._normalizar([a, b, c])
ok(len(norm) == 2, "normalizar: duplicata por dedo funde num so")
fundida = [p for p in norm if p["dedo"] == "abc123"][0]
ok(fundida["passes"] == 1 and len(fundida["historico"]) == 2,
   "normalizar: historicos unem e passes = maximo")
m_fake = {"totais": {}}
L._recontar(m_fake, norm)
ok(m_fake["totais"]["lessons_proposed"] == 2
   and m_fake["totais"]["lessons_rejected"] == 1,
   "recontar: totais derivados do arquivo")

# ---------- B4/B12: contadores derivados, nunca somados ----------
# Auditoria 2026-12-02: reads/doubts/invalidations eram bump
# aditivo sobre janela movel de 2h recontada por toda corrida
# (B4) e invalidations ficava 0 porque so contava dentro do
# corte de 10, onde a memoria_viva (ultima prioridade) nunca
# entrava (B12). Os testes abaixo teriam pego os dois.
def _fixture_contadores(tmp):
    """Entregas + changes + propostas sinteticos, com a conta
    de cabeca: entregas distintas desde `desde` = 3 (uma antes
    de `desde` e uma sem places NAO contam; a repetida na lista
    da corrida ja esta no disco); duvidas distintas = 4 (dedos
    das propostas {d1,d2} + dedos_contados da corrida {d2,d3}
    + guardados {d4}); invalidacoes = 3 (2 diffs distintos no
    changes.json — um repetido nao conta — + 1 dedo persistido
    por corrida alem do corte)."""
    tmp = Path(tmp)
    (tmp / "results-501.json").write_text(json.dumps({
        "kind": "fato", "want_number": 501,
        "swept_at": "2026-12-01T22:00:00+09:00",
        "places": [{"layer": "oficial"}]}), encoding="utf-8")
    (tmp / "results-502.json").write_text(json.dumps({
        "kind": "fato", "want_number": 502,
        "swept_at": "2026-12-01T23:00:00+09:00",
        "places": [{"layer": "oficial"}]}), encoding="utf-8")
    (tmp / "results-500.json").write_text(json.dumps({
        "kind": "fato", "want_number": 500,
        "swept_at": "2026-12-01T10:00:00+09:00",
        "places": [{"layer": "oficial"}]}), encoding="utf-8")
    (tmp / "results-503.json").write_text(json.dumps({
        "kind": "fato", "want_number": 503,
        "swept_at": "2026-12-01T23:30:00+09:00",
        "places": []}), encoding="utf-8")
    (tmp / "changes.json").write_text(json.dumps([
        {"name": "Lugar A", "url": "https://a.jp/",
         "diffs": [{"criterion": "banho"},
                   {"criterion": "crianca"}]},
        {"name": "Lugar A", "url": "https://a.jp/",
         "diffs": [{"criterion": "banho"}]}]), encoding="utf-8")
    props = [licao_base(id="LA", dedo="d1"),
             licao_base(id="LB", dedo="d2", status="rejeitada")]
    m = {"desde": "2026-12-01T21:34:46+09:00",
         "totais": {k: 0 for k in (
             "reads_done", "doubts_escalated", "invalidations",
             "lessons_proposed", "lessons_promoted",
             "lessons_rejected", "lessons_held_for_jarbas")},
         "contados": {"dedos_duvidas": ["d4"]},
         "por_corrida": [{
             "at": "2026-12-01T23:40:00+09:00", "run": "fx",
             "entregas_contadas": ["results-501.json",
                                    "results-599.json"],
             "dedos_contados": ["d2", "d3"],
             "dedos_invalidacoes": ["inv-extra"]}]}
    return m, props

with tempfile.TemporaryDirectory() as tmp:
    m, props = _fixture_contadores(tmp)
    L._recontar(m, props, base=Path(tmp))
    tot = m["totais"]
    ok(tot["reads_done"] == 3,
       "B4 derivacao: reads = entregas distintas desde desde "
       "(disco + lista da corrida, sem repetir)")
    ok(tot["doubts_escalated"] == 4,
       "B4 derivacao: doubts = dedos distintos (propostas + "
       "colheita persistida + guardados)")
    ok(tot["invalidations"] == 3,
       "B12 derivacao: invalidations = flips distintos do "
       "changes.json + dedo persistido na colheita")

with tempfile.TemporaryDirectory() as tmp:
    m, props = _fixture_contadores(tmp)
    L._recontar(m, props, base=Path(tmp))
    antes = dict(m["totais"])
    L._recontar(m, props, base=Path(tmp))
    L._recontar(m, props, base=Path(tmp))
    ok(m["totais"] == antes,
       "B4 idempotencia: contar 3x sobre os mesmos registros "
       "nao infla nenhum contador")

# (c) corrida com >10 divergencias: a contagem da colheita
# registra as duvidas DISTINTAS, nao o teto de apresentacao.
divs15 = [{"tipo": "gabarito", "dedo": f"g{i}"} for i in range(9)]
divs15 += [{"tipo": "contradicao", "dedo": f"c{i}"}
           for i in range(3)]
divs15 += [{"tipo": "memoria_viva", "dedo": f"m{i}"}
           for i in range(3)]
cont = L._contagem_colheita(divs15)
ok(len(cont["dedos_contados"]) == 15
   and cont["apresentacoes_ao_olho"] == 10,
   "B4 corte: 15 divergencias colhidas = 15 dedos contados; "
   "10 e so apresentacoes_ao_olho")
m15 = {"desde": "2026-12-01T21:34:46+09:00", "totais": {},
       "por_corrida": [{"dedos_contados": cont["dedos_contados"],
                        "dedos_invalidacoes":
                            cont["dedos_invalidacoes"]}]}
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "changes.json").write_text("[]",
                                            encoding="utf-8")
    L._recontar(m15, [], base=Path(tmp))
    ok(m15["totais"]["doubts_escalated"] == 15,
       "B4 corrida >10: doubts_escalated registra 15 distintas, "
       "nao o teto 10")
    ok(m15["totais"]["invalidations"] == 3,
       "B12 corrida >10: invalidations conta os 3 flips da "
       "colheita, alem do corte")

# B12 direto: memoria_viva DEPOIS da posicao do corte (ultima
# prioridade, corte saturado pelos tipos fortes) conta igual —
# a contagem e da colheita, nao da lista cortada.
divs_corte = ([{"tipo": "gabarito", "dedo": f"g{i}"}
               for i in range(10)]
              + [{"tipo": "memoria_viva", "dedo": "flip-tarde"}])
cont2 = L._contagem_colheita(divs_corte)
ok(cont2["dedos_invalidacoes"] == ["flip-tarde"]
   and cont2["apresentacoes_ao_olho"] == 10,
   "B12: flip alem do corte entra nas invalidacoes da colheita")

print()
if FALHAS:
    print(f"FALHARAM {len(FALHAS)}: {FALHAS}")
    sys.exit(1)
print("TODOS OS TESTES DO LACO PASSARAM")
