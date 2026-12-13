#!/usr/bin/env python3
"""Adaptador mínimo de VISÃO da rotação de olhos da frota.

Por que este adaptador existe (declarado): a chamada de imagem
da frota mora dentro do hunter.py (gemini_vision_read) — um
monolito de caça que não expõe a chamada de forma limpa pra
importar. Este módulo é a cola mínima: MESMOS provedores,
MESMOS segredos por ambiente, NENHUMA chave nova, NENHUM
segredo no código:

  Groq ....... GROQ_API_KEY — meta-llama/llama-4-scout (visão),
               endpoint OpenAI-compatível.
  Gemini ..... GEMINI_API_KEY — a MESMA cadeia de modelos do
               hunter (Flash-Lite primeiro: lê imagem igual e
               tem a maior cota grátis), inline_data base64,
               chave no cabeçalho x-goog-api-key.
  OpenRouter . OPENROUTER_API_KEY — TRAVA DA FROTA: só modelo
               ":free" entra (a conta não tem créditos; modelo
               pago é filtrado aqui, na montagem da lista).
  Cloudflare . CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID —
               endpoint OpenAI-compatível da conta, modelo
               @cf/meta/llama-4-scout (o aprovado da frota).

  Z.AI ....... ZAI_API_KEY — glm-4.6v-flash (visão, grátis),
               endpoint OpenAI-compatível api.z.ai. TRAVA DA
               CASA (2026-12-13): os termos da API dizem não
               treinar, EXCETO pra segurança/abuso — fresta que
               conteúdo selado não aceita. Z.AI só entra quando
               o chamador declara dado_publico=True; o padrão
               é FORA. Nunca em JVGT/gabarito/cofre.

Ordem do rodízio: Groq → Gemini → OpenRouter → Cloudflare →
Z.AI (este só em dado público declarado).
Provedor sem chave simplesmente não entra. Modelo que responde
404/indisponível sai da cadeia pelo resto da corrida; qualquer
erro faz cair pro próximo modelo/provedor. DISJUNTOR (o padrão
da frota, com volta): 2 falhas seguidas põem o provedor pra
descansar por 10 chamadas — ninguém paga o mesmo timeout em
toda foto, mas cota que reabre devolve o provedor ao rodízio;
e o rodízio nunca fica vazio enquanto houver chave. Quem
responde devolve
o TEXTO cru + provedor + modelo — o parse/validação do JSON é
do chamador (visao.parse_resposta_olho), pra ser testável sem
rede.
"""

import base64
import json
import os
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 Chrome/124.0 Safari/537.36")
TIMEOUT = 60

# Disjuntor por provedor (o padrão da frota: o disjuntor da
# visão do hunter desliga a lente que falha em vez de pagar o
# timeout em toda foto): FALHAS_PROVEDOR_MAX falhas seguidas
# põem o provedor pra DESCANSAR por DESCANSO_CHAMADAS chamadas
# — descanso, não morte: cota gratuita que fecha por minutos
# reabre, e o provedor volta pra uma tentativa. E o rodízio
# NUNCA fica vazio enquanto houver chave: se todos estiverem
# descansando, o descanso é ignorado e todos tentam (a 1ª
# corrida dupla, 2026-12-02, mostrou o porquê: disjuntor sem
# volta derrubou os 4 provedores e cegou a varredura inteira).
FALHAS_PROVEDOR_MAX = 2
DESCANSO_CHAMADAS = 10

GEMINI_MODELS = [m.strip() for m in os.environ.get(
    "GEMINI_MODELS",
    "gemini-3.1-flash-lite,gemini-2.5-flash-lite,gemini-3.8-flash"
    ).split(",") if m.strip()]
GROQ_MODELS = [m.strip() for m in os.environ.get(
    "VISAO_GROQ_MODELS",
    "meta-llama/llama-4-scout-17b-16e-instruct"
    ).split(",") if m.strip()]


def _or_livre(modelo):
    """Trava de gratuidade do OpenRouter (a mesma do hunter):
    só id terminado em ':free' pode ser enviado à lente."""
    return isinstance(modelo, str) and modelo.endswith(":free")


