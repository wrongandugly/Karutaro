# -*- coding: utf-8 -*-
"""Testes offline do Pacote B (2026-11-30): passada leve primeiro,
leitura completa depois — mesmas guardas, menos lugares, NAO DIZ
honesto. Rede nunca: fetch/olho/busca sao simulados."""
import importlib.util, json, os, sys, tempfile
from pathlib import Path

os.environ.pop("GH_TOKEN", None)
os.environ.pop("GITHUB_TOKEN", None)
_alvo = Path(__file__).resolve().parent / "hunter.py"
spec = importlib.util.spec_from_file_location("hunter_pb", str(_alvo))
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)
_alvo_m = Path(__file__).resolve().parent / "montador.py"
spec_m = importlib.util.spec_from_file_location("montador_pb",
                                                str(_alvo_m))
M = importlib.util.module_from_spec(spec_m)
spec_m.loader.exec_module(M)

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


# ---------- presenca das pecas ----------
for fn in ("_fila_numeros", "_leve_numeros", "_profundos_numeros",
           "_fila_baixa", "_baixa_filas_apos_entrega"):
    ok(callable(getattr(H, fn, None)), f"import hunter: {fn} existe")
for fn in ("carregar_fila", "profundidade_fila_profunda",
           "passadas_dos_resultados", "registros_cobertura_niveis"):
    ok(callable(getattr(M, fn, None)), f"import montador: {fn} existe")

# ---------- cenario: uma estacao de Ibaraki, nunca lida ----------
PORTAL = ("https://www.kanto-michinoeki.jp/map_single.php?"
          "id_name=0&single_name=0")
PROP = "https://katsura-onsen.example.jp/"
CID = "https://www.shiroato.example.jp/michi"

TEXTO = (
    "道の駅かつら 所在地：茨城県東茨城郡城里町大字上青山1234番地 "
    "電話：029-000-0000 施設のご案内です。"
    "温泉施設「城里温泉」があります。入浴料金は大人700円、"
    "小学生300円です。営業時間は午前9時から午後9時までです。"
    "車中泊は禁止されていますので、駐車場での宿泊はできません。"
    "ドッグランを併設していますので、犬と一緒に遊ぶことができます。"
    "年中無休で営業していますので、いつでもご利用いただけます。"
    "駐車場は普通車100台、大型車10台です。売店では地元の野菜を"
    "販売しています。レストランは午前11時から午後6時までです。"
    "皆様のお越しをお待ちしております。")
PAGINAS = {u: f"<html><body><p>{TEXTO}</p></body></html>"
           for u in (PORTAL, PROP, CID)}

ROTEIRO = ("Onda do robô — estação de estrada (道の駅). Leia a "
           "página oficial desta estação e responda SOMENTE o que "
           "estiver escrito nela, com citação literal em japonês: "
           "(1) tem banho ou onsen na estação ou em prédio anexo? "
           "quanto custa o banho? (2) a página publica alguma regra "
           "sobre dormir ou pernoitar no carro (車中泊)? (3) "
           "cachorro pode entrar? tem ドッグラン (área própria "
           "para cachorro)? (4) a estação está fechada ou em "
           "reforma? Comece pela página oficial: " + PORTAL +
           " — e siga os links até o site próprio da estação, "
           "se houver.")
WANT = {"number": 9001, "kind": "fato", "active": True,
        "what": "道の駅 かつら (茨城県東茨城郡城里町)",
        "details": ROTEIRO, "ceiling": None, "deadline": None,
        "note": "onda-robo-auto · montador · 茨城県 · passada "
                "leve (Pacote B)"}


def _frase(texto, marca):
    for s in texto.replace("。", "。\n").split("\n"):
        if marca in s:
            return s.strip()
    return ""


OLHO = {"modo": "leve"}  # leve: so onsen no site proprio
BUSCAS = {"chamadas": 0}


