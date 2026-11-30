# -*- coding: utf-8 -*-
"""Testes offline do pacote preventivo de armadilhas (2026-11-30).
Olho simulado onde precisa; rede nunca."""
import importlib.util, json, os, sys, tempfile, urllib.error
from pathlib import Path
from unittest import mock

os.environ.pop("GH_TOKEN", None); os.environ.pop("GITHUB_TOKEN", None)
from pathlib import Path as _P
_alvo = _P(__file__).resolve().parent / "hunter.py"
if not _alvo.exists():
    _alvo = _P("/tmp/armadilhas/hunter_final.py")
spec = importlib.util.spec_from_file_location("hunter_novo", str(_alvo))
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)

FALHAS = []
def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)

def ans(verdict, quote, **kw):
    d = {"criterion": kw.pop("criterion", "x"), "label": kw.pop("label", "Pergunta?"),
         "verdict": verdict, "quote": quote}
    d.update(kw)
    return d

# ---------- import / presenca das pecas ----------
for fn in ("_nums", "_criterio_valor", "_violacao_numero",
           "_sazonal_trecho", "_eh_celula", "_eh_fragmento",
           "_local_do_want", "_endereco_de", "_selo_endereco_ok",
           "_muni_do_endereco", "_url_cadastro", "_reg_domain",
           "_site_oficial_caido", "_fatos_mesclar", "_espelho_de",
           "_armadilhas_entrega", "_releitura_idade", "_grava_entrega",
           "_turno_falhou", "_turno_ok", "_saude_load",
           "_suspeita_contradicao", "_segundo_olhar",
           "_armadilha_contradicao", "_criterios_cobertos"):
    ok(callable(getattr(H, fn, None)), f"import: {fn} existe")
ok(isinstance(H._ETAPA, dict), "import: _ETAPA existe")
ok(isinstance(H.EyeQuotaAbort, type)
   and issubclass(H.EyeQuotaAbort, Exception)
   and H.EyeQuotaAbort.code == 429,
   "import: EyeQuotaAbort existe (excecao, code=429)")

# ---------- (2) numeros ----------
ok(H._nums("大人７００円") == ["700"], "nums: full-width ７００ -> 700")
ok(H._nums("1,000円 9：30") == ["1000", "9", "30"], "nums: milhar e hora")
ok(H._nums("５００．５円") == ["500.5"], "nums: decimal full-width")
ok(H._nums("") == [], "nums: vazio")
CRIT_PRECO = {"id": "banho", "label": "Tem banho? Quanto custa?",
              "ask_jp": "入浴できますか。料金はいくらですか"}
CRIT_HORA = {"id": "hora", "label": "Que horas abre?",
             "ask_jp": "営業時間は何時から何時までですか"}
CRIT_PET = {"id": "pet", "label": "Cachorro pode entrar?",
            "ask_jp": "犬は入れますか"}
ok(H._criterio_valor(CRIT_PRECO) == "preco", "valor: criterio de preco")
ok(H._criterio_valor(CRIT_HORA) == "hora", "valor: criterio de hora")
ok(H._criterio_valor(CRIT_PET) is None, "valor: pet nao e valor")
ok(not H._violacao_numero(ans("sim", "入浴料金：大人700円、小学生300円"), CRIT_PRECO),
   "numero: preco na citacao passa")
ok(H._violacao_numero(ans("sim", "温泉に入ることができます"), CRIT_PRECO),
   "numero: 'sim' de preco sem numero -> violacao")
ok(not H._violacao_numero(ans("sim", "入浴は無料です"), CRIT_PRECO),
   "numero: gratis por extenso passa")
ok(H._violacao_numero(ans("sim", "大人700円", valor="800"), CRIT_PRECO),
   "numero: campo valor fora da citacao -> violacao")
ok(not H._violacao_numero(ans("sim", "大人700円", valor="700"), CRIT_PRECO),
   "numero: campo valor na citacao passa")
ok(not H._violacao_numero(ans("nao", "入浴施設はありません"), CRIT_PRECO),
   "numero: 'nao' de existencia nao deve numero")
ok(not H._violacao_numero(ans("sim", "9:00～17:00"), CRIT_HORA),
   "numero: hora na citacao passa")
ok(not H._violacao_numero(ans("sim", "年中無休で営業しています"), CRIT_HORA),
   "numero: ano todo por extenso passa")
ok(H._violacao_numero(ans("sim", "営業しています"), CRIT_HORA),
   "numero: 'sim' de hora sem hora -> violacao")
ok(not H._violacao_numero(ans("sim", "ドッグランがあります"), CRIT_PET),
   "numero: criterio comum sem numero passa")