OR_MODELS = [m for m in (x.strip() for x in os.environ.get(
    "VISAO_OPENROUTER_MODELS",
    "nvidia/nemotron-nano-12b-v2-vl:free"
    ).split(",")) if _or_livre(m)]
CF_MODELS = [m.strip() for m in os.environ.get(
    "VISAO_CF_MODELS",
    "@cf/meta/llama-4-scout-17b-16e-instruct"
    ).split(",") if m.strip()]


def _zai_livre(modelo):
    """Trava de gratuidade do Z.AI: só modelo Flash entra
    (glm-*-flash é o grátis da tabela oficial, 2026-12-13)."""
    return isinstance(modelo, str) and modelo.endswith("-flash")


ZAI_MODELS = [m for m in (x.strip() for x in os.environ.get(
    "VISAO_ZAI_MODELS", "glm-4.6v-flash").split(","))
    if _zai_livre(m)]

# Provedores que só leem dado PÚBLICO declarado (fresta de
# treino nos termos). Fora do rodízio por padrão.
SO_PUBLICO = {"zai"}

_mortos = set()   # (provedor, modelo) mortos nesta corrida
_falhas = {}      # provedor -> falhas seguidas (disjuntor)
_descanso = {}    # provedor -> descansando até a chamada nº X
_contador = {"n": 0}   # chamadas de olho desta corrida


def _post(url, payload, headers):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json",
                 "User-Agent": UA, **headers})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def _texto_openai(data):
    return (data["choices"][0]["message"]["content"] or "").strip()


def _tentar(provedor, modelo, fn):
    """Roda fn() marcando modelo morto em 404/indisponível.
    Devolve o texto ou relança a última exceção."""
    if (provedor, modelo) in _mortos:
        raise RuntimeError(f"{provedor}/{modelo} morto nesta corrida")
    try:
        return fn()
    except urllib.error.HTTPError as e:
        corpo = ""
        try:
            corpo = e.read().decode("utf-8", "replace")[:200]
        except Exception:
            pass
        if e.code == 404 or (e.code in (400, 422)
                             and "model" in corpo.lower()):
            _mortos.add((provedor, modelo))
        raise RuntimeError(
            f"{provedor}/{modelo}: HTTP {e.code} {corpo[:120]}")


def _groq(modelo, prompt, b64, mime):
    data = _post(
        "https://api.groq.com/openai/v1/chat/completions",
        {"model": modelo, "temperature": 0.1,
         "messages": [{"role": "user", "content": [
             {"type": "text", "text": prompt},
             {"type": "image_url", "image_url": {
                 "url": f"data:{mime};base64,{b64}"}}]}]},
        {"Authorization": "Bearer " + os.environ["GROQ_API_KEY"]})
    return _texto_openai(data)


def _gemini(modelo, prompt, b64, mime):
    data = _post(
        "https://generativelanguage.googleapis.com/v1beta/models/"
        + modelo + ":generateContent",
        {"contents": [{"parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": mime, "data": b64}}]}],
         "generationConfig": {"temperature": 0.1,
                              "responseMimeType": "application/json"}},
        {"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    return data["candidates"][0]["content"]["parts"][0]["text"]


def _openrouter(modelo, prompt, b64, mime):
    data = _post(
        "https://openrouter.ai/api/v1/chat/completions",
        {"model": modelo, "temperature": 0.1,
         "messages": [{"role": "user", "content": [
             {"type": "text", "text": prompt},
             {"type": "image_url", "image_url": {
                 "url": f"data:{mime};base64,{b64}"}}]}]},
        {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]})
    return _texto_openai(data)


