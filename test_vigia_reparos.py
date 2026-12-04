# -*- coding: utf-8 -*-
"""Testes offline dos reparos SAFE-REPAIRS VIGIA/HUNTER
(auditoria 2026-12-02: B2, B5, B11, B26, B27, B39) + integracao
B32/B14 do chamador em hunter.main. Rede nunca."""
import importlib.util, json, os, subprocess, sys, tempfile
from pathlib import Path

os.environ.pop("GH_TOKEN", None)
os.environ.pop("GITHUB_TOKEN", None)
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))


def _load(nome, arquivo):
    spec = importlib.util.spec_from_file_location(nome, str(arquivo))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


H = _load("hunter_vigia", BASE / "hunter.py")
ISB = _load("intake_sb_vigia", BASE / "intake_sb.py")

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


# ---------- B2: classificador contra o plano JP ----------
WANT116 = {"number": 116, "what": "Bota para snow número 29",
           "details": "", "ceiling": 5000, "kind": "produto"}
JP116 = ["スノーボードブーツ", "スノーボードブーツ 29cm",
         "スノーボードブーツ 29cm 中古"]
TERROR = {"title": "[1円〜]TERRORスノーボードブーツ "
                   "ブラック×レッド 29cm",
          "price": 1, "url": "https://example.jp/terror",
          "source": "Fake", "kind": "auction"}


def classifica(item, want=WANT116, jp=JP116, teto=5000):
    grupos = H._term_groups(want, jp)
    return H.classify_generic(item, H.norm(item["title"]),
                              H.tokens_of(want["what"]),
                              H.norm(want["what"]), teto,
                              term_groups=grupos)


ok(H.tokens_of(WANT116["what"]) ==
   ["bota", "para", "snow", "número", "29"],
   "B2: tokens crus do 116 sao os da auditoria (pre-condicao)")
tier, reason, _ = classifica(TERROR)
ok(tier == "fit", "B2/116: TERROR スノーボードブーツ 29cm = fit "
                  f"(veio {tier}: {reason})")
# os exemplos GRAVADOS da auditoria B2 passam pelo classificador novo.
# A evidência é a fixture CONGELADA fixtures/results-116-auditoria-b2.json
# (blob do commit aeea13e, swept_at 2026-11-30: 648 varridos / 0 fits —
# procedência em fixtures/PROVENIENCIA.md). O results-116.json vivo da
# raiz é reescrito a cada recaça (2026-12-04: 544/26) e NÃO é a
# evidência do caso: apontar o check pro vivo foi a falha P2 que o
# robô diagnostico registra (teste encostado em arquivo vivo).
res116 = BASE / "fixtures" / "results-116-auditoria-b2.json"
if res116.exists():
    gravados = json.loads(res116.read_text(encoding="utf-8"))
    ok(gravados.get("fits_total") == 0 and gravados.get("swept") == 648,
       "B2/116: fixture da auditoria confirma 648 varridos / 0 fits")
    for ex in gravados.get("examples", []):
        t_ex, _, _ = classifica(ex)
        if "TERROR" in ex["title"]:
            ok(t_ex == "fit", "B2/116: exemplo gravado TERROR "
                              "reclassifica como fit")
        else:
            ok(t_ex != "fit", "B2/116: exemplo gravado fora do "
                              f"assunto segue fora ({t_ex})")
else:
    ok(False, "B2/116: fixture da auditoria ausente — caso gravado "
              "nao pode ser provado")
# tamanho com fronteira: 129 e 290 NAO sao 29; 29.0 e 29cm sao
t129, _, _ = classifica({"title": "スノーボードブーツ 129cm",
                         "price": 100})
ok(t129 != "fit", "B2: '129cm' nao casa o tamanho 29")
t290, _, _ = classifica({"title": "スノーボードブーツ 290cm",
                         "price": 100})
ok(t290 != "fit", "B2: '290cm' nao casa o tamanho 29")
t290b, _, _ = classifica({"title": "スノーボードブーツ 29.0cm",
                          "price": 100})
ok(t290b == "fit", "B2: '29.0cm' casa o tamanho 29")
# caminho sem plano JP: sinonimos JP + stopwords fora
grupos_pt = H._term_groups(WANT116, [])
tier_pt, reason_pt, _ = H.classify_generic(
    TERROR, H.norm(TERROR["title"]), H.tokens_of(WANT116["what"]),
    H.norm(WANT116["what"]), 5000, term_groups=grupos_pt)
