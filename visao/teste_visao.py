#!/usr/bin/env python3
"""Testes offline do robô de visão (visao/visao.py + olho.py).
Rede nunca (busca, download e olho são injetados); as imagens
de teste são geradas na hora (Pillow) ou montadas byte a byte.

Cobre: dedupe (bytes iguais = mesma assinatura e descarte
exato; imagem re-escalada = quase-duplicata; imagens diferentes
passam), dimensões de cabeçalho (PNG/JPEG/lixo), o parser da
resposta do olho (válida, com cerca de código, e cada desvio =
ilegível), os tetos de orçamento (por estação para e registra;
global para a varredura e registra), a procedência completa
(sem url_foto ou sem data = erro, não grava), a fila declarada
(só pet NAO DIZ com source) e a varredura incremental (estação
já processada é pulada).
Rodar: python3 -m visao.teste_visao (da raiz do repo).
"""

import io
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from visao import visao  # noqa: E402

FALHAS = []


def ok(cond, nome):
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FALHAS.append(nome)


def png_bytes(cor_esq, cor_dir, w=90, h=80):
    """PNG determinístico: metade esquerda de uma cor, direita
    de outra (o dHash lê o gradiente horizontal)."""
    from PIL import Image
    img = Image.new("L", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = cor_esq if x < w // 2 else cor_dir
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def repo_falso(estacoes):
    """diretorio/wave-teste.json com as estações dadas:
    [(nome, veredito_pet ou None, source ou None)]."""
    tmp = Path(tempfile.mkdtemp())
    (tmp / "diretorio").mkdir()
    sts = []
    for nome, veredito, source in estacoes:
        st = {"name": nome, "muni": "Teste", "source": source}
        if veredito is not None:
            st["pet"] = {"quote": "", "verdict": veredito}
        sts.append(st)
    (tmp / "diretorio" / "wave-teste.json").write_text(
        json.dumps({"stations": sts}, ensure_ascii=False),
        encoding="utf-8")
    return tmp


def main():
    # ---------- dimensões de cabeçalho ----------
    a = png_bytes(0, 255)
    ok(visao.dimensoes(a) == (90, 80),
       "dimensões: PNG lido do cabeçalho")
    ok(visao.dimensoes(b"lixo qualquer") is None,
       "dimensões: bytes desconhecidos = None, sem chute")
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (33, 21), (10, 20, 30)).save(buf, "JPEG")
    ok(visao.dimensoes(buf.getvalue()) == (33, 21),
       "dimensões: JPEG lido do marcador SOF")

    # ---------- dedupe ----------
    a2 = png_bytes(0, 255, w=45, h=40)      # mesma imagem, metade
    b = png_bytes(255, 0)                    # gradiente invertido
    fotos = [{"bytes": a, "url_foto": "http://x/1.jpg"},
             {"bytes": a, "url_foto": "http://x/2.jpg"},
             {"bytes": a2, "url_foto": "http://x/3.jpg"},
             {"bytes": b, "url_foto": "http://x/4.jpg"}]
    unicas, descartadas = visao.dedupe(fotos)
    ok(len(unicas) == 2 and len(descartadas) == 2,
       "dedupe: 4 fotos -> 2 únicas e 2 descartadas antes do olho")
    motivos = sorted(d["motivo_descarte"] for d in descartadas)
    ok(motivos == ["duplicata_exata", "quase_duplicata"],
       "dedupe: bytes iguais = duplicata_exata; re-escalada = "
       "quase_duplicata (dHash)")
    ok(visao.hash_perceptual(a) == visao.hash_perceptual(a2),
       "dedupe: mesma imagem em outro tamanho = mesma assinatura")
    ok(visao.hamming(visao.hash_perceptual(a),
                     visao.hash_perceptual(b)) > visao.LIMITE_HAMMING,
       "dedupe: imagem diferente = assinatura distante")

    # ---------- parser do olho ----------
    boa = json.dumps({
        "rotulos": [{"rotulo": "dog_run", "onde": "canto direito",
                     "clareza": "clara"}],
        "descricao": "gramado cercado com placa"})
    p = visao.parse_resposta_olho(boa)
    ok(p["rotulos"][0]["rotulo"] == "dog_run"
       and p["descricao"].startswith("gramado"),
       "parser: resposta válida é aceita")
    p2 = visao.parse_resposta_olho("```json\n" + boa + "\n```")
    ok(p2["rotulos"][0]["clareza"] == "clara",
       "parser: cerca de código é removida")
    for texto, nome in [
            ("não é json", "texto solto = ilegível"),
            (json.dumps({"rotulos": [{"rotulo": "piscina",
                                       "onde": "x",
                                       "clareza": "clara"}],
                         "descricao": "d"}),
             "rótulo fora da lista fechada = ilegível"),
            (json.dumps({"rotulos": [{"rotulo": "dog_run",
                                       "onde": "x",
                                       "clareza": "mais ou menos"}],
                         "descricao": "d"}),
             "clareza fora de clara/ambigua = ilegível"),
            (json.dumps({"rotulos": [{"rotulo": "nenhum_desses",
                                       "onde": "", "clareza": "clara"},
                                      {"rotulo": "loja", "onde": "x",
                                       "clareza": "clara"}],
                         "descricao": "d"}),
             "nenhum_desses acompanhado = ilegível"),
            (json.dumps({"rotulos": [{"rotulo": "loja",
                                       "onde": "x",
                                       "clareza": "ambigua"}]}),
             "sem descrição = ilegível"),
            (json.dumps({"rotulos": [], "descricao": "d"}),
             "lista de rótulos vazia = ilegível")]:
        try:
            visao.parse_resposta_olho(texto)
            ok(False, "parser: " + nome)
        except ValueError:
            ok(True, "parser: " + nome)

    # ---------- procedência ----------
    est = {"id": "teste:X", "nome": "X", "municipio": "Teste",
           "wave": "teste", "url_pagina": "http://x.jp/"}
    ev = visao.montar_evidencia(est, "dog_run", "fundo", "clara",
                                "cerca e placa", "http://x/f.jpg",
                                "gemini/teste", "2026-12-02")
    ok(ev["url_foto"] == "http://x/f.jpg"
       and ev["data"] == "2026-12-02"
       and ev["url_pagina"] == "http://x.jp/"
       and ev["afirmacao"] == "a foto mostra dog_run",
       "procedência: registro completo, na linguagem 'a foto "
       "mostra' (nunca veredito)")
    for kwargs, nome in [
            ({"url_foto": ""}, "sem url_foto = erro, não grava"),
            ({"url_foto": None}, "url_foto None = erro, não grava"),
            ({"data": ""}, "sem data = erro, não grava"),
            ({"data": None}, "data None = erro, não grava")]:
        base = dict(estacao=est, rotulo="dog_run", onde="f",
                    clareza="clara", descricao="d",
                    url_foto="http://x/f.jpg",
                    olho_usado="gemini/teste", data="2026-12-02")
        base.update(kwargs)
        try:
            visao.montar_evidencia(**base)
            ok(False, "procedência: " + nome)
        except ValueError:
            ok(True, "procedência: " + nome)

    # ---------- fila declarada ----------
    raiz = repo_falso([("A", "nao_diz", "http://a.jp/"),
                       ("B", "sim", "http://b.jp/"),
                       ("C", None, "http://c.jp/"),
                       ("D", "nao_diz", None)])
    fila = visao.carregar_fila(raiz)
    ok([e["nome"] for e in fila] == ["A"],
       "fila: só entra pet NAO DIZ com source (sim, sem critério "
       "e sem fonte ficam fora)")

    # ---------- varredura com fakes ----------
    raiz = repo_falso([("A", "nao_diz", "http://a.jp/"),
                       ("B", "nao_diz", "http://b.jp/")])
    img1, img2 = png_bytes(0, 255), png_bytes(255, 0)
    paginas = {
        "http://a.jp/": ('<img src="f1.jpg"><img src="f2.jpg">'
                         '<img src="f3.jpg">'),
        "http://b.jp/": '<img src="g1.jpg">'}
    fotos = {"http://a.jp/f1.jpg": (img1, "image/png"),
             "http://a.jp/f2.jpg": (img1, "image/png"),
             "http://a.jp/f3.jpg": (img2, "image/png"),
             "http://b.jp/g1.jpg": (img2, "image/png")}
    respostas = iter([
        json.dumps({"rotulos": [{"rotulo": "dog_run",
                                 "onde": "fundo",
                                 "clareza": "clara"}],
                    "descricao": "cerca com placa"}),
        json.dumps({"rotulos": [{"rotulo": "nenhum_desses",
                                 "onde": "", "clareza": "clara"}],
                    "descricao": "fachada"}),
        "resposta quebrada"])
    chamadas = {"n": 0}

    def olho_falso(b, mime, prompt):
        chamadas["n"] += 1
        return next(respostas), "gemini", "teste"

    rel, evs, procs = visao.varrer(
        raiz, buscar_html=lambda u: paginas[u],
        baixar=lambda u: fotos[u], olhar=olho_falso,
        dormir=lambda s: None, hoje="2026-12-02")
    ok(rel["estacoes_tentadas"] == 2 and rel["fotos_colhidas"] == 4,
       "varredura: 2 estações, 4 fotos colhidas")
    ok(rel["fotos_duplicadas_descartadas"] == 1,
       "varredura: a foto repetida da estação A foi descartada "
       "antes do olho")
    ok(rel["chamadas_olho"] == 3 and chamadas["n"] == 3,
       "varredura: 3 chamadas de olho (2 em A, 1 em B)")
    ok(rel["ilegiveis"] == 1,
       "varredura: resposta quebrada do olho = ilegível contada, "
       "nunca interpretada")
    ok(rel["fotos_nenhum_desses"] == 1
       and rel["por_rotulo"]["dog_run"] == {"claras": 1,
                                            "ambiguas": 0},
       "varredura: contagens por rótulo e nenhum_desses")
    ok(len(evs) == 1 and evs[0]["url_foto"] == "http://a.jp/f1.jpg"
       and evs[0]["olho_usado"] == "gemini/teste"
       and evs[0]["data"] == "2026-12-02",
       "varredura: 1 evidência, com procedência completa")
    ok([p["estacao_id"] for p in procs] == ["teste:A", "teste:B"],
       "varredura: as 2 estações registradas como processadas")

    # incremental: A já processada é pulada
    rel2, evs2, procs2 = visao.varrer(
        raiz, buscar_html=lambda u: paginas[u],
        baixar=lambda u: fotos[u],
        olhar=lambda b, m, p: (json.dumps(
            {"rotulos": [{"rotulo": "nenhum_desses", "onde": "",
                          "clareza": "clara"}],
             "descricao": "fachada"}), "gemini", "teste"),
        ja_processadas=["teste:A"], dormir=lambda s: None,
        hoje="2026-12-02")
    ok(rel2["estacoes_tentadas"] == 1
       and [p["estacao_id"] for p in procs2] == ["teste:B"],
       "varredura incremental: estação já processada é pulada")

    # erro de página: registra e segue, sem travar a corrida
    def pagina_quebrada(u):
        raise RuntimeError("HTTP 503")
    rel3, _e, procs3 = visao.varrer(
        raiz, buscar_html=pagina_quebrada, baixar=lambda u: fotos[u],
        olhar=olho_falso, dormir=lambda s: None, hoje="2026-12-02")
    ok(rel3["estacoes_tentadas"] == 2
       and len(rel3["erros"]) == 2 and len(procs3) == 2,
       "varredura: página fora do ar registra o erro e a estação "
       "entra como processada (não trava a fila)")

    # ---------- tetos de orçamento ----------
    raiz = repo_falso([("A", "nao_diz", "http://a.jp/"),
                       ("B", "nao_diz", "http://b.jp/")])
    muitas = "".join(f'<img src="f{i}.jpg">' for i in range(10))
    respostas_ok = lambda b, m, p: (json.dumps(  # noqa: E731
        {"rotulos": [{"rotulo": "nenhum_desses", "onde": "",
                      "clareza": "clara"}], "descricao": "x"}),
        "gemini", "teste")
    # imagens distintas por URL (ruído com semente fixa por
    # índice — determinístico, e o dHash separa todas)
    def png_ruido(i):
        import random
        from PIL import Image
        rng = random.Random(1000 + i)
        img = Image.new("L", (60, 60))
        img.putdata([rng.randrange(256) for _ in range(60 * 60)])
        buf = io.BytesIO()
        img.save(buf, "PNG")
        return buf.getvalue()

    def baixar_var(u):
        i = int(u.rsplit("f", 1)[1].split(".")[0])
        return png_ruido(i), "image/png"
    rel4, _e, _p = visao.varrer(
        raiz, buscar_html=lambda u: muitas, baixar=baixar_var,
        olhar=respostas_ok, dormir=lambda s: None,
        orcamento=visao.Orcamento(por_estacao=3, global_=100),
        hoje="2026-12-02")
    ok(rel4["chamadas_olho"] == 6,
       "orçamento: teto de 3 por estação segura as 10 fotos em "
       "3 chamadas por estação")
    rel5, _e, _p = visao.varrer(
        raiz, buscar_html=lambda u: muitas, baixar=baixar_var,
        olhar=respostas_ok, dormir=lambda s: None,
        orcamento=visao.Orcamento(por_estacao=6, global_=4),
        hoje="2026-12-02")
    ok(rel5["chamadas_olho"] == 4
       and rel5["motivo_parada"] == "teto_global_de_olho",
       "orçamento: teto global para a varredura e o motivo é "
       "registrado")

    # ---------- olho.py: trava do OpenRouter ----------
    from visao import olho as olho_mod
    ok(all(m.endswith(":free") for m in olho_mod.OR_MODELS),
       "olho: OpenRouter só carrega modelo ':free' (trava da "
       "frota)")

    # ---------- olho.py: disjuntor de provedor ----------
    import os
    cont = {"groq": 0}

    def groq_morto(modelo, prompt, b64, mime):
        cont["groq"] += 1
        raise RuntimeError("timeout simulado")

    def gemini_vivo(modelo, prompt, b64, mime):
        return "{}"

    originais = olho_mod._PROVEDORES
    env_antes = {k: os.environ.get(k)
                 for k in ("GROQ_API_KEY", "GEMINI_API_KEY")}
    os.environ["GROQ_API_KEY"] = "x"
    os.environ["GEMINI_API_KEY"] = "x"
    olho_mod._PROVEDORES = [
        ("groq", "GROQ_API_KEY", ["m1"], groq_morto),
        ("gemini", "GEMINI_API_KEY", ["m2"], gemini_vivo)]

    def limpa_estado():
        olho_mod._descanso.clear()
        olho_mod._falhas.clear()
        olho_mod._mortos.clear()
        olho_mod._contador["n"] = 0

    limpa_estado()
    try:
        quem = [olho_mod.olhar(b"img", "image/png", "p")[1]
                for _ in range(3)]
        ok(quem == ["gemini"] * 3 and cont["groq"] == 2,
           "olho: disjuntor põe o provedor pra descansar após 2 "
           "falhas seguidas (não paga o timeout em toda foto)")
        for _ in range(olho_mod.DESCANSO_CHAMADAS):
            olho_mod.olhar(b"img", "image/png", "p")
        ok(cont["groq"] >= 3,
           "olho: depois do descanso o provedor volta a ser "
           "tentado (cota que reabre não cega a corrida)")
        # rodízio nunca vazio: provedor único, falhando sempre
        olho_mod._PROVEDORES = [
            ("groq", "GROQ_API_KEY", ["m1"], groq_morto)]
        limpa_estado()
        ok(olho_mod.provedores_ativos() != [],
           "olho: com um provedor só, o descanso é ignorado — "
           "rodízio nunca fica vazio havendo chave")
    finally:
        olho_mod._PROVEDORES = originais
        limpa_estado()
        for k, v in env_antes.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    # ---------- olho.py: trava Z.AI só dado público ----------
    ok(all(m.endswith("-flash") for m in olho_mod.ZAI_MODELS),
       "olho: Z.AI só carrega modelo Flash grátis (trava)")
    os.environ["ZAI_API_KEY"] = "x"
    try:
        nomes_padrao = [n for n, _ in olho_mod.provedores_ativos()]
        nomes_publico = [n for n, _ in
                         olho_mod.provedores_ativos(dado_publico=True)]
        ok("zai" not in nomes_padrao,
           "olho: Z.AI FORA do rodízio padrão (selado protegido)")
        ok("zai" in nomes_publico,
           "olho: Z.AI entra só com dado_publico=True declarado")
    finally:
        os.environ.pop("ZAI_API_KEY", None)

    # ---------- olho.py: id da Cloudflare com espaço ----------
    capturado = {}

    def post_falso(url, payload, headers):
        capturado["url"] = url
        return {"choices": [{"message": {"content": "{}"}}]}

    post_original = olho_mod._post
    env_cf = {k: os.environ.get(k) for k in
              ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID")}
    os.environ["CLOUDFLARE_API_TOKEN"] = "x"
    os.environ["CLOUDFLARE_ACCOUNT_ID"] = "abc def123"
    olho_mod._post = post_falso
    try:
        olho_mod._cloudflare("@cf/meta/llama-4-scout", "p", "AA",
                             "image/png")
        ok(" " not in capturado["url"]
           and "abcdef123" in capturado["url"],
           "olho: id da conta Cloudflare é saneado (o segredo "
           "da frota tem um espaço no meio — URL nascia inválida)")
    finally:
        olho_mod._post = post_original
        for k, v in env_cf.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    # ---------- corrida cega: o erro aparece no relatório ----------
    raiz = repo_falso([("A", "nao_diz", "http://a.jp/")])

    def olho_cego(b, mime, prompt):
        raise RuntimeError("HTTP 429 cota simulada")

    rel6, _e, _p = visao.varrer(
        raiz, buscar_html=lambda u: '<img src="f1.jpg">',
        baixar=lambda u: (png_bytes(0, 255), "image/png"),
        olhar=olho_cego, dormir=lambda s: None, hoje="2026-12-02")
    ok(rel6["ilegiveis"] == 1
       and rel6["erros_olho_amostra"]
       and "429" in rel6["erros_olho_amostra"][0],
       "corrida cega: a falha do olho é contada E a amostra do "
       "erro vai pro relatório (diagnóstico sem log)")

    # ---------- relógios: estação lenta e corrida longa ----------
    class RelogioFalso:
        """Devolve os valores da lista, depois repete o último."""
        def __init__(self, valores):
            self.valores = list(valores)

        def __call__(self):
            if len(self.valores) > 1:
                return self.valores.pop(0)
            return self.valores[0]

    raiz = repo_falso([("A", "nao_diz", "http://a.jp/"),
                       ("B", "nao_diz", "http://b.jp/")])
    # relógio: 0 no início; salta pra 10000 só no 1º download
    # de A (A estoura o relógio da estação); volta a 0 e a
    # estação B anda normal
    rel7, _e, procs7 = visao.varrer(
        raiz, buscar_html=lambda u: '<img src="f1.jpg">',
        baixar=lambda u: (png_bytes(0, 255), "image/png"),
        olhar=respostas_ok, dormir=lambda s: None,
        relogio=RelogioFalso([0, 0, 0, 10000, 0]), hoje="2026-12-02")
    ok(procs7[0].get("resultado") == "tempo_esgotado_na_estacao"
       and rel7["estacoes_tentadas"] == 2
       and "fotos_unicas" in procs7[1],
       "relógio: estação que estoura o tempo é registrada e a "
       "fila anda (servidor lento não trava a varredura)")
    rel8, _e, _p = visao.varrer(
        raiz, buscar_html=lambda u: '<img src="f1.jpg">',
        baixar=lambda u: (png_bytes(0, 255), "image/png"),
        olhar=respostas_ok, dormir=lambda s: None,
        relogio=RelogioFalso([0, 10000]), hoje="2026-12-02")
    ok(rel8["estacoes_tentadas"] == 0
       and rel8["motivo_parada"] == "tempo_maximo_da_corrida",
       "relógio: corrida que estoura o tempo para COM motivo "
       "registrado, sem tentar estação nova")

    # ---------- download com prazo de parede ----------
    class RespLenta:
        """Pingando: cada leitura entrega 10 bytes e faz o
        relógio andar 30s — o timeout de socket nunca dispara,
        só o prazo de parede salva."""
        def __init__(self, relogio):
            self.relogio = relogio

        def read(self, n):
            self.relogio.valores[0] += 30
            return b"x" * 10

    class RespRapida:
        def __init__(self, dados):
            self.dados = dados

        def read(self, n):
            parte, self.dados = self.dados[:n], self.dados[n:]
            return parte

    relogio_lento = RelogioFalso([0])
    dados, motivo = visao._ler_com_prazo(
        RespLenta(relogio_lento), 1000, 45, relogio_lento)
    ok(dados is None and motivo == "tempo_esgotado_download",
       "download: servidor que pinga bytes é cortado pelo "
       "prazo de parede (o timeout de socket não o pegaria)")
    dados, motivo = visao._ler_com_prazo(
        RespRapida(b"a" * 100), 1000, 45, RelogioFalso([0]))
    ok(dados == b"a" * 100 and motivo is None,
       "download: resposta rápida passa inteira")
    dados, motivo = visao._ler_com_prazo(
        RespRapida(b"a" * 2000), 1000, 45, RelogioFalso([0]))
    ok(dados is None and motivo == "acima_do_teto_bytes",
       "download: acima do teto de bytes é recusado")

    print()
    if FALHAS:
        print(f"TESTE VISAO: {len(FALHAS)} FALHA(S)")
        for f in FALHAS:
            print(" -", f)
        return 1
    print("TESTE VISAO: tudo verde")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