# integracao (2): a passada rebaixa e registra
base = {"notes": []}
places = [{"layer": "oficial", "name": "Teste", "url": "https://x.jp",
           "answers": [ans("sim", "温泉に入ることができます",
                           criterion="banho", label="Tem banho? Quanto custa?")]}]
H._armadilhas_entrega({"number": 1}, places, [CRIT_PRECO], base)
a = places[0]["answers"][0]
ok(a["verdict"] == "nao_diz" and a.get("armadilha") == "numero_fora_da_citacao",
   "integracao numero: rebaixado e marcado")
ok(base.get("armadilha") and base["armadilha"][0]["tipo"] == "numero_fora_da_citacao",
   "integracao numero: caso registrado pra amostragem")

# ---------- (4) sazonalidade ----------
ok(H._sazonal_trecho("冬季のみ営業します") is not None, "sazonal: 冬季のみ")
ok(H._sazonal_trecho("屋外ドッグラン（5〜10月）") is not None, "sazonal: faixa 5〜10月 (caso 127)")
ok(H._sazonal_trecho("期間限定メニュー") is not None, "sazonal: 期間限定")
ok(H._sazonal_trecho("ドッグランも完備しています") is None, "sazonal: sem marcador")
base = {"notes": []}
places = [{"layer": "oficial", "name": "Takinoue", "url": "https://x.jp",
           "answers": [ans("sim", "屋外ドッグラン（5〜10月）",
                           criterion="pet", label="Tem dog run?")]}]
H._armadilhas_entrega({"number": 1}, places, [CRIT_PET], base)
a = places[0]["answers"][0]
ok(a["verdict"] == "sim" and "sazonal" in a, "integracao sazonal: etiqueta sem mudar veredito")

# ---------- (5) fragmento ----------
ok(H._eh_fragmento("ドッグラン"), "fragmento: 'ドッグラン' solto")
ok(H._eh_fragmento("温泉施設"), "fragmento: '温泉施設' (caso 123)")
ok(not H._eh_fragmento("入浴料金：大人700円"), "fragmento: celula com rotulo nao e fragmento")
ok(not H._eh_fragmento("9:00～17:00"), "fragmento: faixa de horario e celula")
ok(not H._eh_fragmento("『RVパーク』とは「クルマに宿泊する人たちが集う広場 」のこと。"),
   "fragmento: frase completa nao e fragmento")
ok(not H._eh_fragmento("あ" * 45), "fragmento: longo nao e fragmento")
ok(H._eh_celula("大人700円"), "celula: preco em yen")

def passada_fragmento(olhar, teto=None):
    base = {"notes": []}
    places = [{"layer": "oficial", "name": "Akkeshi", "url": "https://x.jp",
               "answers": [ans("sim", "ドッグラン", criterion="pet",
                               label="Tem dog run?")]}]
    with mock.patch.object(H, "_segundo_olhar", return_value=olhar):
        if teto is not None:
            with mock.patch.object(H, "FRAGMENTO_TETO", teto):
                H._armadilhas_entrega({"number": 1}, places, [CRIT_PET], base)
        else:
            H._armadilhas_entrega({"number": 1}, places, [CRIT_PET], base)
    return places[0]["answers"][0], base

a, base = passada_fragmento("sim")
ok(a["verdict"] == "sim" and base["armadilha"][0]["acao"] == "confirmado",
   "fragmento: segundo olhar confirma -> mantem")
a, base = passada_fragmento("nao_diz")
ok(a["verdict"] == "nao_diz" and a.get("armadilha") == "rebaixado",
   "fragmento: fragmento nao sustenta -> rebaixa")
a, base = passada_fragmento(None)
ok(a["verdict"] == "nao_diz" and a.get("armadilha") == "rebaixado_sem_olho",
   "fragmento: olho fora -> nao passa contraditorio")
a, base = passada_fragmento("nao")
ok(a["verdict"] == "nao" and a.get("armadilha") == "corrigido",
   "fragmento: segundo olhar corrige")
a, base = passada_fragmento("nao_diz", teto=0)
ok(a["verdict"] == "sim" and a.get("armadilha") == "fragmento"
   and base["armadilha"][0]["acao"] == "sem_olhar",
   "fragmento: alem do teto -> mantem, marca e registra")

# ---------- (3a) endereco ----------
W125 = {"what": "道の駅 そうべつ情報館ｉ（アイ） (北海道有珠郡壮瞥町)"}
ok(H._local_do_want(W125) == ("北海道", "有珠郡壮瞥町"), "local: sobetsu")
ok(H._local_do_want({"what": "道の駅 Ｒ２９０とちお (新潟県長岡市)"}) == ("新潟県", "長岡市"),
   "local: tochiro")