ok(tier_pt == "fit", "B2: sem plano JP, sinonimos JP + stopwords "
                     f"fora dao fit ({tier_pt}: {reason_pt})")
ok(all(g["label"] not in ("para", "número", "numero")
       for g in grupos_pt),
   "B2: stopwords PT nao viram termo obrigatorio")

# B2+B26 via hunt() com fonte falsa (sem rede)
_tmp = Path(tempfile.mkdtemp(prefix="vigia-hunt-"))
_base_real, _track_real = H.BASE, H.TRACK_FILE
H.BASE, H.TRACK_FILE = _tmp, _tmp / "track.json"
H._prod_queries_for = lambda w: list(JP116)


def _hunt_com(itens):
    H.SOURCES = [("Fake", lambda q: [dict(i) for i in itens])]
    return H.hunt(dict(WANT116))


r_fit = _hunt_com([TERROR])
ok(r_fit["fits_total"] == 1, "B2: hunt() com o TERROR = 1 fit")
ok(not r_fit.get("requer_reclassificacao"),
   "B26: hunt() com fit nao ganha carimbo de reclassificacao")
r_zero = _hunt_com([{"title": "作りおきのラクうま野菜おかず350 料理本",
                     "price": 300, "url": "https://example.jp/livro",
                     "source": "Fake", "kind": "classified"}])
ok(r_zero["fits_total"] == 0 and r_zero.get("requer_reclassificacao"),
   "B26: hunt() 0 fits por classificacao ganha "
   "requer_reclassificacao")
# guarda de frescor do produto (B26)
fresco = {"swept_at": H.datetime.now(H.JST).isoformat(
              timespec="seconds"), "fits_total": 2}
(_tmp / "results-116.json").write_text(
    json.dumps(fresco), encoding="utf-8")
ok(H._produto_fresco_anterior(WANT116) is not None,
   "B26: entrega de produto fresca (<20h, com fits) e reusada")
(_tmp / "results-116.json").write_text(
    json.dumps({**fresco, "requer_reclassificacao": True}),
    encoding="utf-8")
ok(H._produto_fresco_anterior(WANT116) is None,
   "B26: entrega carimbada requer_reclassificacao NAO e fresca")
(_tmp / "results-116.json").write_text(
    json.dumps({**fresco, "fits_total": 0}), encoding="utf-8")
ok(H._produto_fresco_anterior(WANT116) is None,
   "B26: entrega com fits_total 0 NAO e fresca")
H.BASE, H.TRACK_FILE = _base_real, _track_real

# ---------- B5: guarda de nome-lixo nos places ----------
lugares = [
    {"name": "nao_diz", "url": "https://example.jp/a"},
    {"name": "道の駅○○ 食べログ https://tabelog.com/x/",
     "url": "https://example.jp/b"},
    {"name": "道の駅○○ | Instagram https://www.instagram.com/x/",
     "url": "https://example.jp/c"},
    {"name": "和", "url": "https://example.jp/wa"},
    {"name": "錦", "url": "https://example.jp/nishiki"},
    {"name": "道の駅 三笠", "url": "https://example.jp/mikasa"},
]
base5 = {}
kept = H._filtrar_places_lixo([dict(p) for p in lugares], base5)
nomes_kept = [p["name"] for p in kept]
ok("nao_diz" not in nomes_kept, "B5: 'nao_diz' quarentenado")
ok(all("tabelog" not in n for n in nomes_kept),
   "B5: titulo Tabelog + URL quarentenado")
ok(all("instagram" not in n.lower() for n in nomes_kept),
   "B5: titulo Instagram + URL quarentenado")
ok("和" in nomes_kept, "B5: '和' (cadastro oficial) PASSA")
ok("錦" in nomes_kept, "B5: '錦' (cadastro oficial) PASSA")
ok("道の駅 三笠" in nomes_kept, "B5: nome normal passa")
ok(len(base5.get("places_quarentena") or []) == 3,
   "B5: quarentena contada + listada (3 nomes)")

# ---------- B11: predicado unico de entrega ----------
ok(not ISB.entrega_valida({"eye_error": True, "places": [{"name": "x"}]},
                          "fato"),
   "B11: entrega com eye_error NAO e entregue")