def olho_falso(url, page_text, criteria):
    """Olho simulado: cita frases REAIS do texto da pagina."""
    resp = []
    for c in criteria:
        cid = c["id"]
        v, q = "nao_diz", ""
        if OLHO["modo"] == "fundo" or (
                OLHO["modo"] == "leve" and url == PROP):
            if cid == "onsen":
                q = _frase(TEXTO, "入浴料金")
                v = "sim" if q else "nao_diz"
            elif OLHO["modo"] == "fundo" and cid == "car_sleep":
                q = _frase(TEXTO, "車中泊は禁止")
                v = "nao" if q else "nao_diz"
            elif OLHO["modo"] == "fundo" and cid == "dog":
                q = _frase(TEXTO, "ドッグラン")
                v = "sim" if q else "nao_diz"
            elif OLHO["modo"] == "fundo" and cid == "closed":
                q = _frase(TEXTO, "年中無休")
                v = "nao" if q else "nao_diz"
        resp.append({"criterion": cid, "label": c["label"],
                     "verdict": v, "quote": q})
    return "道の駅 かつら", resp


def busca_falsa(q, limit=10):
    BUSCAS["chamadas"] += 1
    return [{"url": u, "title": WANT["what"]}
            for u in (PORTAL, PROP, CID)]


def busca_proibida(q, limit=10):
    BUSCAS["chamadas"] += 1
    raise RuntimeError("busca chamada na passada leve")


class _MapaStub:
    @staticmethod
    def site_da_estacao(nome, muni, base="."):
        return PROP


tmp = Path(tempfile.mkdtemp(prefix="pacote-b-"))
H.BASE = tmp
H.FACTS_FILE = tmp / "facts.json"
H.PLANS_FILE = tmp / "plans.json"
H.LEVE_FILE = tmp / "leve.json"
H.PROFUNDOS_FILE = tmp / "profundos.json"
H.GROQ_KEY = "teste-offline"
H.eye_pace = lambda: None
H._site_oficial_caido = lambda url: False
H.follow_rule_links = lambda url, html, cache: ("", [])
H.fetch = lambda url: PAGINAS[url]
H.eye_read_page = olho_falso
H.eye_read_image = lambda *a, **k: []
H.mapa_sites = _MapaStub()

# ---------- (i)+(ii) passada leve: <=2 lugares, sem busca ----------
(tmp / "leve.json").write_text("[9001]", encoding="utf-8")
BUSCAS["chamadas"] = 0
H.web_search = busca_proibida
res = H.hunt_fact(dict(WANT))
ok(res.get("passada") == "leve", "leve: entrega carimba passada leve")
ok(1 <= len(res.get("places") or []) <= 2,
   f"leve: no maximo 2 lugares (leu {len(res.get('places') or [])})")
ok({p['url'] for p in res["places"]} <= {PORTAL, PROP},
   "leve: lugares sao so site proprio + portal")
ok(BUSCAS["chamadas"] == 0, "leve: busca NUNCA chamada")
_resp = {}
for p in res["places"]:
    for a in p["answers"]:
        if a["verdict"] != "nao_diz" or a["criterion"] not in _resp:
            _resp[a["criterion"]] = a["verdict"]
ok(_resp.get("onsen") == "sim", "leve: onsen respondido no site proprio")
ok(all(_resp.get(c) == "nao_diz"
       for c in ("car_sleep", "dog", "closed")),
   "leve: criterio nao respondido = NAO DIZ honesto")
for p in res["places"]:
    _sq = H._squash(H.html_to_text(PAGINAS[p["url"]]))
    for a in p["answers"]:
        if a["verdict"] != "nao_diz":
            ok(H._quote_ok(a["quote"], _sq),
               f"leve: citacao de {a['criterion']} passa na coleira")
facts = json.loads(H.FACTS_FILE.read_text(encoding="utf-8"))
_meus = [f for f in facts if f.get("want_number") == 9001]
ok(_meus and all(f.get("passada") == "leve" for f in _meus),
   "leve: facts.json carimba passada leve")
ok("eye_calls" in res, "leve: entrega mede eye_calls")

# baixa: entrega boa paga a fila leve; com erro, nao paga
H._baixa_filas_apos_entrega(WANT, res)
ok(json.loads(H.LEVE_FILE.read_text(encoding="utf-8")) == [],
   "baixa: entrega leve boa tira o numero de leve.json")
H.LEVE_FILE.write_text("[9001]", encoding="utf-8")
H._baixa_filas_apos_entrega(WANT, dict(res, eye_error="x"))
ok(json.loads(H.LEVE_FILE.read_text(encoding="utf-8")) == [9001],
   "baixa: entrega com eye_error NAO paga a fila")
H.LEVE_FILE.write_text("[]", encoding="utf-8")