ok(H._local_do_want({"what": "Warner Bros. Studio Tour Tokyo"}) == ("", ""),
   "local: sem parenteses dorme")
ok(H._selo_endereco_ok(W125, "施設案内 住所：北海道有珠郡壮瞥町字久保内 電話…"),
   "selo: endereco do municipio certo")
ok(not H._selo_endereco_ok(W125, "住所：北海道札幌市中央区北1条西2丁目"),
   "selo: endereco de OUTRO municipio (mesma provincia) rebaixa")
ok(H._selo_endereco_ok(W125, "壮瞥町の玄関口です。" + "x" * 100),
   "selo: sem endereco, municipio no texto")
ok(not H._selo_endereco_ok(W125, "どこかの駅のページ。" + "x" * 100),
   "selo: sem endereco nem municipio -> rebaixa")
ok(H._selo_endereco_ok({"what": "Harry Potter"}, "qualquer texto"),
   "selo: QUERO sem local nao trava")
# Portal regional (auditoria 2026-11-30): o texto lido mistura a
# pagina do portal com links seguidos — o PRIMEIRO endereco pode
# ser de outra estacao/operadora; o selo vale se o endereco DO
# LUGAR estiver entre os citados. Caso real: 道の駅 甘楽 no portal
# Kanto, precedido pelo endereco de 小鹿野町 (link seguido).
W139 = {"what": "道の駅 甘楽 (群馬県甘楽郡甘楽町)"}
ok(H._selo_endereco_ok(
    W139, "両神温泉 住所：埼玉県秩父郡小鹿野町両神薄2380番地 "
          "道の駅甘楽 所在地：〒370-2202 群馬県甘楽郡甘楽町大字小幡444-1"),
   "selo: portal — endereco do lugar presente (nao e o primeiro)")
ok(not H._selo_endereco_ok(
    W139, "住所：埼玉県秩父郡小鹿野町両神薄2380番地 "
          "所在地：群馬県吾妻郡中之条町大字四万"),
   "selo: portal — so enderecos de OUTROS municipios rebaixa")

# ---------- (3b) site caido ----------
ok(H._reg_domain("www.city.tokamachi.lg.jp") == "tokamachi.lg.jp"
   and H._reg_domain("city.tokamachi.lg.jp") == "tokamachi.lg.jp",
   "dominio: lg.jp consistente (www e sem www = mesmo site)")
ok(H._reg_domain("www.example.com") == "example.com", "dominio: .com")
ok(H._reg_domain("cross10.or.jp") == "cross10.or.jp", "dominio: or.jp")
DET = ("Onda do robô — estação. Comece pela página oficial: "
       "http://www.hokkaido-michinoeki.jp/michinoeki/937/ — e siga.")
ok(H._url_cadastro({"details": DET}) == "http://www.hokkaido-michinoeki.jp/michinoeki/937/",
   "cadastro: URL da onda extraida")
ok(H._url_cadastro({"details": "quero saber do banho"}) == "",
   "cadastro: visitante sem etiqueta nao trava")

class Resp:
    def __init__(self, url): self._u = url
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def geturl(self): return self._u

def caido_com(fake):
    with mock.patch.object(H.urllib.request, "urlopen", fake):
        return H._site_oficial_caido("http://www.exemplo.jp/pag")
ok(caido_com(mock.Mock(side_effect=urllib.error.HTTPError("u", 404, "nf", {}, None))) is True,
   "caido: 404")
ok(caido_com(mock.Mock(side_effect=urllib.error.HTTPError("u", 410, "gone", {}, None))) is True,
   "caido: 410")
ok(caido_com(mock.Mock(side_effect=urllib.error.HTTPError("u", 403, "fb", {}, None))) is False,
   "caido: 403 nao e queda")
ok(caido_com(mock.Mock(side_effect=urllib.error.URLError("rede"))) is False,
   "caido: erro de rede nao pune")
ok(caido_com(mock.Mock(return_value=Resp("https://www.exemplo.jp/pag"))) is False,
   "caido: mesmo dominio (http->https+www) ok")
ok(caido_com(mock.Mock(return_value=Resp("https://site-estranho.example.com/pag"))) is True,
   "caido: redirect pra dominio estranho")

base = {"notes": []}
places = [{"layer": "oficial", "name": "X", "url": "https://x.jp",
           "answers": [ans("sim", "ドッグランがあります。", criterion="pet"),
                       ans("nao_diz", "", criterion="banho")]}]
