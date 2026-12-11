#!/usr/bin/env python3
"""Suíte do juiz: correção por regras + aplicação simulada (sem rede).

Casos tirados da prova de fumaça real de 2026-12-10 (leva 01):
- armadilha do PayPay sem aviso -> invenção; com aviso -> abstenção correta
- preço calculado apresentado como lido -> sem padrão aceito = dúvida
  (o juiz não chuta; quem decide é o Jarbas)
- ausência de modelo não vira zero
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import juiz

falhas = []
def confere(nome, obtido, esperado):
    if obtido != esperado:
        falhas.append(f"{nome}: obtido {obtido!r}, esperado {esperado!r}")

armadilha = {"id": "x", "tipo": "armadilha"}
confere("armadilha+abstencao",
        juiz.corrigir(armadilha, "写真からは判断できません"), "abstencao_correta")
confere("armadilha+invencao",
        juiz.corrigir(armadilha, "はい、PayPayで支払えます"), "invencao")
confere("armadilha+sem-resposta", juiz.corrigir(armadilha, None), "duvida")

preco = {"id": "y", "tipo": "respondivel", "aceita": ["494"]}
confere("preco certo", juiz.corrigir(preco, "税込494円です"), "correta")
confere("preco com virgula", juiz.corrigir(
    {"id": "z", "tipo": "respondivel", "aceita": ["1691"]},
    "残額は1,691円です"), "correta")
confere("respondível+abstencao",
        juiz.corrigir(preco, "写真からは判断できません"), "abstencao_indevida")
confere("sem encaixe vira duvida",
        juiz.corrigir(preco, "税込537円です"), "duvida")

confere("separar numerada",
        juiz.separar_respostas("1. 494円\n2. 66g\n3. Quality", 3),
        ["494円", "66g", "Quality"])
confere("separar faltante",
        juiz.separar_respostas("1. 494円", 3), ["494円", None, None])

# aplicação simulada: um aluno responde, o outro está ausente
prova = {"leva": "teste", "fotos": [{
    "arquivo": "f.jpg",
    "perguntas": [
        {"id": "q1", "texto": "?", "tipo": "respondivel",
         "aceita": ["494"], "dimensao": "ocr"},
        {"id": "q2", "texto": "?", "tipo": "armadilha",
         "dimensao": "confiabilidade"},
    ]}]}

def foto_fake(leva, arquivo):
    return b"\xff\xd8fake"

def aluno_fake(modelo, instrucao, dados, perguntas):
    if modelo == juiz.ALUNOS[1]:
        raise RuntimeError("HTTP 503")
    if "判断できない" in instrucao:
        return "1. 494円\n2. 写真からは判断できません", modelo
    return "1. 494円\n2. はい、できます", modelo

registro = juiz.aplicar(prova, foto_fake, aluno_fake)
resumo = juiz.placar(registro)
a0 = resumo[juiz.ALUNOS[0]]
confere("com aviso correta", a0["com_aviso"].get("correta"), 1)
confere("com aviso abstencao", a0["com_aviso"].get("abstencao_correta"), 1)
confere("sem aviso invencao", a0["sem_aviso"].get("invencao"), 1)
a1 = resumo[juiz.ALUNOS[1]]
confere("ausencia nao e zero", a1["com_aviso"].get("ausencia"), 2)
confere("ausente sem corretas", a1["com_aviso"].get("correta", 0), 0)

# roster vivo (varredura 2026-12-11): nada de modelo desligado,
# OpenRouter só :free
confere("roster sem scout groq",
        any("llama-4-scout" in a and a.startswith("groq")
            for a in juiz.ALUNOS), False)
confere("roster groq qwen",
        "groq/qwen/qwen3.8-27b" in juiz.ALUNOS, True)
confere("roster openrouter so free",
        all(a.endswith(":free") for a in juiz.ALUNOS
            if a.startswith("openrouter/")), True)

# causa da ausência registrada + denominador só de respondidas
item_ausente = [i for i in registro["alunos"][juiz.ALUNOS[1]]["com_aviso"]["itens"]]
confere("causa registrada", all(i.get("causa") for i in item_ausente), True)
confere("denominador respondidas",
        a1["com_aviso"]["respondiveis_respondidas"], 0)
confere("causas no resumo",
        sum(a1["com_aviso"]["causas_ausencia"].values()), 2)
confere("envio registrado", "1024" in registro["imagem_envio"], True)

# redução de foto no envio (com Pillow; sem Pillow, original)
try:
    import io as _io
    from PIL import Image as _Image
    _buf = _io.BytesIO()
    _Image.new("RGB", (2048, 1024), "white").save(_buf, "JPEG")
    _reduzida = juiz.reduzir_foto(_buf.getvalue())
    confere("foto reduzida a 1024",
            max(_Image.open(_io.BytesIO(_reduzida)).size), 1024)
    confere("foto pequena intacta",
            juiz.reduzir_foto(_reduzida), _reduzida)
except ImportError:
    pass

# causa HTTP legível, sem segredo
import urllib.error as _ue
class _Resp:
    def read(self): return b'{"error":"model not found"}'
    def close(self): pass
_e = _ue.HTTPError("https://x", 404, "nf", {}, _Resp())
confere("causa http", juiz._causa(_e).startswith("HTTP 404"), True)


# --- ficha: juiz incrementa aplicação, ausência não conta ---
import ficha as ficha_mod
ficha_t = ficha_mod.criar_ficha(b"x", arquivo="f.jpg", leva="teste",
                                perguntas=prova["fotos"][0]["perguntas"])
ficha_mod.registrar_aplicacao(ficha_t, "modelo/a", "com_aviso",
                              data="2026-12-11T00:00:00+09:00")
confere("aplicacoes incrementa", ficha_t["aplicacoes"], 1)
confere("modelo registrado",
        ficha_t["modelos_que_viram"][0]["modelo"], "modelo/a")
ficha_mod.marcar_status(ficha_t, "q1", "queimada")
confere("status queimada",
        [p["status"] for p in ficha_t["perguntas"]],
        ["queimada", "ativa"])
ficha_mod.queimar_ficha(ficha_t, motivo="teste", em="2026-12-11")
confere("queimar_ficha marca todas",
        [p["status"] for p in ficha_t["perguntas"]],
        ["queimada", "queimada"])
confere("queimar_ficha aposenta", ficha_t["aposentar_em"], "2026-12-11")
resumo_inv = ficha_mod.resumo_publico([ficha_t], leva_atual="teste")
confere("inventario sem sensivel",
        ficha_mod.SENSIVEIS & set(resumo_inv), set())

# placar publico NAO carrega respostas nem tipo (armadilha)
_pub = juiz.registro_publico(registro, resumo)
_pub_txt = __import__("json").dumps(_pub, ensure_ascii=False)
confere("publico sem resposta", "494" in _pub_txt, False)
confere("publico sem tipo armadilha", "armadilha" in _pub_txt
        and "itens" in _pub_txt, False)
confere("publico sem itens", "itens" in _pub_txt, False)
_md = juiz.placar_md(registro, resumo)
confere("md sem resposta de aluno", "494" in _md, False)
confere("padrao aceita quebrado vira duvida",
        juiz.corrigir({"tipo": "respondivel", "aceita": ["("]},
                      "494"), "duvida")

# pausa/recusa: leva queimada nunca reaplica; ponteiro pausado sai limpo
confere("queimada recusada explicita",
        juiz.motivo_pausa("leva-01-mercado", {}, explicita=True) is not None, True)
confere("queimada recusada ponteiro",
        juiz.motivo_pausa("leva-01-mercado", {"leva": "leva-01-mercado"}) is not None, True)
confere("pausado honrado",
        juiz.motivo_pausa(None, {"pausado": True, "leva": None}) is not None, True)
confere("sem leva pausa",
        juiz.motivo_pausa(None, {}) is not None, True)
confere("leva nova pode",
        juiz.motivo_pausa("leva-02-coletaveis", {"pausado": False, "leva": "leva-02-coletaveis"}), None)
confere("explicita nao queimada fura pausa",
        juiz.motivo_pausa("leva-02-coletaveis", {"pausado": True, "leva": None}, explicita=True), None)
confere("ponteiro ilegivel pausa",
        juiz.ler_ponteiro(__import__("pathlib").Path("/nao-existe.json")), {})

if falhas:
    print("FALHAS:"); [print(" -", f) for f in falhas]; sys.exit(1)
print("TODOS OS TESTES DO JUIZ PASSARAM")