# ---------- (iii) guarda nao pula a leve; profunda substitui ----------
H._grava_entrega(WANT, res)  # results-9001.json = a leve, boa
eco = H.hunt_fact(dict(WANT))
ok(eco.get("passada") == "leve" and eco.get("swept_at")
   == res.get("swept_at"),
   "guarda: sem segunda passada enfileirada, a leve e devolvida")
(tmp / "profundos.json").write_text("[9001]", encoding="utf-8")
OLHO["modo"] = "fundo"
BUSCAS["chamadas"] = 0
H.web_search = busca_falsa
res2 = H.hunt_fact(dict(WANT))
ok(res2.get("passada") == "completa",
   "profunda: segunda passada entrega como completa")
_resp2 = {}
for p in res2["places"]:
    if p.get("layer") == "oficial":
        for a in p["answers"]:
            _resp2[a["criterion"]] = a["verdict"]
ok(_resp2.get("car_sleep") == "nao" and _resp2.get("dog") == "sim",
   "profunda: leitura completa releu de verdade (criterios novos)")
facts = json.loads(H.FACTS_FILE.read_text(encoding="utf-8"))
_meus = [f for f in facts if f.get("want_number") == 9001]
_urls = [f["url"] for f in _meus]
ok(len(_urls) == len(set(_urls)),
   "profunda: sem duplicata na biblioteca (dedupe canonico)")
ok(_meus and all(f.get("passada") == "completa" for f in _meus),
   "profunda: fichas da estacao viraram completa (upgrade)")
H._baixa_filas_apos_entrega(WANT, res2)
ok(json.loads(H.PROFUNDOS_FILE.read_text(encoding="utf-8")) == [],
   "baixa: entrega completa tira o numero de profundos.json")

# ---------- (iv) montador: simulacao sintetica ----------
tmp2 = Path(tempfile.mkdtemp(prefix="pacote-b-mont-"))
cad = [
    {"pref": "茨城県", "name": "かつら", "loc": "東茨城郡城里町",
     "url": PORTAL},
    {"pref": "茨城県", "name": "みわ", "loc": "常陸大宮市",
     "url": PORTAL},
    {"pref": "茨城県", "name": "さとみ", "loc": "常陸太田市",
     "url": PORTAL},
    {"pref": "東京都", "name": "あきる野", "loc": "あきる野市",
     "url": PORTAL},
    {"pref": "東京都", "name": "八王子", "loc": "八王子市",
     "url": PORTAL},
]
(tmp2 / "cadastro-michi.json").write_text(
    json.dumps(cad, ensure_ascii=False), encoding="utf-8")
(tmp2 / "wants.json").write_text("[]", encoding="utf-8")
(tmp2 / "facts.json").write_text("[]", encoding="utf-8")
r1 = M.montar(str(tmp2))
ok(r1["modo"] == "leve" and r1["adicionados"] == 3
   and r1["provincia"] == "茨城県",
   "montador: fila funda baixa enfileira a provincia na LEVE")
ok(json.loads((tmp2 / "leve.json").read_text(encoding="utf-8"))
   == [1, 2, 3], "montador: numeros novos estao em leve.json")
r2 = M.montar(str(tmp2))
_w2 = json.loads((tmp2 / "wants.json").read_text(encoding="utf-8"))
ok(r2["provincia"] == "東京都" and len(_w2) == 5
   and len({w["what"] for w in _w2}) == 5,
   "montador: 2a rodada vai pra proxima provincia, sem duplicar")
# Ibaraki entregue LEVE; Tokyo entregue fundo; leve vazia
_facts = [{"name": s["name"], "url": PORTAL, "want_number": n,
           "passada": "leve", "answers": [], "read_at": "2026-11-30",
           "layer": "oficial", "muni": s["loc"]}
          for n, s in enumerate(cad[:3], start=1)]
(tmp2 / "facts.json").write_text(
    json.dumps(_facts, ensure_ascii=False), encoding="utf-8")
for n in (1, 2, 3):
    (tmp2 / f"results-{n}.json").write_text(
        json.dumps({"kind": "fato", "passada": "leve",
                    "places": [{}]}), encoding="utf-8")
(tmp2 / "leve.json").write_text("[]", encoding="utf-8")
r3 = M.montar(str(tmp2))
ok(r3["modo"] == "profunda" and r3["provincia"] == "茨城県"
   and r3["adicionados"] == 3,
   "montador: sem provincia nova + leve vazia = segunda passada")