H._armadilhas_entrega({"number": 1}, places, [CRIT_PET], base, site_caido=True)
a = places[0]["answers"][0]
ok(a["verdict"] == "nao_diz" and a.get("armadilha") == "site_oficial_caido",
   "integracao caido: vereditos travados em NAO DIZ")

# ---------- (7) dedupe da biblioteca ----------
def fato(nome, url, ra, muni=""):
    return {"name": nome, "url": url, "answers": [], "read_at": ra,
            "layer": "oficial", "criteria": [], "want_number": 125,
            "muni": muni}
leg = [fato("そうべつ情報館 i （アイ）", "https://a.jp", "2026-11-30T10:00:00"),
       fato("道の駅そうべつ情報館i（アイ）", "https://b.jp", "2026-11-30T10:01:00"),
       fato("道の駅 そうべつ情報館i", "https://c.jp", "2026-11-30T10:02:00"),
       fato("道の駅上ノ国もんじゅ", "https://d.jp", "2026-11-30T10:03:00")]
novo = fato("道の駅そうべつ情報館i（アイ）", "https://e.jp",
            "2026-11-30T11:00:00", muni="有珠郡壮瞥町")
out = H._fatos_mesclar(leg, [novo])
sob = [x for x in out if "そうべつ" in x["name"]]
ok(len(out) == 2 and len(sob) == 1, "dedupe: 3 grafias da mesma estacao viram 1")
ok(sob[0]["read_at"] == "2026-11-30T11:00:00" and sob[0]["muni"] == "有珠郡壮瞥町",
   "dedupe: fica a leitura mais recente, com municipio")
out2 = H._fatos_mesclar([fato("駅X", "https://a.jp", "2026-01-01T00:00:00", muni="A町")],
                        [fato("駅X", "https://b.jp", "2026-02-01T00:00:00", muni="B町")])
ok(len(out2) == 2, "dedupe: mesmo nome, municipios diferentes NAO funde")
out3 = H._fatos_mesclar([fato("駅Y", "https://a.jp", "2026-01-01T00:00:00")],
                        [fato("駅Y", "https://a.jp", "2026-03-01T00:00:00")])
ok(len(out3) == 1 and out3[0]["read_at"].startswith("2026-03"), "dedupe: mesma URL atualiza")

# ---------- (8) espelho do povo ----------
t1 = H._squash("朝一がおすすめです。駐車場は広くて快適でした。" * 8)[:200]
t2 = H._squash("朝一がおすすめです。駐車場は広くて快適でした。" * 8)[:200]
ok(H._espelho_de(t2, [(t1, "https://a.jp")]) == "https://a.jp", "espelho: texto igual")
t3 = H._squash("全然違う話です。雪がすごくて温泉が最高でした、また行きたい。" * 8)[:200]
ok(H._espelho_de(t3, [(t1, "https://a.jp")]) is None, "espelho: texto diferente nao e espelho")

# integracao povo: 4 candidatos, 1 espelho -> 3 relatos, espelhos=1
TXT = {
    "https://a-blog.jp/1": "ALPHA " + "朝の市場が最高でした。" * 40,
    "https://b-blog.jp/2": "ALPHA " + "朝の市場が最高でした。" * 40,
    "https://c-blog.jp/3": "BRAVO " + "夕方の温泉が空いていて良かった。" * 40,
    "https://d-blog.jp/4": "CHARLIE " + "昼の食堂の定食が安くてうまい。" * 40,
}
def fake_search(q, limit=8):
    return [{"url": u, "title": "ブログ訪問記"} for u in TXT]
def fake_eye(prompt):
    if "sintetiza" in prompt or "sintese" in prompt or "síntese" in prompt:
        return {"consenso": ["manhã é melhor (3 relatos)"], "dicas": []}
    for marca, campo in (("ALPHA", "朝8時"), ("BRAVO", "夕方17時"), ("CHARLIE", "昼12時")):
        if marca in prompt:
            return {"foi": True, "melhor_horario": campo, "tempo_real": "2時間",
                    "dicas": [f"dica {campo}"], "clima": "bom"}
    return {"foi": False}
with mock.patch.object(H, "web_search", fake_search), \
     mock.patch.object(H, "_read_url_text", lambda u: TXT[u]), \
     mock.patch.object(H, "eye_json", fake_eye), \
     mock.patch.object(H, "eye_pace", lambda: None):
    linhas, povo = H._rodada_povo({"povo": True, "what": "teste", "details": ""},
                                  [{"layer": "oficial", "name": "駅テスト",
                                    "url": "https://oficial.jp"}])
ok(povo is not None and povo["relatos"] == 3, "povo integracao: espelho conta como 1 (3 relatos)")
ok(povo.get("espelhos") == 1, "povo integracao: espelhos=1 registrado")
ok("https://b-blog.jp/2" not in povo["fontes"], "povo integracao: dominio espelho fora das fontes")