ok(not ISB.entrega_valida({"swept": 648, "fits_total": 0}, "produto"),
   "B11: produto com fits_total 0 NAO e entregue (caso 116)")
ok(not ISB.entrega_valida({"places": []}, "fato"),
   "B11: fato com places vazio NAO e entregue")
ok(ISB.entrega_valida({"places": [{"name": "道の駅 三笠"}]}, "fato"),
   "B11: fato real com places e entregue")
ok(ISB.entrega_valida({"swept": 10, "fits_total": 3}, "produto"),
   "B11: produto real com fits e entregue")
ok(not ISB.entrega_valida({"swept": 10, "fits_total": 3,
                           "requer_reclassificacao": True}, "produto"),
   "B11/B26: produto carimbado NAO e entregue")

# ---------- B26: pista expressa recaça o carimbado ----------
try:
    import corrida as CORR
    _tmpc = Path(tempfile.mkdtemp(prefix="vigia-corrida-"))
    (_tmpc / "wants.json").write_text(json.dumps([
        {"number": 901, "what": "Produto entregue", "kind": "produto",
         "active": True, "pedido_id": "p-901"},
        {"number": 902, "what": "Bota para snow número 29",
         "kind": "produto", "active": True, "pedido_id": "p-902"},
    ]), encoding="utf-8")
    (_tmpc / "results-901.json").write_text(json.dumps(
        {"swept": 10, "fits_total": 2}), encoding="utf-8")
    (_tmpc / "results-902.json").write_text(json.dumps(
        {"swept": 648, "fits_total": 0,
         "requer_reclassificacao": True}), encoding="utf-8")
    cacados = []
    CORR.BASE = _tmpc
    CORR.intake_sb.main = lambda: 0
    CORR.hunter.JINA_KEY = ""
    CORR.hunter.log = lambda *a, **k: None
    CORR.hunter._grava_entrega = lambda w, r: True

    def _fake_hunt(w):
        cacados.append(w["number"])
        return {"kind": "produto", "want_number": w["number"],
                "swept_at": CORR.hunter.datetime.now(
                    CORR.hunter.JST).isoformat(timespec="seconds"),
                "places": [], "fits": [{}], "fits_total": 1}

    CORR.hunter.hunt = _fake_hunt
    CORR.main()
    ok(cacados == [902], "B26: corrida pula o entregue e recaça "
                         f"o carimbado (caçados: {cacados})")
except Exception as e:
    ok(False, f"B26: integracao da corrida falhou "
              f"({type(e).__name__}: {e})")

# ---------- B27: reconciliacao de pedidos ----------
wants_locais = [{"number": 7, "pedido_id": "p-ok", "active": True}]
ok(ISB._destino_orfao({"id": "p-ok", "o_que": "algo"},
                      wants_locais) is None,
   "B27: 'cacando' com QUERO local nao e orfao")
d_orfao = ISB._destino_orfao({"id": "p-x", "o_que": "Bota 29"},
                             wants_locais)
ok(d_orfao and d_orfao[0] == "novo",
   "B27: 'cacando' orfao volta pra 'novo' com motivo")
d_vazio = ISB._destino_orfao({"id": "p-y", "o_que": "  "},
                             wants_locais)
ok(d_vazio and d_vazio[0] == "arquivado",
   "B27: 'cacando' orfao com o_que vazio e arquivado")
# main() com o REST simulado: orfao reconcilia, vazio arquiva
_tmpi = Path(tempfile.mkdtemp(prefix="vigia-intake-"))
(_tmpi / "wants.json").write_text("[]", encoding="utf-8")
patches = []


def _sb_fake(method, path, payload=None):
    if method == "GET" and "status=eq.cacando" in path:
        return [{"id": "p-orfao", "o_que": "Bota 29"}]
    if method == "GET" and "status=eq.novo" in path:
        return [{"id": "p-vazio", "o_que": "", "tipo": "produto"}]
    if method == "PATCH":
        patches.append((path, payload))
        return None
    return None