def _cloudflare(modelo, prompt, b64, mime):
    # O segredo CLOUDFLARE_ACCOUNT_ID da frota guarda um espaço
    # no meio do id (provado ao vivo na varredura de 2026-12-02:
    # a URL nascia inválida). Id de conta é hex — remover TODO
    # o espaço em branco é seguro e salva a lente.
    conta = "".join(os.environ["CLOUDFLARE_ACCOUNT_ID"].split())
    data = _post(
        "https://api.cloudflare.com/client/v4/accounts/"
        f"{conta}/ai/v1/chat/completions",
        {"model": modelo, "temperature": 0.1,
         "messages": [{"role": "user", "content": [
             {"type": "text", "text": prompt},
             {"type": "image_url", "image_url": {
                 "url": f"data:{mime};base64,{b64}"}}]}]},
        {"Authorization": "Bearer " + os.environ["CLOUDFLARE_API_TOKEN"]})
    return _texto_openai(data)


def _zai(modelo, prompt, b64, mime):
    # max_tokens generoso: o GLM gasta token raciocinando antes
    # de responder (provado 2026-12-13: 300 tokens = resposta
    # vazia, 296 de raciocínio). Teto baixo aqui = olho cego.
    data = _post(
        "https://api.z.ai/api/paas/v4/chat/completions",
        {"model": modelo, "temperature": 0.1, "max_tokens": 2000,
         "messages": [{"role": "user", "content": [
             {"type": "text", "text": prompt},
             {"type": "image_url", "image_url": {
                 "url": f"data:{mime};base64,{b64}"}}]}]},
        {"Authorization": "Bearer " + os.environ["ZAI_API_KEY"]})
    return _texto_openai(data)


_PROVEDORES = [
    ("groq", "GROQ_API_KEY", GROQ_MODELS, _groq),
    ("gemini", "GEMINI_API_KEY", GEMINI_MODELS, _gemini),
    ("openrouter", "OPENROUTER_API_KEY", OR_MODELS, _openrouter),
    ("cloudflare", "CLOUDFLARE_API_TOKEN", CF_MODELS, _cloudflare),
    ("zai", "ZAI_API_KEY", ZAI_MODELS, _zai),
]


def provedores_ativos(dado_publico=False):
    """[(nome, [modelos])] com chave presente no ambiente —
    provedor sem chave não entra no rodízio, em silêncio.
    Provedor descansando (disjuntor) fica de fora, A MENOS que
    todos estejam descansando: aí o descanso é ignorado e o
    rodízio nunca fica vazio enquanto houver chave."""
    com_chave = []
    for nome, env, modelos, _fn in _PROVEDORES:
        if nome in SO_PUBLICO and not dado_publico:
            continue  # trava: selado nunca vai pra este olho
        if not os.environ.get(env):
            continue
        if nome == "cloudflare" and not os.environ.get(
                "CLOUDFLARE_ACCOUNT_ID"):
            continue
        vivos = [m for m in modelos if (nome, m) not in _mortos]
        if vivos:
            com_chave.append((nome, vivos))
    acordados = [(n, m) for n, m in com_chave
                 if _descanso.get(n, 0) <= _contador["n"]]
    return acordados or com_chave


def olhar(img_bytes, mime, prompt, dado_publico=False):
    """Uma chamada de olho sobre a imagem, pelo rodízio.
    Devolve (texto_cru, provedor, modelo). Levanta RuntimeError
    se nenhum provedor/modelo responder. dado_publico=True só
    pra imagem de página pública (pictograma, preço de banho);
    o padrão False mantém o Z.AI fora — selado não entra."""
    b64 = base64.b64encode(img_bytes).decode()
    fnmap = {nome: fn for nome, _e, _m, fn in _PROVEDORES}
    _contador["n"] += 1
    ultimo = None
    for nome, modelos in provedores_ativos(dado_publico):
        for modelo in modelos:
            try:
                texto = _tentar(
                    nome, modelo,
                    lambda: fnmap[nome](modelo, prompt, b64, mime))
                _falhas[nome] = 0
                return texto, nome, modelo
            except Exception as e:  # cai pro próximo da cadeia
                ultimo = e
                _falhas[nome] = _falhas.get(nome, 0) + 1
                if _falhas[nome] >= FALHAS_PROVEDOR_MAX:
                    _descanso[nome] = (_contador["n"]
                                       + DESCANSO_CHAMADAS)
                    _falhas[nome] = 0
                    break
    if ultimo is not None:
        raise ultimo
    raise RuntimeError("olho: nenhum provedor com chave no ambiente")