# ---------- (1) entrega vazia + parcial ----------
tmp = Path(tempfile.mkdtemp())
with mock.patch.object(H, "BASE", tmp):
    ok(H._grava_entrega({"number": 777}, {"kind": "fato", "places": []}) is False
       and not (tmp / "results-777.json").exists(),
       "entrega: fato vazio NAO se grava")
    ok(H._grava_entrega({"number": 778}, {"kind": "fato", "places": [{"name": "x"}]}) is True
       and (tmp / "results-778.json").exists(),
       "entrega: fato com lugares grava")
    ok(H._grava_entrega({"number": 779}, {"kind": "produto", "places": [], "fits": []}) is True
       and (tmp / "results-779.json").exists(),
       "entrega: produto sem fits grava (0 fit e entrega honesta)")

# integracao hunt_fact: morte no meio -> parcial; releitura nao pula
# CONTRATO ATUALIZADO (2026-11-30, proposta 1 aprovada pelo
# Fabricio): com a saida antecipada ENTRE LUGARES, a cacada para
# quando TODOS os criterios tem resposta oficial com citacao —
# e isso e entrega COMPLETA, nao parcial. A fixture antiga tinha
# 1 criterio so, respondido ja na 1a pagina: com a saida, a
# cacada pararia na 1a pagina pelo motivo certo e a "morte" da
# 2a pagina nunca aconteceria — o cenario deixou de simular
# morte-no-meio. Fixture nova: 2 criterios; a pagina A responde
# SO o pet (cobertura incompleta -> a cacada SEGUE), e a morte
# mora na pagina B. O contrato protegido e o mesmo de sempre:
# interrupcao ANTES de completar escapa e deixa a entrega
# parcial marcada; a releitura nao pula por frescor.
tmp2 = Path(tempfile.mkdtemp())
want999 = {"number": 999, "kind": "fato", "active": True,
           "what": "道の駅 そうべつ情報館ｉ（アイ） (北海道有珠郡壮瞥町)",
           "details": "roteiro de leitura"}
CRITS = [{"id": "pet", "label": "Cachorro pode entrar?", "ask_jp": "犬は入れますか"},
         {"id": "banho", "label": "Tem banho ou onsen?", "ask_jp": "温泉はありますか"}]
PAGINA = ("道の駅そうべつ情報館の公式ページです。住所：北海道有珠郡壮瞥町字久保内。"
          "ドッグランがあります。営業時間は9時から17時までです。"
          "地元の野菜や特産品を販売しています。駐車場は広く、トイレは24時間使えます。" * 4)
estado = {"chamadas": 0}
def fake_read(url, text, criteria):
    estado["chamadas"] += 1
    if "b-sobetsu" in url and estado.get("matar"):
        raise KeyboardInterrupt()
    respostas = [{"criterion": "pet", "label": "Cachorro pode entrar?",
                  "verdict": "sim", "quote": "ドッグランがあります。"}]
    if "b-sobetsu" in url:
        respostas.append(
            {"criterion": "banho", "label": "Tem banho ou onsen?",
             "verdict": "sim",
             "quote": "日帰り温泉に入ることができます。"})
    return ("道の駅そうべつ情報館i（アイ）", respostas)
def fake_search2(q):
    return [{"url": "https://a-sobetsu.jp/", "title": "公式"},
            {"url": "https://b-sobetsu.jp/", "title": "公式"}]
with mock.patch.object(H, "BASE", tmp2), \
     mock.patch.object(H, "FACTS_FILE", tmp2 / "facts.json"), \
     mock.patch.object(H, "LOG_FILE", tmp2 / "hunter.log"), \
     mock.patch.object(H, "GROQ_KEY", "x"), \
     mock.patch.object(H, "_plan_for", lambda w: (["q"], CRITS)), \
     mock.patch.object(H, "web_search", fake_search2), \
     mock.patch.object(H, "fetch", lambda u: PAGINA), \
     mock.patch.object(H, "eye_read_page", fake_read), \
     mock.patch.object(H, "eye_pace", lambda: None), \
     mock.patch.object(H, "follow_rule_links", lambda u, h, c: ("", [])):
    estado["matar"] = True
    try:
        H.hunt_fact(want999)
        ok(False, "parcial: a interrupcao devia escapar")
    except KeyboardInterrupt:
        ok(True, "parcial: a interrupcao escapa (morte simulada)")
    pf = tmp2 / "results-999.json"
    ok(pf.exists(), "parcial: arquivo parcial existe apos a morte")
    parcial = json.loads(pf.read_text(encoding="utf-8"))
    ok(parcial.get("parcial") is True and len(parcial.get("places", [])) == 1
       and parcial.get("eye_error") == "parcial",
       "parcial: 1 lugar salvo, marcado parcial (frescor/fila/corrida nao entregam)")
    estado["matar"] = False
    res = H.hunt_fact(want999)
    ok(len(res.get("places", [])) == 2, "parcial: releitura NAO pula por frescor — le os 2")
    H._grava_entrega(want999, res)
    final = json.loads(pf.read_text(encoding="utf-8"))
    ok(not final.get("parcial") and len(final["places"]) == 2,
       "parcial: entrega final sobrescreve sem a marca")
    facts = json.loads((tmp2 / "facts.json").read_text(encoding="utf-8"))
    ok(len(facts) == 1 and facts[0].get("muni") == "有珠郡壮瞥町",
       "parcial+biblioteca: 2 URLs da mesma estacao = 1 registro com municipio")