_sb_real, _secret_real = ISB.sb, ISB.SECRET
_wf_real, _lf_real, _base_isb = ISB.WANTS_FILE, ISB.LOG_FILE, ISB.BASE
ISB.sb, ISB.SECRET = _sb_fake, "segredo-teste"
ISB.WANTS_FILE, ISB.LOG_FILE, ISB.BASE = (
    _tmpi / "wants.json", _tmpi / "hunter.log", _tmpi)
try:
    ISB.main()
finally:
    ISB.sb, ISB.SECRET = _sb_real, _secret_real
    ISB.WANTS_FILE, ISB.LOG_FILE, ISB.BASE = _wf_real, _lf_real, _base_isb
ok(any("p-orfao" in p and (pl or {}).get("status") == "novo"
       for p, pl in patches),
   "B27: main() reconcilia o orfao 'cacando' -> 'novo'")
ok(any("p-vazio" in p and (pl or {}).get("status") == "arquivado"
       for p, pl in patches),
   "B27: main() arquiva na hora o pedido com o_que vazio")

# ---------- B39: _norm com acentos e pontuacao ----------
ok(ISB._norm("número 29") == ISB._norm("numero 29"),
   "B39: 'número 29' == 'numero 29' no intake_sb")
ok(ISB._norm("Bota, número 29!") == ISB._norm("bota numero 29"),
   "B39: pontuacao e caixa nao geram duplicado no intake_sb")
_tmp39 = Path(tempfile.mkdtemp(prefix="vigia-intake39-"))
(_tmp39 / "intake.py").write_text(
    (BASE / "intake.py").read_text(encoding="utf-8"),
    encoding="utf-8")
(_tmp39 / "wants.json").write_text(json.dumps([
    {"number": 5, "what": "Bota número 29", "kind": "produto",
     "active": True}]), encoding="utf-8")
_env = dict(os.environ)
_env["ISSUE_BODY"] = ("O quê: Bota numero, 29!\n"
                      "<!-- karutaro:quero -->")
_env["ISSUE_NUMBER"] = "42"
_r39 = subprocess.run([sys.executable, str(_tmp39 / "intake.py")],
                      env=_env, capture_output=True, text=True,
                      cwd=str(_tmp39))
ok("duplicado" in _r39.stdout,
   "B39: intake.py barra a variante sem acento/com pontuacao "
   f"como duplicado (saida: {_r39.stdout.strip()[:80]})")
ok(len(json.loads((_tmp39 / "wants.json").read_text(
    encoding="utf-8"))) == 1,
   "B39: intake.py nao criou QUERO duplicado")

# ---------- Integracao B32/B14: chamador no hunter ----------
try:
    DIF = _load("dificeis_vigia", BASE / "dificeis.py")
    _tmpd = Path(tempfile.mkdtemp(prefix="vigia-dificeis-"))
    e1 = DIF.registrar_turno_sempre(_tmpd, {})
    ok(e1.get("turno_sem_entregas") is True
       and e1.get("lidas_ok") == 0,
       "B32: turno zerado e gravado (turno_sem_entregas)")
    e2 = DIF.registrar_turno_sempre(
        _tmpd, {"abortado": True, "motivo_aborto": "cota do olho"})
    ok(e2.get("abortado") is True
       and e2.get("motivo_aborto") == "cota do olho",
       "B32: turno abortado por cota grava abortado + motivo")
    pilha = {"itens": [{"want_number": 1}, {"want_number": 99}]}
    e3 = DIF.registrar_turno_sempre(
        _tmpd, {"lidas_ok": 1}, pilha=pilha,
        wants=[{"number": 1, "active": True}])
    ok(e3.get("pilha_orfas") == 1
       and e3.get("orfas_want_numbers") == [99],
       "B14: reconciliacao separa orfas das acionaveis no turno")
    fonte = (BASE / "hunter.py").read_text(encoding="utf-8")
    ok("registrar_turno_sempre" in fonte,
       "B32/B14: hunter.py chama registrar_turno_sempre")
    ok("conta_ok or conta_naodiz" not in fonte,
       "B32: a condicao que escondia turno falho saiu do hunter")
except Exception as e:
    ok(False, f"B32/B14: integracao falhou "
              f"({type(e).__name__}: {e})")

print()
if FALHAS:
    print(f"{len(FALHAS)} FALHA(S):")
    [print(" -", f) for f in FALHAS]
    sys.exit(1)
print("TODOS OS TESTES PASSARAM")
