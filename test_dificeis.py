# -*- coding: utf-8 -*-
"""Testes offline do sistema ESTACIONA E SEGUE (2026-12-01).
Rede nunca; olho nunca. Cobre: estacionar com orçamento estourado,
NÃO DIZ concluído NUNCA estaciona, códigos de motivo, a passada de
refazer pegando e soltando a pilha, e o estado pendente nos dados
do montador."""
import importlib.util, json, os, sys, tempfile
from pathlib import Path

os.environ.pop("GH_TOKEN", None); os.environ.pop("GITHUB_TOKEN", None)
_RAIZ = Path(__file__).resolve().parent
if not (_RAIZ / "hunter.py").exists():
    _RAIZ = Path("/tmp/dificeis")
def _mod(nome):
    spec = importlib.util.spec_from_file_location(
        nome, str(_RAIZ / f"{nome}.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

D = _mod("dificeis")
H = _mod("hunter")
M = _mod("montagem")

FALHAS = []
def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)

TMP = Path(tempfile.mkdtemp(prefix="dificeis-"))

# ---------- orcamento ----------
ok(D.orcamento() == 12, "orcamento normal = 12 chamadas de olho")
ok(D.orcamento(redo=True) == 24, "orcamento de refazer = 24 (maior)")
ok(D.estourado(12, 12) and not D.estourado(11, 12),
   "estourado: bate no limite, nao antes")
os.environ["DIFICEIS_ORCAMENTO"] = "3"
ok(D.orcamento() == 3, "orcamento ajustavel por ambiente")
del os.environ["DIFICEIS_ORCAMENTO"]
ok(callable(getattr(H, "_EstacionaAbort", None)),
   "hunter tem a excecao de orcamento")
ok(H._orcamento_estacao() == 12, "hunter usa o orcamento normal")
os.environ["DIFICEIS_REFAZ"] = "1"
ok(H._orcamento_estacao() == 24, "hunter no refazer usa o maior")
del os.environ["DIFICEIS_REFAZ"]

# ---------- classificacao dos motivos ----------
m, _ = D.classificar({"orcamento": True})
ok(m == "TEMPO", "orcamento estourado -> TEMPO")
m, _ = D.classificar({"quota_abort": True, "orcamento": True})
ok(m is None, "cota do olho (frota) NUNCA estaciona a estacao")
m, _ = D.classificar({"site_caido": True, "lugares": 0})
ok(m == "SITE_FORA", "site oficial caido -> SITE_FORA")
m, _ = D.classificar({"lugares": 0, "fetch_falhas": 3})
ok(m == "SITE_FORA", "nenhum lugar lido, buscas falharam -> SITE_FORA")
m, _ = D.classificar({"lugares": 0, "fetch_falhas": 2, "pdf_falhas": 2})
ok(m == "PDF_ILEGIVEL", "so PDF falhou -> PDF_ILEGIVEL")
m, _ = D.classificar({"lugares": 2, "divergencias": 1})
ok(m == "DIVERGENCIA", "divergencia registrada -> DIVERGENCIA")
m, _ = D.classificar({"lugares": 1, "nav_seguida": True})
ok(m == "ANEXO", "leu, perseguiu anexos e nao capturou -> ANEXO")
m, _ = D.classificar({"lugares": 0, "eye_error": "boom"})
ok(m == "OUTRO", "resto -> OUTRO com a nota do erro")

# ---------- NAO DIZ concluido nunca estaciona ----------
res_naodiz = {
    "kind": "fato", "places": [{"layer": "oficial", "answers": [
        {"criterion": "x", "verdict": "nao_diz", "quote": ""}]}],
    "answered": 0}
ok(D.entrega_completa(res_naodiz),
   "leitura completa toda NAO DIZ = entrega COMPLETA")
ok(not D.entrega_completa({"kind": "fato", "places": [],
                           "answered": 0}),
   "sem lugares lidos nao e completa")
ok(not D.entrega_completa({"kind": "fato", "places": [{}],
                           "eye_error": "x"}),
   "com eye_error nao e completa")
ok(not D.entrega_completa({"kind": "fato", "places": [{}],
                           "parcial": True}),
   "parcial nao e completa")

# ---------- pilha: estaciona, conta, refaz pega, completa solta --
D.estacionar(TMP, 501, "道の駅 テスト (埼玉県テスト市)", "TEMPO",
             "orcamento estourou", agora="2026-12-01T10:00:00+09:00")
ok(D.esta_estacionada(TMP, 501), "estacionou com orcamento (TEMPO)")
D.estacionar(TMP, 501, "道の駅 テスト (埼玉県テスト市)", "SITE_FORA",
             "caiu", agora="2026-12-02T10:00:00+09:00")
pilha = D.carregar(TMP)
it = pilha["itens"][0]
ok(len(pilha["itens"]) == 1 and it["tentativas"] == 2
   and it["motivo"] == "SITE_FORA"
   and it["primeira_vez"].startswith("2026-12-01"),
   "re-estacionar soma tentativa, atualiza motivo, guarda a 1a vez")
D.estacionar(TMP, 502, "道の駅 ベータ (群馬県ベータ市)", "ANEXO", "",
             agora="2026-12-01T09:00:00+09:00")
ok(D.por_motivo(D.carregar(TMP)) == {"SITE_FORA": 1, "ANEXO": 1},
   "conta da pilha por motivo")

wants = [{"number": 502, "what": "b", "active": True},
         {"number": 501, "what": "a", "active": True},
         {"number": 503, "what": "c", "active": True}]
fila = D.fila_refazer(D.carregar(TMP), wants)
ok([w["number"] for w in fila] == [501, 502],
   "refazer pega SO a pilha, na ordem da pilha")

# sync do hunter sobre a MESMA pilha (BASE apontada pro TMP)
_base_real = H.BASE
H.BASE = TMP
try:
    # leitura que nao completou (site fora) -> estaciona a 503
    H._dificeis_sync({"number": 503, "what": "道の駅 ガンマ (栃木県)"},
                     {"kind": "fato", "places": [],
                      "sinais_dificeis": {"fetch_falhas": 2,
                                          "pdf_falhas": 0,
                                          "nav_seguida": False}})
    ok(D.esta_estacionada(TMP, 503),
       "sync: leitura sem lugares + buscas falhas estaciona (SITE_FORA)")
    # leitura completa toda NAO DIZ -> NAO estaciona, e solta a 501
    H._dificeis_sync({"number": 504, "what": "道の駅 デルタ"},
                     dict(res_naodiz))
    ok(not D.esta_estacionada(TMP, 504),
       "sync: NAO DIZ concluido NUNCA entra na pilha")
    H._dificeis_sync({"number": 501, "what": "a"}, dict(res_naodiz))
    ok(not D.esta_estacionada(TMP, 501),
       "sync: completou (mesmo NAO DIZ) -> sai da pilha")
    # cota da frota -> nao estaciona
    H._dificeis_sync({"number": 505, "what": "道の駅 ゼータ"},
                     {"kind": "fato", "places": [],
                      "quota_abort": True, "eye_error": "429"})
    ok(not D.esta_estacionada(TMP, 505),
       "sync: aborto por cota nao estaciona")
    # orcamento carimbado pela hunt_fact -> TEMPO
    H._dificeis_sync({"number": 506, "what": "道の駅 イータ"},
                     {"kind": "fato", "places": [{"layer": "oficial"}],
                      "parcial": True, "eye_error": "estacionada",
                      "estacionada": {"motivo": "TEMPO", "nota": "x"}})
    ok(D.esta_estacionada(TMP, 506)
       and D.carregar(TMP)["itens"][-1]["motivo"] == "TEMPO",
       "sync: orcamento carimbado estaciona como TEMPO")
finally:
    H.BASE = _base_real

ok(D.desestacionar(TMP, 502), "desestacionar tira da pilha")
ok(not D.desestacionar(TMP, 502), "desestacionar de novo = ja saiu")

# ---------- conta do turno no livro-razao ----------
D.registrar_resumo(TMP, {"lidas_ok": 5, "nao_diz_concluidas": 2,
                         "estacionadas": 1,
                         "estacionadas_por_motivo": {"TEMPO": 1},
                         "pilha_total": 3})
raz = json.loads((TMP / "dificeis-resumo.json").read_text(
    encoding="utf-8"))
ok(raz["corridas"][-1]["lidas_ok"] == 5
   and raz["corridas"][-1]["estacionadas_por_motivo"] == {"TEMPO": 1},
   "conta do turno gravada no livro-razao")

# ---------- estado pendente nos dados do montador ----------
rec = M._registro_pendente(
    {"cad_nome": "テスト", "municipio": "テスト市"},
    {"motivo": "PDF_ILEGIVEL", "estacionada_em": "2026-12-01T10:00:00",
     "tentativas": 3, "want_number": 777})
ok(rec["passada"] == "pendente" and rec["lido_em"] is None
   and rec["banho"]["tem"] is None
   and rec["pet"]["verdict"] is None
   and rec["fechamento"]["verdict"] is None
   and rec["pendente"]["motivo"] == "PDF_ILEGIVEL",
   "ficha pendente do montador: marcada, SEM nenhum veredito")
ok("s.v.pend" in M.JS and "LEITURA PENDENTE" in M.JS,
   "a pagina do diretorio mostra LEITURA PENDENTE")

print()
if FALHAS:
    print(f"FALHOU: {len(FALHAS)} teste(s): {FALHAS}")
    sys.exit(1)
print("TODOS OS TESTES DAS DIFICEIS PASSARAM")