# ---------- saida antecipada (proposta 1, aprovada 2026-11-30) ----------
# Positivo: a 1a pagina oficial responde os 4 criterios COM
# citacao -> a 2a pagina nem e BUSCADA, e a entrega sai completa
# (1 lugar, sem erro, arquivo final sem a marca de parcial).
# Unidade do helper: artigo nao conta, nao_diz nao conta,
# resposta sem citacao nao conta.
_pet4 = [{"criterion": "pet", "label": "Cachorro pode entrar?",
          "verdict": "sim", "quote": "ドッグランがあります。"}]
ok(H._criterios_cobertos(
    [{"layer": "oficial", "answers": _pet4}], CRITS) is False,
   "cobertura: 1 de 2 criterios nao basta")
ok(H._criterios_cobertos(
    [{"layer": "artigo", "answers": _pet4 + [
        {"criterion": "banho", "label": "Tem banho ou onsen?",
         "verdict": "sim", "quote": "温泉があります。"}]}], CRITS) is False,
   "cobertura: camada artigo nao conta")
ok(H._criterios_cobertos(
    [{"layer": "oficial", "answers": [
        {"criterion": "pet", "label": "x", "verdict": "sim", "quote": ""},
        {"criterion": "banho", "label": "x", "verdict": "sim",
         "quote": "温泉があります。"}]}], CRITS) is False,
   "cobertura: resposta sem citacao nao conta")
tmp2b = Path(tempfile.mkdtemp())
want998 = {"number": 998, "kind": "fato", "active": True,
           "what": "道の駅 そうべつ情報館ｉ（アイ） (北海道有珠郡壮瞥町)",
           "details": "roteiro de leitura"}
CRITS4 = [dict(c) for c in H._CRITERIOS_MICHI]
buscadas998 = []
def fake_fetch998(u):
    buscadas998.append(u)
    return PAGINA
def fake_read998(url, text, criteria):
    return ("道の駅そうべつ情報館i（アイ）", [
        {"criterion": "onsen", "label": "Tem banho ou onsen?",
         "verdict": "sim",
         "quote": "入浴料金は大人500円です。日帰り温泉に入ることができます。"},
        {"criterion": "car_sleep", "label": "Pode dormir no carro?",
         "verdict": "sim", "quote": "駐車場での車中泊が可能です。"},
        {"criterion": "dog", "label": "Cachorro pode entrar?",
         "verdict": "sim", "quote": "ドッグランがあります。"},
        {"criterion": "closed", "label": "Estação está fechada?",
         "verdict": "nao", "quote": "年中無休で営業しています。"}])
with mock.patch.object(H, "BASE", tmp2b), \
     mock.patch.object(H, "FACTS_FILE", tmp2b / "facts.json"), \
     mock.patch.object(H, "LOG_FILE", tmp2b / "hunter.log"), \
     mock.patch.object(H, "GROQ_KEY", "x"), \
     mock.patch.object(H, "_plan_for", lambda w: (["q"], CRITS4)), \
     mock.patch.object(H, "web_search", fake_search2), \
     mock.patch.object(H, "fetch", fake_fetch998), \
     mock.patch.object(H, "eye_read_page", fake_read998), \
     mock.patch.object(H, "eye_pace", lambda: None), \
     mock.patch.object(H, "follow_rule_links", lambda u, h, c: ("", [])):
    res998 = H.hunt_fact(want998)
    ok(buscadas998 == ["https://a-sobetsu.jp/"],
       f"saida antecipada: a 2a pagina nunca foi buscada (buscadas={buscadas998})")
    ok(len(res998.get("places", [])) == 1,
       "saida antecipada: entrega completa com 1 lugar so")
    ok(res998.get("answered") == 1 and not res998.get("eye_error"),
       "saida antecipada: 1 lugar respondido, sem eye_error")
    H._grava_entrega(want998, res998)
    final998 = json.loads((tmp2b / "results-998.json").read_text(encoding="utf-8"))
    ok(not final998.get("parcial") and len(final998["places"]) == 1,
       "saida antecipada: arquivo final SEM marca de parcial")