ok(json.loads((tmp2 / "profundos.json").read_text(
    encoding="utf-8")) == [1, 2, 3],
   "montador: numeros so-leves foram pra profundos.json")
r4 = M.montar(str(tmp2))
ok(r4["adicionados"] == 0,
   "montador: segunda passada e idempotente")

# Provincia zerada nao espera fila profunda cheia (2026-12-23,
# estacoes paradas em 835): profunda >= limite, leve vazia e
# provincia nunca lida na ordem -> a onda leve entra mesmo assim.
tmp3 = Path(tempfile.mkdtemp(prefix="pacote-b-zerada-"))
(tmp3 / "cadastro-michi.json").write_text(
    json.dumps(cad, ensure_ascii=False), encoding="utf-8")
_wants_cheios = [{"number": 100 + i, "what": f"velho {i}",
                  "kind": "fato", "active": True}
                 for i in range(M.LIMITE_FILA + 5)]
(tmp3 / "wants.json").write_text(
    json.dumps(_wants_cheios, ensure_ascii=False), encoding="utf-8")
(tmp3 / "facts.json").write_text("[]", encoding="utf-8")
(tmp3 / "leve.json").write_text("[]", encoding="utf-8")
r5 = M.montar(str(tmp3))
ok(r5["profundidade"] >= M.LIMITE_FILA and r5["modo"] == "leve"
   and r5["adicionados"] == 3 and r5["provincia"] == "茨城県",
   "montador: profunda cheia + leve vazia enfileira provincia zerada")
# Com leve pendente e profunda cheia, a proxima provincia espera.
r6 = M.montar(str(tmp3))
ok(r6["adicionados"] == 0,
   "montador: leve pendente + profunda cheia segura a proxima")

# ---------- (iv) estado CONGELADO do repo: fila cheia nao monta ----------
# Ate 2026-12-04 esta secao lia os arquivos VIVOS da raiz
# (wants/facts/cadastro/leve/results-*.json). As ondas da manha
# os reescrevem sem parar: em 2026-12-05 a enfileirada das 04:46
# pos o QUERO 349 em leve.json no meio da comparacao e a suite
# quebrou sem nada errado no Pacote B — a doenca P2 (teste
# encostado em arquivo vivo). Decisao 2026-12-05: a secao le a
# fixture fixtures/pacote-b/ (copias byte a byte da raiz no
# commit 8905618; procedencia em fixtures/pacote-b/
# PROVENIENCIA.md). As assercoes sao as mesmas; so a fonte dos
# insumos parou no tempo. A recomputacao independente usa o
# leve.json DA FIXTURE — o mesmo insumo que o montar() le
# (antes era set() fixo: a comparacao so fechava enquanto o
# leve.json vivo estava vazio).
_repo = Path(__file__).resolve().parent
_fix = _repo / "fixtures" / "pacote-b"
if (_fix / "wants.json").exists() \
        and (_fix / "cadastro-michi.json").exists():
    _w = json.loads((_fix / "wants.json").read_text(encoding="utf-8"))
    _f = json.loads((_fix / "facts.json").read_text(encoding="utf-8")) \
        if (_fix / "facts.json").exists() else []
    _res = M.numeros_resultados(str(_fix))
    _leve_fix = set(M.carregar_fila(str(_fix), "leve.json"))
    _prof = M.profundidade_fila_profunda(_w, _f, _res, _leve_fix)
    _r = M.montar(str(_fix), dry_run=True)
    ok(_r["profundidade"] == len(_prof),
       f"montador fixture: profundidade profunda = {len(_prof)}")
    if len(_prof) >= M.LIMITE_FILA and _leve_fix:
        ok(_r["adicionados"] == 0 and _r["modo"] is None,
           "montador fixture: funda cheia + leve pendente nao enfileira")
    if len(_prof) >= M.LIMITE_FILA and not _leve_fix \
            and _r["nunca_lidas"]:
        ok(_r["modo"] == "leve" and _r["adicionados"] > 0,
           "montador fixture: funda cheia + leve vazia enfileira zerada")

print()
if FALHAS:
    print(f"{len(FALHAS)} FALHA(S):")
    for f in FALHAS:
        print(" -", f)
    sys.exit(1)
print("TODOS OS TESTES DO PACOTE B PASSARAM")