# ---------- (6) releitura por idade ----------
tmp3 = Path(tempfile.mkdtemp())
def fato_velho(n, dias):
    from datetime import datetime, timedelta
    ra = (datetime.now(H.JST) - timedelta(days=dias)).isoformat(timespec="seconds")
    return {"name": f"駅{n}", "url": f"https://x{n}.jp", "answers": [],
            "read_at": ra, "layer": "oficial", "criteria": [],
            "want_number": n}
(tmp3 / "facts.json").write_text(json.dumps(
    [fato_velho(901, 100), fato_velho(902, 200), fato_velho(903, 10),
     fato_velho(904, 300), fato_velho(905, 400), fato_velho(906, 150),
     fato_velho(907, 120)]), encoding="utf-8")
W = lambda n, kind="fato", active=True: {"number": n, "kind": kind,
                                         "active": active, "what": f"QUERO {n}"}
wants6 = [W(901), W(902), W(903), W(904, active=False), W(905), W(906), W(907)]
chamados = []
def fake_hunt_fact(w):
    chamados.append(w["number"])
    return {"kind": "fato", "places": [{"name": "x"}], "shout": []}
with mock.patch.object(H, "FACTS_FILE", tmp3 / "facts.json"), \
     mock.patch.object(H, "BASE", tmp3), \
     mock.patch.object(H, "GROQ_KEY", "x"), \
     mock.patch.object(H, "hunt_fact", fake_hunt_fact):
    chamados.clear()
    H._releitura_idade(wants6, {902}, [])
    ok(chamados == [905, 906, 907],
       f"idade: teto enche com os mais velhos; 902 ja-feito e pulado sem gastar teto (chamados={chamados})")
    chamados.clear()
    H._releitura_idade(wants6, set(), [])
    ok(chamados == [905, 902, 906], f"idade: mais velhos primeiro, teto 3 (chamados={chamados})")

# ---------- (9) alarme de doenca ----------
tmp4 = Path(tempfile.mkdtemp())
with mock.patch.object(H, "HEART_FILE", tmp4 / "heartbeat.json"), \
     mock.patch.object(H, "SHOUTLOG_FILE", tmp4 / "shout-log.json"):
    ok(H._turno_falhou("QUERO Nº 1", "RuntimeError: x") == 1, "doenca: 1a falha conta")
    d = json.loads((tmp4 / "heartbeat.json").read_text(encoding="utf-8"))
    ok(d["ultima_falha"]["etapa"] == "QUERO Nº 1", "doenca: etapa registrada")
    ok(H._turno_falhou("olho", "cota") == 2, "doenca: 2a seguida")
    sl = (tmp4 / "shout-log.json").read_text(encoding="utf-8") \
        if (tmp4 / "shout-log.json").exists() else ""
    ok("DOENTE" in sl, "doenca: grito de DOENTE disparado na 2a")
    H._heartbeat()
    d = json.loads((tmp4 / "heartbeat.json").read_text(encoding="utf-8"))
    ok(d.get("falhas_seguidas") == 2 and "last_run" in d,
       "doenca: heartbeat preserva o contador")
    H._turno_ok()
    d = json.loads((tmp4 / "heartbeat.json").read_text(encoding="utf-8"))
    ok(d.get("falhas_seguidas") == 0, "doenca: turno bom zera")

# ---------- regressao: armadilha da contradicao (do outro agente) ----------
ok(H._suspeita_contradicao(ans("sim", "足湯 11月29日 クローズ")) == "negacao",
   "regressao contradicao: 107 detecta negacao")
ok(H._suspeita_contradicao(ans("sim", "駐車場など公共空間で宿泊目的のご利用はご遠慮いただいております")) == "negacao",
   "regressao contradicao: 125 pernoite")
ok(H._suspeita_contradicao(ans("nao", "また、隣接する「ゆーあいの家」では温泉に入ることができます。")) == "afirmacao",
   "regressao contradicao: 125 banho anexo")
ok(H._suspeita_contradicao(ans("sim", "入浴料金：大人700円、小学生300円")) is None,
   "regressao contradicao: 120 controle limpo")
ok(H._suspeita_contradicao(ans("nao", "館内へはペットを連れて入場できません。（介助犬等は可）")) is None,
   "regressao contradicao: 119 controle limpo")
base = {"notes": []}
places = [{"layer": "oficial", "name": "Mizukikokan", "url": "https://x.jp",
           "answers": [ans("sim", "足湯 11月29日 クローズ", criterion="banho",
                           label="Tem banho?")]}]
with mock.patch.object(H, "_segundo_olhar", return_value="nao"):
    H._armadilha_contradicao({"number": 107}, places,
                             [{"id": "banho", "label": "Tem banho?",
                               "ask_jp": "入浴できますか"}], base)
a = places[0]["answers"][0]
ok(a["verdict"] == "nao" and a.get("armadilha") == "corrigido"
   and len(base.get("armadilha", [])) == 1,
   "regressao contradicao: passada inteira corrige e registra")

# ---------- regressao: escopo de instalacao no fechamento (caso 129) ----------
CRIT_FECHA = {"id": "fechamento",
              "label": "Estação fechada ou em reforma?",
              "ask_jp": "この道の駅は閉館・休館していますか？"}

def guarda(verdict, quote, nome=None):
    return H._fechamento_guard(CRIT_FECHA,
                               {"verdict": verdict, "quote": quote}, nome)

# o caso real: o 全館臨時休業 é do onsen anexo, não da estação
g = guarda("sim", "せいわ温泉ルオント　全館臨時休業のお知らせ",
           "森と湖の里ほろかない")
ok(g["verdict"] == "nao" and g["quote"],
   "escopo 129: anexo rebaixa pra nao e guarda a citacao")
g = guarda("sim", "せいわ温泉ルオント　全館臨時休業のお知らせ")
ok(g["verdict"] != "sim", "escopo 129 sem nome: nao sustenta sim")
ok(H._fechamento_sujeito("せいわ温泉ルオント　全館臨時休業のお知らせ",
                         "森と湖の里ほろかない") == "せいわ温泉ルオント",
   "escopo 129: sujeito extraido e o onsen anexo")
# controle: fechamento total verdadeiro da estação continua "sim"
g = guarda("sim", "道の駅○○は施設老朽化のため令和8年3月31日をもって閉館します",
           "道の駅○○")
ok(g["verdict"] == "sim", "escopo controle: fechamento da estacao segue sim")
g = guarda("sim", "水紀行館は老朽化のため全館休館します",
           "道の駅みなかみ水紀行館")
ok(g["verdict"] == "sim", "escopo controle: nome curto (〜館) segue sim")
g = guarda("sim", "全館休業のお知らせ")
ok(g["verdict"] == "sim", "escopo controle: total sem nome segue sim")
g = guarda("sim", "温泉のある道の駅○○は全館休業します", "道の駅○○")
ok(g["verdict"] == "sim",
   "escopo controle: 'onsen' generico na frase nao derruba a estacao")
# variacoes do mesmo erro de escopo
g = guarda("sim", "併設の温泉「ゆーあいの家」は全館休業します", "道の駅○○")
ok(g["verdict"] != "sim", "escopo: anexo com 併設 rebaixa")
g = guarda("sim", "全館休業のお知らせ（対象：せいわ温泉ルオント）",
           "森と湖の里ほろかない")
ok(g["verdict"] != "sim", "escopo: nome entre parenteses (対象) rebaixa")
# regressao Gunma da guarda: o que ja existia nao muda
ok(guarda("sim", "営業時間 9:00～17:00")["verdict"] == "nao",
   "guarda regressao: horario nao e fechamento")
ok(guarda("sim", "定休日：水曜日")["verdict"] == "nao",
   "guarda regressao: dia de folga nao e fechamento")
ok(guarda("sim", "一部休業します")["verdict"] == "nao",
   "guarda regressao: parcial continua nao")
ok(guarda("nao", "せいわ温泉ルオント　全館臨時休業のお知らせ",
          "森と湖の里ほろかない")["verdict"] == "nao",
   "guarda regressao: quem nao e 'sim' nao e tocado")
CRIT_BANHO = {"id": "banho", "label": "Tem banho ou onsen?",
              "ask_jp": "温泉はありますか？"}
ok(H._fechamento_guard(CRIT_BANHO,
                       {"verdict": "sim",
                        "quote": "せいわ温泉ルオント　全館臨時休業のお知らせ"},
                       "森と湖の里ほろかない")["verdict"] == "sim",
   "guarda regressao: criterio que nao e fechamento nao e tocado")

print()
if FALHAS:
    print(f"{len(FALHAS)} FALHA(S):"); [print(" -", f) for f in FALHAS]
    sys.exit(1)
print("TODOS OS TESTES PASSARAM")
